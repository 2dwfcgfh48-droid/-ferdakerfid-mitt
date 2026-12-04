import { createHandler } from "./handler.mjs";

Deno.serve(createHandler({
  env: (key: string) =>
    key === "NEARBY_GEOAPIFY_FREE_CONFIRMED" ? undefined : Deno.env.get(key),
}));
