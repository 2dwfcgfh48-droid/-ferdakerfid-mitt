begin;
-- Use the same caller-visible trips as nearby-supplement. Fail closed on an
-- installation without trip row security.
do $$ begin
 if not (select relrowsecurity from pg_class where oid='public.trips'::regclass) then
   raise exception 'Trip row security required';
 end if;
end $$;
create table public.nearby_favorites (
 trip_id uuid not null references public.trips(id) on delete cascade,
 category text not null check (category in ('sights','events','food','outdoors','webcams','practical')),
 item_key text not null check (octet_length(item_key) between 1 and 32000),
 snapshot jsonb not null check (jsonb_typeof(snapshot)='object' and octet_length(snapshot::text)<=32000),
 -- Source URLs and event dates can exceed the B-tree key limit.
 item_digest uuid generated always as (md5(item_key)::uuid) stored,
 primary key (trip_id,category,item_digest)
);
alter table public.nearby_favorites enable row level security;
revoke all on public.nearby_favorites from public,anon,authenticated;
grant select,insert,delete on public.nearby_favorites to authenticated;
create policy trip_visible on public.nearby_favorites for all to authenticated
 using (exists(select 1 from public.trips t where t.id=nearby_favorites.trip_id))
 with check (exists(select 1 from public.trips t where t.id=nearby_favorites.trip_id));
commit;
