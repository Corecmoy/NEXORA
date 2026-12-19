#!/usr/bin/env python3
import json, os, re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART=os.path.join(ROOT,"assets","art")
actors={
 "mascot_sprites":["miss_murr","madam_saldo","bublik","hopper","ping"],
 "human_sprites":["cafe_owner","arkady","boris","asya"],
 "player_sprites":["ivan"]
}
sprites={}
sprite_files=0
for folder,names in actors.items():
    base=os.path.join(ART,folder)
    if not os.path.isdir(base): continue
    for filename in os.listdir(base):
        if not filename.lower().endswith(".svg"): continue
        matched=None
        for actor in sorted(names,key=len,reverse=True):
            if filename.startswith(actor+"_"):
                matched=actor; break
        if not matched: continue
        stem=filename[:-4]
        rest=stem[len(matched)+1:]
        m=re.match(r"^(.*)_([0-9]{2})(?:_(front|side|back))?$",rest)
        if not m: continue
        action,frame,direction=m.group(1),int(m.group(2)),m.group(3) or "any"
        sprites.setdefault(matched,{}).setdefault(action,{}).setdefault(direction,[]).append((frame,"art/"+folder+"/"+filename))
        sprite_files+=1
for actor in sprites.values():
    for actions in actor.values():
        for direction,frames in actions.items():
            frames.sort(key=lambda x:x[0])
            actions[direction]=[p for _,p in frames]
backgrounds={}
bgdir=os.path.join(ART,"room_backgrounds")
if os.path.isdir(bgdir):
    for fn in os.listdir(bgdir):
        if fn.endswith(".svg"): backgrounds[fn[:-4]]="art/room_backgrounds/"+fn
release_files=0
rel=os.path.join(ROOT,"assets","release_import")
if os.path.isdir(rel):
    for dp,_,files in os.walk(rel):
        release_files+=sum(1 for f in files if f.lower().endswith((".svg",".png",".webp",".jpg",".jpeg")))
out={"backgrounds":backgrounds,"sprites":sprites,"counts":{"sprite_files":sprite_files,"release_files":release_files}}
with open(os.path.join(ROOT,"assets","asset-index.json"),"w",encoding="utf-8") as f:
    json.dump(out,f,ensure_ascii=False,separators=(",",":"))
print("Indexed",sprite_files,"sprite files;",len(sprites),"actors;",len(backgrounds),"backgrounds;",release_files,"release assets")
