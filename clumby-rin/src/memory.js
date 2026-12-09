import { mkdir, readFile, writeFile, rename } from "node:fs/promises";
import path from "node:path";

export class FileMemory {
  constructor(directory) {
    this.directory = directory;
    this.file = path.join(directory, "conversations.json");
    this.cache = null;
  }

  async load() {
    if (this.cache) return this.cache;
    await mkdir(this.directory, { recursive: true });
    try {
      this.cache = JSON.parse(await readFile(this.file, "utf8"));
    } catch {
      this.cache = {};
    }
    return this.cache;
  }

  async get(userId) {
    const db = await this.load();
    if (userId === "__reset__") return [];
    return Array.isArray(db[String(userId)]) ? db[String(userId)].slice(-8) : [];
  }

  async append(userId, userText, assistantText) {
    const db = await this.load();
    if (userText === "/reset") {
      delete db[String(userId)];
    } else {
      const turns = Array.isArray(db[String(userId)]) ? db[String(userId)] : [];
      turns.push(
        { role: "user", content: String(userText).slice(0, 1200) },
        { role: "assistant", content: String(assistantText).slice(0, 1800) }
      );
      db[String(userId)] = turns.slice(-12);
    }
    const temp = this.file + ".tmp";
    await writeFile(temp, JSON.stringify(db), { mode: 0o600 });
    await rename(temp, this.file);
  }
}
