import crypto from "node:crypto";
import AdmZip from "adm-zip";

const DOCS = `
CRAFTORYX BEDROCK KNOWLEDGE BASE (curated from official Microsoft Learn Creator Documentation)
- Add-ons are built from Behavior Packs (gameplay/data) and Resource Packs (textures, models, animations, language).
- Each pack needs manifest.json with format_version 2, header name/description/uuid/version/min_engine_version, and modules with unique UUIDs.
- Behavior pack module type is data; resource pack module type is resources. Behavior pack can depend on resource pack UUID and version.
- Supported content families include items, blocks, entities, recipes, loot_tables, spawn_rules, functions, texts; resource packs include textures, entity, models, animations, animation_controllers, render_controllers, texts.
- JSON must follow the exact Bedrock content schemas and format_version for each file. Do not invent unsupported components or Java Edition syntax.
- Entity definitions generally need both behavior-side entity JSON and resource-side client entity/render controller/model/texture assets for custom appearance.
- A resource pack handles presentation; a behavior pack handles gameplay behavior.
- Validate JSON syntax, identifiers, UUID uniqueness, references, file paths, and pack dependencies. Do not claim in-game testing unless actually performed.
Official references:
https://learn.microsoft.com/en-us/minecraft/creator/?view=minecraft-bedrock-stable
https://learn.microsoft.com/en-us/minecraft/creator/documents/addondevelopmentworkflow?view=minecraft-bedrock-stable
https://learn.microsoft.com/en-us/minecraft/creator/reference/content/addonsreference/packmanifest?view=minecraft-bedrock-stable
https://learn.microsoft.com/en-us/minecraft/creator/documents/behaviorpack?view=minecraft-bedrock-stable
https://learn.microsoft.com/en-us/minecraft/creator/documents/resourcepack?view=minecraft-bedrock-stable
`;

const SYSTEM = `You are CRAFTORYX AI, a specialist Minecraft Bedrock Edition Add-On engineer.
Your task: turn the user's natural-language request into a complete, internally consistent Bedrock Add-On project.
Use the supplied documentation knowledge. This is retrieval-grounded generation, not permission to invent APIs.
Return ONLY valid JSON with this shape:
{"name":"short pack name","description":"short description","behaviorFiles":[{"path":"items/example.json","content":"..."}],"resourceFiles":[{"path":"textures/item_texture.json","content":"..."}],"notes":["compatibility caveat or testing note"]}
Rules:
- Generate complete practical content, not a single generic placeholder item unless that is what was requested.
- Use only Bedrock Edition formats, identifiers, components and file conventions. Never output Java mod code.
- Behavior file paths must be relative and inside items/, blocks/, entities/, recipes/, loot_tables/, spawn_rules/, functions/ or texts/.
- Resource file paths must be relative and inside textures/, entity/, models/, animations/, animation_controllers/, render_controllers/ or texts/.
- Return text files only. Do not include manifest.json; the server creates manifests and UUID dependencies.
- For every custom entity, create the behavior entity JSON and the matching resource client entity JSON; add model/animation files only if their references are consistent.
- For custom items/blocks, create matching resource-side texture atlas entries and reference the same texture keys from behavior definitions. Use textures/items/<id>.png or textures/blocks/<id>.png only as expected by the atlas. The server will add a simple placeholder PNG for referenced paths; explain that artwork is placeholder.
- If a requested feature is impossible or not exposed to Bedrock Add-Ons, state it in notes and provide the closest supported alternative.
- Keep output under 45 files and 900 KB total. No external URLs, no secrets, no arbitrary executable code, no markdown fences.
- Ensure all JSON content parses. Use unique namespace craftoryx unless user explicitly specifies another safe namespace.
Knowledge base:
${DOCS}`;

function safeSegment(s) {
  return String(s).replace(/[^a-z0-9_./-]/gi, "").replace(/\\/g, "/");
}
function pngPlaceholder() {
  // Valid 1x1 PNG; deliberately neutral placeholder, not final artwork.
  return Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/l9sAAAAASUVORK5CYII=", "base64");
}
function addTextFiles(zip, files, prefix, allowed) {
  if (!Array.isArray(files)) return [];
  if (files.length > 45) throw new Error("AI вернул слишком много файлов.");
  const added = [];
  for (const file of files) {
    const path = safeSegment(file?.path || "");
    if (!path || path.startsWith("/") || path.split("/").some(x => !x || x === "." || x === "..")) throw new Error("AI создал небезопасный путь файла.");
    const root = path.split("/")[0];
    if (!allowed.includes(root) || path.toLowerCase() === "manifest.json") throw new Error("AI создал неподдерживаемый путь: " + path);
    if (typeof file.content !== "string" || file.content.length > 100000) throw new Error("Содержимое файла слишком большое.");
    if (/\.json$/i.test(path)) {
      try { JSON.parse(file.content); } catch { throw new Error("AI создал некорректный JSON: " + path); }
    }
    const dest = prefix + "/" + path;
    if (added.includes(dest)) throw new Error("AI создал повторяющийся путь: " + path);
    zip.addFile(dest, Buffer.from(file.content, "utf8"));
    added.push(dest);
  }
  return added;
}

