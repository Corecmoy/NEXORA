import test from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, rm, readFile } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { FileMemory } from "../src/memory.js";

test("memory persists recent turns and reset clears them", async () => {
  const dir = await mkdtemp(path.join(os.tmpdir(), "rin-memory-"));
  try {
    const memory = new FileMemory(dir);
    await memory.append("42", "Привет", "Здарова");
    assert.deepEqual(await memory.get("42"), [
      { role: "user", content: "Привет" },
      { role: "assistant", content: "Здарова" }
    ]);
    await memory.append("42", "/reset", "");
    assert.deepEqual(await memory.get("42"), []);
    const raw = JSON.parse(await readFile(path.join(dir, "conversations.json"), "utf8"));
    assert.equal(raw["42"], undefined);
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
});
