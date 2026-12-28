import { createHandler } from "./handler.mjs";

// Free use approved for this project's market feed only. An explicit setting
// (including "0") takes precedence. Other projects still require opt-in.
const approvedProject = "https://omvfsaokykpclzecfqlw.supabase.co";
function env(key: string) {
  const value = Deno.env.get(key);
  if (key === "NEARBY_GEOAPIFY_FREE_CONFIRMED" && value === undefined &&
      Deno.env.get("SUPABASE_URL") === approvedProject) return "1";
  return value;
}
Deno.serve(createHandler({ env }));
