-- Run only after removing the nearby-supplement Edge Function.
-- These statements remove only the objects created for this function.
begin;
drop function if exists public.nearby_supplement_finish(text, text, uuid, text, jsonb, integer, integer, integer);
drop function if exists public.nearby_supplement_claim(text, text, uuid);
drop table if exists nearby_supplement_private.cooldown;
drop table if exists nearby_supplement_private.cache;
drop table if exists nearby_supplement_private.budget;
drop schema if exists nearby_supplement_private;
commit;
