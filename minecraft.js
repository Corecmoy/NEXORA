import crypto from "node:crypto";
import zlib from "node:zlib";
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
  return String(value || "craftoryx-pack").replace(/[^a-z0-9_-]+/gi, "-").replace(/^-+|-+$/g, "").slice(0, 40) || "craftoryx-pack";
}
function crc32(buf) {
  let c = 0xffffffff;
  for (const byte of buf) { c ^= byte; for (let k=0;k<8;k++) c = (c >>> 1) ^ (0xedb88320 & -(c & 1)); }
  return (c ^ 0xffffffff) >>> 0;
}
function makePng() {
  const w=16,h=16, raw=Buffer.alloc((w*4+1)*h);
  for(let y=0;y<h;y++) {
    const row=y*(w*4+1); raw[row]=0;
    for(let x=0;x<w;x++) {
      const i=row+1+x*4, edge=x===0||y===0||x===15||y===15, checker=((x>>2)+(y>>2))%2===0;
      raw[i]=edge?35:(checker?91:65); raw[i+1]=edge?45:(checker?176:139); raw[i+2]=edge?55:(checker?75:63); raw[i+3]=255;
    }
  }
  const chunk=(type,data)=>{const t=Buffer.from(type),len=Buffer.alloc(4),crc=Buffer.alloc(4);len.writeUInt32BE(data.length);crc.writeUInt32BE(crc32(Buffer.concat([t,data])));return Buffer.concat([len,t,data,crc]);};
  const ihdr=Buffer.alloc(13);ihdr.writeUInt32BE(w,0);ihdr.writeUInt32BE(h,4);ihdr[8]=8;ihdr[9]=6;
  return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk("IHDR",ihdr),chunk("IDAT",zlib.deflateSync(raw)),chunk("IEND",Buffer.alloc(0))]);
}
function textureDestination(path) {
  const parts=path.replace(/\\/g,"/").split("/"), idx=parts.indexOf("assets");
  if(idx<0||parts[idx+2]!=="textures")return null;
  const ns=parts[idx+1]||"minecraft",tail=parts.slice(idx+3);
  if(!tail.length)return null;
  const category=categoryMap[tail[0]]||"misc",rest=tail.slice(1);
  if(!rest.length||rest.some(x=>!x||x==="."||x===".."))return null;
  return "textures/"+category+"/"+(ns==="minecraft"?"":safeName(ns)+"/")+rest.join("/");
}
function validateEntries(source) {
  const entries=source.getEntries();
  if(!entries.length||entries.length>MAX_ENTRIES)throw new Error("Архив пуст или содержит слишком много файлов.");
  let total=0;
  for(const e of entries){if(e.isDirectory)continue;const n=String(e.entryName||"").replace(/\\/g,"/");if(n.startsWith("/")||n.split("/").includes(".."))throw new Error("В архиве обнаружен небезопасный путь.");const size=Number(e.header?.size||0);total+=size;if(size>MAX_SINGLE_FILE||total>MAX_UNPACKED_BYTES)throw new Error("Распакованный архив превышает лимит 100 МБ.");}
  return entries;
}
function zipBuffer(zip){return zip.toBuffer();}

