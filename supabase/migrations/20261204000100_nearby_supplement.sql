-- Public-data cache, shared by all Edge workers. Only the server role can use it.
begin;
create schema if not exists nearby_supplement_private;
revoke all on schema nearby_supplement_private from public, anon, authenticated;

create table nearby_supplement_private.budget (
  id boolean primary key check (id),
  day date not null,
  minute timestamptz not null,
  daily integer not null,
  recent integer not null
);
create table nearby_supplement_private.cache (
  key text primary key,
  provider text not null,
  owner uuid,
  until timestamptz not null,
  attempted timestamptz not null,
  fresh timestamptz,
  expires timestamptz,
  items jsonb,
  status text not null default 'pending'
);
create table nearby_supplement_private.cooldown (
  provider text primary key,
  until timestamptz not null
);
alter table nearby_supplement_private.budget enable row level security;
alter table nearby_supplement_private.cache enable row level security;
alter table nearby_supplement_private.cooldown enable row level security;

create function public.nearby_supplement_claim(p_key text, p_group text, p_owner uuid)
returns jsonb language plpgsql security definer set search_path = ''
as $$
declare
  t timestamptz;
  utc_day date;
  bucket timestamptz;
  existing nearby_supplement_private.cache%rowtype;
  allowance nearby_supplement_private.budget%rowtype;
  wait_status text;
  saved jsonb;
begin
  -- Serialize only the short database reservation, never the provider request.
  perform pg_catalog.pg_advisory_xact_lock(2026120401);
  t := pg_catalog.clock_timestamp();
  utc_day := (t at time zone 'UTC')::date;
  bucket := pg_catalog.date_trunc('minute', t);
  delete from nearby_supplement_private.cache
    where attempted < t - interval '4 hours' and until <= t;
  select * into existing from nearby_supplement_private.cache where key = p_key;
  saved := case when existing.expires > t then existing.items else null end;
  if existing.fresh > t then
    return jsonb_build_object('status', existing.status, 'items', saved);
  end if;
  if exists (select 1 from nearby_supplement_private.cooldown where provider = p_group and until > t) then
    wait_status := 'cooldown';
  elsif existing.until > t then
    wait_status := existing.status;
  else
    insert into nearby_supplement_private.budget values (true, utc_day, bucket, 0, 0)
      on conflict (id) do nothing;
    select * into allowance from nearby_supplement_private.budget where id;
    allowance.daily := case when allowance.day = utc_day then allowance.daily else 0 end;
    allowance.recent := case when allowance.minute = bucket then allowance.recent else 0 end;
    if allowance.daily >= 120 or allowance.recent >= 12 or (
      p_group = 'geoapify' and (
        select count(*) from nearby_supplement_private.cache
          where provider = p_group and attempted > t - interval '1 second'
      ) >= 3
    ) then
      wait_status := 'budget';
    else
      update nearby_supplement_private.budget
        set day = utc_day, minute = bucket, daily = allowance.daily + 1, recent = allowance.recent + 1 where id;
      insert into nearby_supplement_private.cache(key, provider, owner, until, attempted)
        values(p_key, p_group, p_owner, t + interval '12 seconds', t)
        on conflict(key) do update set owner = excluded.owner, until = excluded.until,
          attempted = excluded.attempted, status = 'pending';
      return jsonb_build_object('status', 'fetch', 'items', saved, 'stale', saved is not null);
    end if;
  end if;
  return jsonb_build_object('status', wait_status, 'items', saved, 'stale', saved is not null);
end;
$$;

create function public.nearby_supplement_finish(
  p_key text, p_group text, p_owner uuid, p_status text, p_items jsonb,
  p_fresh integer, p_expire integer, p_retry integer
) returns void language plpgsql security definer set search_path = ''
as $$
declare t timestamptz := pg_catalog.clock_timestamp();
begin
  if p_status in ('http_429', 'http_503') then
    insert into nearby_supplement_private.cooldown values
      (p_group, t + pg_catalog.make_interval(secs => greatest(60, least(p_retry, 3600))))
      on conflict(provider) do update set until = greatest(nearby_supplement_private.cooldown.until, excluded.until);
  end if;
  update nearby_supplement_private.cache
    set owner = null, status = p_status,
      until = case when p_status in ('ok','empty') then t
                   else t + pg_catalog.make_interval(secs => greatest(30, least(p_retry, 3600))) end,
      fresh = case when p_status in ('ok','empty') then t + pg_catalog.make_interval(secs => p_fresh) else null end,
      expires = case when p_status in ('ok','empty') then t + pg_catalog.make_interval(secs => p_expire) else expires end,
      items = case when p_status in ('ok','empty') then p_items else items end
    where key = p_key and owner = p_owner;
end;
$$;

revoke all on function public.nearby_supplement_claim(text,text,uuid) from public, anon, authenticated;
revoke all on function public.nearby_supplement_finish(text,text,uuid,text,jsonb,integer,integer,integer) from public, anon, authenticated;
grant execute on function public.nearby_supplement_claim(text,text,uuid) to service_role;
grant execute on function public.nearby_supplement_finish(text,text,uuid,text,jsonb,integer,integer,integer) to service_role;
commit;