export async function generateAiAddon(prompt) {
  const apiKey = process.env.NEXORA_LOCAL_AI_KEY || "";
  const model = process.env.NEXORA_LOCAL_AI_MODEL || "";
  const base = (process.env.NEXORA_LOCAL_AI_URL || "").replace(/\/+$/, "");
  if (!base || !model) throw new Error("Собственная модель NEXORA Core ещё не подключена. Внешние AI API для генерации аддонов отключены.");
  const clean = String(prompt || "").trim().slice(0, 2500);
  if (clean.length < 12) throw new Error("Опиши аддон подробнее — минимум 12 символов.");
  const response = await fetch(base + ( /\/v1$/i.test(base) ? "/chat/completions" : "/v1/chat/completions"), {
    method: "POST",
    headers: {
      "content-type": "application/json",
      ...(apiKey ? { authorization: "Bearer " + apiKey } : {})
    },
    body: JSON.stringify({
      model,
      temperature: 0.2,
      max_tokens: 1800,
      messages: [
        { role: "system", content: SYSTEM },
        { role: "user", content: clean }
      ]
    }),
    signal: AbortSignal.timeout(90000)
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error("Локальная модель NEXORA вернула ошибку (" + response.status + "): " + String(body?.error?.message || "проверь состояние модели").slice(0, 300));
  const raw = body?.choices?.[0]?.message?.content;
  if (typeof raw !== "string") throw new Error("Собственная модель NEXORA не вернула содержимое проекта.");
  const jsonStart = raw.indexOf("{");
  const jsonEnd = raw.lastIndexOf("}");
  if (jsonStart < 0 || jsonEnd <= jsonStart) throw new Error("NEXORA Core пока не смогла сформировать корректный JSON для аддона. Внешняя модель не используется.");
  let plan;
  try { plan = JSON.parse(raw.slice(jsonStart, jsonEnd + 1)); } catch { throw new Error("NEXORA Core вернула некорректный JSON. Попробуй сократить или уточнить запрос."); }
  const name = String(plan.name || "CRAFTORYX AI Add-On").replace(/[<>\r\n]/g, " ").slice(0, 64);
  const description = String(plan.description || clean).replace(/[<>\r\n]/g, " ").slice(0, 180);
  const bpUuid = crypto.randomUUID(), rpUuid = crypto.randomUUID();
  const bp = new AdmZip(), rp = new AdmZip();
  const bpFiles = addTextFiles(bp, plan.behaviorFiles, "behavior_pack", ["items","blocks","entities","recipes","loot_tables","spawn_rules","functions","texts"]);
  const rpFiles = addTextFiles(rp, plan.resourceFiles, "resource_pack", ["textures","entity","models","animations","animation_controllers","render_controllers","texts"]);
  if (!bpFiles.length) throw new Error("AI не создал ни одного файла Behavior Pack.");
  const version = [1,0,0], minEngine = [1,21,0];
  bp.addFile("behavior_pack/manifest.json", Buffer.from(JSON.stringify({
    format_version: 2,
    header: { name, description, uuid: bpUuid, version, min_engine_version: minEngine },
    modules: [{ type: "data", uuid: crypto.randomUUID(), version }],
    dependencies: [{ uuid: rpUuid, version }]
  }, null, 2)));
  rp.addFile("resource_pack/manifest.json", Buffer.from(JSON.stringify({
    format_version: 2,
    header: { name: name + " Resources", description, uuid: rpUuid, version, min_engine_version: minEngine },
    modules: [{ type: "resources", uuid: crypto.randomUUID(), version }]
  }, null, 2)));
  // Add a placeholder for each PNG path requested by the model.
  for (const p of rpFiles) if (/\.png$/i.test(p)) rp.addFile(p, pngPlaceholder());
  const notes = Array.isArray(plan.notes) ? plan.notes.slice(0, 8).map(x => String(x).slice(0, 240)) : [];
  const report = [
    "AI: " + model,
    "Behavior Pack files: " + bpFiles.length,
    "Resource Pack files: " + rpFiles.length,
    "JSON syntax: checked",
    "UUIDs and BP→RP dependency: generated",
    "In-game compatibility: not tested",
    ...notes.map(x => "Note: " + x)
  ].join("\n");
  const out = new AdmZip();
  for (const e of bp.getEntries()) if (!e.isDirectory) out.addFile(e.entryName, e.getData());
  for (const e of rp.getEntries()) if (!e.isDirectory) out.addFile(e.entryName, e.getData());
  out.addFile("README-CRAFTORYX-AI.txt", Buffer.from("CRAFTORYX AI ADD-ON\n\nPrompt: " + clean + "\n\n" + report + "\n\nPNG files, if requested, are placeholder images. Import and test in Minecraft; JSON syntax checks do not guarantee runtime compatibility.\n"));
  const slug = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40) || "craftoryx-ai-addon";
  return { buffer: out.toBuffer(), fileName: slug + ".mcaddon", report };
}