export function buildBedrockTexturePack(input, originalName="textures.zip") {
  if(!Buffer.isBuffer(input)||input.length<4||input.length>MAX_ARCHIVE_BYTES)throw new Error("Архив должен быть ZIP/JAR размером до 18 МБ.");
  let source;try{source=new AdmZip(input);}catch{throw new Error("Не удалось открыть ZIP/JAR.");}
  const entries=validateEntries(source),textures=[];
  for(const e of entries){if(e.isDirectory)continue;const name=String(e.entryName||"").replace(/\\/g,"/");if(!/\\.png$/i.test(name))continue;const dest=textureDestination(name);if(!dest)continue;const data=e.getData();if(data?.length&&data.length<=MAX_SINGLE_FILE)textures.push({dest,data});}
  if(!textures.length)throw new Error("Не найдены PNG-текстуры в assets/<namespace>/textures/. Java-код Forge/Fabric не конвертируется.");
  const output=new AdmZip(),used=new Set();
  for(const t of textures){if(used.has(t.dest))continue;used.add(t.dest);output.addFile(t.dest,t.data);}
  const packName=safeName(originalName.replace(/\\.(zip|jar|mcpack|mcaddon)$/i,"")),uuid=()=>crypto.randomUUID();
  output.addFile("manifest.json",Buffer.from(JSON.stringify({format_version:2,header:{name:packName+" — Bedrock Texture Pack",description:"Textures converted by CRAFTORYX. Textures only; Java code and behavior are not converted.",uuid:uuid(),version:[1,0,0],min_engine_version:[1,20,0]},modules:[{type:"resources",uuid:uuid(),version:[1,0,0]}]},null,2)));
  output.addFile("README-CRAFTORYX.txt",Buffer.from("CRAFTORYX — Java textures to Bedrock resource pack\n\nImported PNG textures: "+used.size+"\nJava mod code, Forge/Fabric loaders, recipes, entities and behavior are not converted. Some textures may need manual atlas/material definitions.\n"));
  const blocks={},items={};
  for(const path of used){const file=path.split("/").pop().replace(/\\.png$/i,"");if(path.startsWith("textures/blocks/"))blocks[file]={textures:"textures/blocks/"+file};if(path.startsWith("textures/items/"))items[file]={textures:"textures/items/"+file};}
  if(Object.keys(blocks).length)output.addFile("textures/terrain_texture.json",Buffer.from(JSON.stringify({resource_pack_name:packName,texture_name:"atlas.terrain",padding:8,num_mip_levels:4,texture_data:blocks},null,2)));
  if(Object.keys(items).length)output.addFile("textures/item_texture.json",Buffer.from(JSON.stringify({resource_pack_name:packName,texture_name:"atlas.items",texture_data:items},null,2)));
  return {buffer:zipBuffer(output),fileName:packName+".mcpack",report:"Перенесено PNG-текстур: "+used.size+". Это resource pack; Java-код и поведение не перенесены.",textureCount:used.size};
}

export function buildMcAddonFromZip(input, originalName="addon.zip") {
  if(!Buffer.isBuffer(input)||input.length<4||input.length>MAX_ARCHIVE_BYTES)throw new Error("ZIP должен быть размером до 18 МБ.");
  let source;try{source=new AdmZip(input);}catch{throw new Error("Не удалось открыть ZIP.");}
  const entries=validateEntries(source),files=[];
  for(const e of entries){if(e.isDirectory)continue;const name=String(e.entryName||"").replace(/\\/g,"/");const data=e.getData();if(!data?.length)continue;files.push({name,data});}
  const manifests=files.filter(f=>f.name.split("/").pop()==="manifest.json");
  const packRoots=[];
  for(const mf of manifests){
    try{
      const json=JSON.parse(mf.data.toString("utf8"));
      if(!json.header?.uuid||!Array.isArray(json.modules)||!json.modules.length)continue;
      const root=mf.name.slice(0,-"manifest.json".length);
      const type=json.modules.some(m=>m.type==="resources")?"resource":json.modules.some(m=>m.type==="data"||m.type==="script")?"behavior":null;
      if(type)packRoots.push({root,type,manifest:json});
    }catch{}
  }
  if(!packRoots.length)throw new Error("В ZIP не найден корректный Bedrock manifest.json. Пришли ZIP с папкой behavior_pack и/или resource_pack либо с готовым манифестом.");
  const out=new AdmZip(),seen=new Set(),types=new Set();
  for(const pack of packRoots){
    const folder=pack.type==="resource"?"resource_pack":"behavior_pack";types.add(pack.type);
    for(const f of files){if(!f.name.startsWith(pack.root))continue;const rel=f.name.slice(pack.root.length);if(!rel||rel.split("/").includes(".."))continue;const dest=folder+"/"+rel;if(seen.has(dest))continue;seen.add(dest);out.addFile(dest,f.data);}
  }
  if(!seen.size)throw new Error("Манифест найден, но файлы пакета отсутствуют.");
  const name=safeName(originalName.replace(/\\.(zip|mcaddon|mcpack)$/i,""));
  const report="Проверено файлов: "+seen.size+". Найдено пакетов: "+types.size+" ("+[...types].join(", ")+").";
  out.addFile("README-CRAFTORYX.txt",Buffer.from("CRAFTORYX ZIP → MCADDON\n\n"+report+"\nИсходные файлы перенесены без изменения логики. Если в ZIP отсутствует behavior pack или resource pack, CRAFTORYX не создаёт его автоматически.\n"));
  return {buffer:zipBuffer(out),fileName:name+".mcaddon",report};
}

