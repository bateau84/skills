// OpenCode 2.6.7 discovers this file as plugins/kiln-observer.js in the private profile.
// Observe the session context at this hook, before any further provider transformations.
import { createHash } from "node:crypto"
import { appendFileSync, constants } from "node:fs"

const ambient = new Set(["core/instructions", "core/cwd-instructions", "core/skill-guidance"])
const digest = (text) => createHash("sha256").update(text, "utf8").digest("hex")

function observe({ agent, model, system, tools }) {
  const parts = system.map((part) => part.text)
  // Other rendered sources include the current date and workspace. They are covered
  // by the full system hashes but do not imply that a guidance file was loaded.
  const guidance = system.flatMap((part) => part.metadata?.experimental?.instructions ?? [])
    .filter((source) => ambient.has(source.key)).map((source) => source.text)
  if (!parts.length || ![...parts, ...guidance].every((text) => typeof text === "string")) return
  const selection = [model?.providerID, model?.id, model?.variant]
  const observation = {
    agent_match: agent === "kiln-pair",
    role_marker: parts.some((text) => text.includes("KILN_NATIVE_02")),
    model_match: selection.every((value) => typeof value === "string" && value.length > 0)
      ? model.providerID === "openai" && model.id === "gpt-6-luna" && model.variant === "low"
      : null,
    check_visible: Object.hasOwn(tools, "kiln_check"),
    system_count: parts.length,
    system_sha256: parts.map(digest),
    ambient_count: guidance.length,
    ambient_sha256: guidance.map(digest),
  }
  appendFileSync(new URL("../observations.jsonl", import.meta.url), JSON.stringify(observation) + "\n", {
    mode: 0o600,
    flag: constants.O_WRONLY | constants.O_APPEND | constants.O_CREAT | constants.O_NOFOLLOW,
  })
}

export default {
  id: "kiln-observer",
  async setup(ctx) {
    await ctx.session.hook("context", (event) => {
      try {
        observe(event)
      } catch {
        // Missing telemetry is unknown. Never interrupt a worker or log its private context.
      }
    })
  },
}
