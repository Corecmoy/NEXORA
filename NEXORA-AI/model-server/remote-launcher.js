import { spawn } from "node:child_process";
import { loadLocalModelConfig, buildLlamaServerArgs } from "./config.js";

const apiKey = String(process.env.NEXORA_MODEL_API_KEY || "").trim();
if (apiKey.length < 32) {
  console.error("[NEXORA] NEXORA_MODEL_API_KEY must contain at least 32 characters.");
  process.exit(1);
}

const port = Number(process.env.PORT || 10000);
if (!Number.isInteger(port) || port < 1 || port > 65535) {
  console.error("[NEXORA] Invalid PORT.");
  process.exit(1);
}

const base = loadLocalModelConfig(process.env);
const config = { ...base, host: "0.0.0.0", port };
const args = [...buildLlamaServerArgs(config), "--api-key", apiKey];

console.log(`[NEXORA] Starting protected remote Qwen endpoint on port ${port}; model=${config.modelName}`);
const model = spawn("/usr/local/bin/llama-server", args, {
  cwd: "/app",
  stdio: "inherit",
  env: process.env
});

let stopping = false;
function stop(code = 0) {
  if (stopping) return;
  stopping = true;
  if (!model.killed) model.kill("SIGTERM");
  setTimeout(() => process.exit(code), 250).unref();
}
process.on("SIGTERM", () => stop(0));
process.on("SIGINT", () => stop(0));
model.on("error", error => {
  console.error("[NEXORA] Could not start llama-server:", error.message);
  stop(1);
});
model.on("exit", (code, signal) => {
  if (!stopping) {
    console.error(`[NEXORA] llama-server exited (code=${code}, signal=${signal})`);
    stop(code || 1);
  }
});