export function buildPromptAddon(prompt) {
  const description=String(prompt||"").trim().slice(0,700);
  if(description.length<8)throw new Error("Опиши аддон подробнее — минимум 8 символов.");
  const clean=description.replace(/[<>]/g," ").replace(/\\s+/g," ").trim();
  const slug=safeName(clean.split(" ").slice(0,5).join("-"));
  const displayName=clean.slice(0,48);
  const bpUuid=crypto.randomUUID(),rpUuid=crypto.randomUUID(),bpModule=crypto.randomUUID(),rpModule=crypto.randomUUID();
  const bp=new AdmZip(),rp=new AdmZip(),png=makePng();
  bp.addFile("manifest.json",Buffer.from(JSON.stringify({format_version:2,header:{name:"CRAFTORYX "+displayName,description:"Generated from prompt: "+clean,uuid:bpUuid,version:[1,0,0],min_engine_version:[1,20,0]},modules:[{type:"data",uuid:bpModule,version:[1,0,0]}],dependencies:[{uuid:rpUuid,version:[1,0,0]}]},null,2)));
  rp.addFile("manifest.json",Buffer.from(JSON.stringify({format_version:2,header:{name:"CRAFTORYX "+displayName+" Resources",description:"Generated starter resources",uuid:rpUuid,version:[1,0,0],min_engine_version:[1,20,0]},modules:[{type:"resources",uuid:rpModule,version:[1,0,0]}]},null,2)));
  const itemId="craftoryx:"+slug;
  bp.addFile("items/"+slug+".json",Buffer.from(JSON.stringify({format_version:"1.20.50",minecraft:itemId.split(":")[0]==="craftoryx"?{item:{description:{identifier:itemId,menu_category:{category:"items"}},components:{"minecraft:icon":slug,"minecraft:display_name":{value:displayName},"minecraft:max_stack_size":64}}}:{},},null,2)));
  rp.addFile("textures/item_texture.json",Buffer.from(JSON.stringify({resource_pack_name:"craftoryx_generated",texture_name:"atlas.items",texture_data:{[slug]:{textures:"textures/items/"+slug}}},null,2)));
  rp.addFile("textures/items/"+slug+".png",png);
  rp.addFile("texts/languages.json",Buffer.from(JSON.stringify(["en_US","ru_RU"])));
  rp.addFile("texts/en_US.lang",Buffer.from("item.craftoryx:"+slug+".name="+displayName+"\n"));
  rp.addFile("texts/ru_RU.lang",Buffer.from("item.craftoryx:"+slug+".name="+displayName+"\n"));
  const out=new AdmZip();
  for(const e of bp.getEntries())if(!e.isDirectory)out.addFile("behavior_pack/"+e.entryName,e.getData());
  for(const e of rp.getEntries())if(!e.isDirectory)out.addFile("resource_pack/"+e.entryName,e.getData());
  out.addFile("README-CRAFTORYX.txt",Buffer.from("CRAFTORYX PROMPT ADD-ON\n\nPrompt: "+clean+"\n\nСгенерирован стартовый аддон с пользовательским предметом и временной текстурой-заглушкой. Сложные мобы, AI, анимации, рецепты и скриптовые механики не реализованы автоматически. Отредактируй JSON и PNG под свою идею.\n"));
  return {buffer:zipBuffer(out),fileName:slug+".mcaddon",report:"Создан стартовый Add-On: предмет «"+displayName+"», Behavior Pack + Resource Pack. Для сложных механик потребуется доработка."};
}
