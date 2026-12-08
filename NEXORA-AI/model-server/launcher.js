import { spawn } from "node:child_process";
import { loadLocalModelConfig, buildLlamaServerArgs, buildBotEnvironment } from "./config.js";

const config = loadLocalModelConfig();
let modelProcess;
let botProcess;
let stopping = false;

function stop(code = 0) {
  if (stopping) return;
  stopping = true;
  if (botProcess && !botProcess.killed) botProcess.kill("SIGTERM");
  if (modelProcess && !modelProcess.killed) modelProcess.kill("SIGTERM");
  setTimeout(() => process.exit(code), 250).unref();
}

async function waitForModel() {
  for (let attempt = 0; attempt < 120; attempt += 1) {
    if (modelProcess.exitCode !== null) {
      throw new Error(`llama-server exited during startup (code ${modelProcess.exitCode})`);
    }
    try {
      const response = await fetch(`http://${config.host}:${config.port}/health`, {
        signal: AbortSignal.timeout(900)
      });
      if (response.ok) return;
    } catch {}
    await new Promise(resolve => setTimeout(resolve, 500));
  }
  throw new Error("Local Qwen model did not become ready within 60 seconds");
}

process.on("SIGTERM", () => stop(0));
process.on("SIGINT", () => stop(0));

modelProcess = spawn("/usr/local/bin/llama-server", buildLlamaServerArgs(config), {
  stdio: "inherit",
  env: process.env
});
modelProcess.on("error", error => {
  console.error("[NEXORA] Could not start local llama.cpp server:", error.message);
  stop(1);
});
modelProcess.on("exit", (code, signal) => {
  if (!stopping) {
    console.error(`[NEXORA] Local Qwen server exited (code=${code}, signal=${signal})`);
    stop(code || 1);
  }
});

try {
  await waitForModel();
  console.log(`[NEXORA] Local Qwen model ready: ${config.modelName}`);
  botProcess = spawn("node", ["/app/server.js"], {
    cwd: "/app",
    stdio: "inherit",
    env: buildBotEnvironment(process.env, config)
  });
  botProcess.on("error", error => {
    console.error("[NEXORA] Telegram bot process failed to start:", error.message);
    stop(1);
  });
  botProcess.on("exit", (code, signal) => {
    if (!stopping) {
      console.error(`[NEXORA] Telegram bot exited (code=${code}, signal=${signal})`);
      stop(code || 1);
    }
  });
} catch (error) {
  console.error("[NEXORA] Local model startup failed:", error.message);
  stop(1);
}
