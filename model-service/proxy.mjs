import http from "node:http";
import { timingSafeEqual } from "node:crypto";

const PORT = Number(process.env.PORT || 10000);
const INTERNAL = (process.env.MODEL_INTERNAL_URL || "http://127.0.0.1:10001").replace(/\\/+$/, "");
const API_KEY = process.env.RIN_MODEL_API_KEY || "";
const MAX_BODY = 64 * 1024;

if (API_KEY.length < 24) {
  console.error("[proxy] RIN_MODEL_API_KEY must contain at least 24 characters.");
  process.exit(1);
}

function authorized(value = "") {
  const token = value.startsWith("Bearer ") ? value.slice(7) : "";
  const a = Buffer.from(token);
  const b = Buffer.from(API_KEY);
  return a.length === b.length && timingSafeEqual(a, b);
}

async function health() {
  try {
    const response = await fetch(INTERNAL + "/health", { signal: AbortSignal.timeout(2500) });
    return response.ok;
  } catch {
    return false;
  }
}

const server = http.createServer(async (req, res) => {
  if (req.method === "GET" && req.url === "/healthz") {
    const ready = await health();
    res.writeHead(ready ? 200 : 503, { "content-type": "application/json", "cache-control": "no-store" });
    res.end(JSON.stringify({ ok: ready, service: "rin-model", inference: ready ? "ready" : "starting" }));
    return;
  }

  if (req.method !== "POST" || req.url !== "/v1/chat/completions") {
    res.writeHead(404, { "content-type": "application/json" });
    res.end(JSON.stringify({ error: { message: "Not found" } }));
    return;
  }
  if (!authorized(req.headers.authorization || "")) {
    res.writeHead(401, { "content-type": "application/json" });
    res.end(JSON.stringify({ error: { message: "Unauthorized" } }));
    return;
  }

  try {
    const chunks = [];
    let size = 0;
    for await (const chunk of req) {
      size += chunk.length;
      if (size > MAX_BODY) {
        res.writeHead(413, { "content-type": "application/json" });
        res.end(JSON.stringify({ error: { message: "Request too large" } }));
        return;
      }
      chunks.push(chunk);
    }
    const body = Buffer.concat(chunks);
    const upstream = await fetch(INTERNAL + "/v1/chat/completions", {
      method: "POST",
      headers: { "content-type": req.headers["content-type"] || "application/json" },
      body,
      signal: AbortSignal.timeout(150000)
    });
    res.writeHead(upstream.status, {
      "content-type": upstream.headers.get("content-type") || "application/json",
      "cache-control": "no-store"
    });
    if (upstream.body) {
      for await (const chunk of upstream.body) res.write(chunk);
    }
    res.end();
  } catch (error) {
    console.error("[proxy] upstream error:", error?.message || error);
    if (!res.headersSent) {
      res.writeHead(502, { "content-type": "application/json" });
      res.end(JSON.stringify({ error: { message: "Model backend unavailable" } }));
    } else {
      res.end();
    }
  }
});

server.listen(PORT, "0.0.0.0", () => console.log(`[proxy] listening on ${PORT}; backend ${INTERNAL}`));
