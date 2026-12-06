import crypto from "node:crypto";
import AdmZip from "adm-zip";

const MAX_ARCHIVE_BYTES = 18 * 1024 * 1024;
const MAX_ENTRIES = 2500;
const MAX_UNPACKED_BYTES = 100 * 1024 * 1024;
const MAX_SINGLE_FILE = 16 * 1024 * 1024;

const categoryMap = {
  block: "blocks", blocks: "blocks", item: "items", items: "items",
  entity: "entity", gui: "gui", environment: "environment",
  particle: "particle", painting: "painting", map: "misc"
};

function safeName(value) {
  return String(value || "minecraft-pack").replace(/[^a-z0-9_-]+/gi, "-").replace(/^-+|-+$/g, "").slice(0, 40) || "minecraft-pack";
}

function textureDestination(path) {
  const normalized = path.replace(/\\/g, "/");
  const parts = normalized.split("/");
  const assetsIndex = parts.indexOf("assets");
  if (assetsIndex < 0 || parts[assetsIndex + 2] !== "textures") return null;
  const namespace = parts[assetsIndex + 1] || "minecraft";
  const tail = parts.slice(assetsIndex + 3);
  if (!tail.length) return null;
  const category = categoryMap[tail[0]] || "misc";
  const rest = tail.slice(1);
  if (!rest.length) return null;
  const safeParts = rest.filter(x => x && x !== "." && x !== "..");
  if (safeParts.length !== rest.length) return null;
  const prefix = namespace === "minecraft" ? "" : safeName(namespace) + "/";
  return "textures/" + category + "/" + prefix + safeParts.join("/");
}

export function buildBedrockTexturePack(input, originalName = "textures.zip") {
  if (!Buffer.isBuffer(input) || input.length < 4 || input.length > MAX_ARCHIVE_BYTES) {
    throw new Error("Архив должен быть ZIP/JAR размером до 18 МБ.");
  }
  let source;
  try { source = new AdmZip(input); } catch { throw new Error("Не удалось открыть архив. Проверь, что это исправный ZIP или JAR."); }
  const entries = source.getEntries();
  if (!entries.length || entries.length > MAX_ENTRIES) throw new Error("В архиве слишком много файлов или он пуст.");
  let unpacked = 0;
  const textures = [];
  for (const entry of entries) {
    const name = String(entry.entryName || "").replace(/\\/g, "/");
    if (entry.isDirectory) continue;
    if (name.startsWith("/") || name.split("/").some(part => part === "..")) continue;
    const size = Number(entry.header?.size || 0);
    unpacked += size;
    if (size > MAX_SINGLE_FILE || unpacked > MAX_UNPACKED_BYTES) throw new Error("Архив слишком большой после распаковки. Лимит — 100 МБ.");
    if (!/\\.(png)$/i.test(name)) continue;
    const dest = textureDestination(name);
    if (!dest) continue;
    const data = entry.getData();
    if (!data?.length || data.length > MAX_SINGLE_FILE) continue;
    textures.push({ dest, data, source: name });
  }
  if (!textures.length) {
    throw new Error("В архиве не найдены PNG-текстуры Minecraft в папках assets/<namespace>/textures/. Код Java-мода нельзя автоматически превратить в Bedrock Add-On.");
  }
  const output = new AdmZip();
  const used = new Set();
  for (const item of textures) {
    if (used.has(item.dest)) continue;
    used.add(item.dest);
    output.addFile(item.dest, item.data);
  }
  const packName = safeName(originalName.replace(/\\.(zip|jar|mcpack|mcaddon)$/i, ""));
  const uuid = () => crypto.randomUUID();
  const manifest = {
    format_version: 2,
    header: {
      name: packName + " — Bedrock Texture Pack",
      description: "Texture assets converted from a Java ZIP/JAR by NEXORA. Textures only; Java code and behavior are not converted.",
      uuid: uuid(),
      version: [1, 0, 0],
      min_engine_version: [1, 20, 0]
    },
    modules: [{ type: "resources", uuid: uuid(), version: [1, 0, 0] }]
  };
  output.addFile("manifest.json", Buffer.from(JSON.stringify(manifest, null, 2)));
  output.addFile("README-NEXORA.txt", Buffer.from(
    "NEXORA — Java textures to Bedrock resource pack\n\n" +
    "Imported PNG textures: " + used.size + "\n" +
    "Source archive: " + originalName + "\n\n" +
    "This pack contains texture files and a Bedrock manifest. It does NOT convert Java mod code, Forge/Fabric loaders, recipes, entities, block behavior, scripts or dependencies. Some textures may need manual atlas/material definitions in Bedrock.\n\n" +
    "Install: open the .mcpack file with Minecraft Bedrock.\n"
  ));
  const blocks = {}, items = {};
  for (const path of used) {
    const file = path.split("/").pop().replace(/\\.png$/i, "");
    if (path.startsWith("textures/blocks/")) blocks[file] = { textures: "textures/blocks/" + file };
    if (path.startsWith("textures/items/")) items[file] = { textures: "textures/items/" + file };
  }
  if (Object.keys(blocks).length) output.addFile("textures/terrain_texture.json", Buffer.from(JSON.stringify({ resource_pack_name: packName, texture_name: "atlas.terrain", padding: 8, num_mip_levels: 4, texture_data: blocks }, null, 2)));
  if (Object.keys(items).length) output.addFile("textures/item_texture.json", Buffer.from(JSON.stringify({ resource_pack_name: packName, texture_name: "atlas.items", texture_data: items }, null, 2)));
  const report = "Готово: " + used.size + " PNG-текстур перенесено в Bedrock resource pack.\n" +
    "Формат: .mcpack (можно импортировать в Minecraft Bedrock).\n" +
    "Важно: это перенос текстур, а не полная конвертация Java-мода в Add-On.";
  return { buffer: output.toBuffer(), fileName: packName + ".mcpack", report, textureCount: used.size };
}
