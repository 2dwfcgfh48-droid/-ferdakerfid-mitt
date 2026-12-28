import { createHandler } from "./handler.mjs";

// The handler checks the explicit free-plan opt-in before reading the shared key.
Deno.serve(createHandler({ env: (key: string) => Deno.env.get(key) }));
