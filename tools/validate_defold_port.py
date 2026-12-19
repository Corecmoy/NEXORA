#!/usr/bin/env python3
"""Static feature and asset-contract checks for the Defold migration slice."""
from __future__ import annotations
import json
import re
import sys
import struct
from pathlib import Path

root = Path(__file__).resolve().parents[1]
project = root / "defold"
lua = (project / "main/main.gui_script").read_text(encoding="utf-8")
story_source = (project / "data/story.json").read_text(encoding="utf-8")
godot_source = (root / "scripts/pixel_game.gd").read_text(encoding="utf-8")
builder = (root / "tools/build_defold_assets.py").read_text(encoding="utf-8")
audio_builder = (root / "patches/pererabotka_original_audio.py").read_text(encoding="utf-8")
animation_generator = (root / "tools/generate_mascot_animation_frames.py").read_text(encoding="utf-8")
world_generator = (root / "tools/generate_world_asset_library.py").read_text(encoding="utf-8")
item_generator = (root / "tools/generate_item_and_world_art.py").read_text(encoding="utf-8")
item_validator = (root / "tools/validate_item_animation_frames.py").read_text(encoding="utf-8")
gui = (project / "main/main.gui").read_text(encoding="utf-8")
rooms = [
    "office","corridor","workshop","restroom","public_park","generator_shed",
    "reception","archive","security_room","cafeteria","locker_room","infirmary",
    "loading_bay","storage","service_tunnel","roof","city_street","ivan_home",
    "mayak_cafe","parts_storage","springlock_room","old_hopper_store"
]
links = {
    0:[1,19],1:[0,6,7,3,9,4,2],2:[1,5],3:[1,11],4:[1,16,21],5:[2,14],
    6:[1,7,8,9],7:[6,10,12],8:[6,9,13],9:[6,10,11],10:[7,9,11,12],
    11:[3,9,10,13],12:[7,10,13,14],13:[8,11,12,14],14:[5,12,13,15],
    15:[14],16:[4,17,18],17:[16],18:[16],19:[0,20],20:[19],21:[4]
}
assert len(rooms) == 22 and len(set(rooms)) == 22
for room, neighbors in links.items():
    for neighbor in neighbors:
        assert neighbor in links and neighbor != room, f"Invalid room edge: {room} -> {neighbor}"
# Room passages are intentionally directed in places; validate that the AI route graph
# matches the actual doorway table instead of incorrectly requiring every passage to be two-way.
links_start = lua.index("local LINKS = {")
links_end = lua.index("\nlocal DOORS = {", links_start)
links_source = lua[links_start:links_end]
actual_links = {}
for match in re.finditer(r"\[(\d+)\]\s*=\s*\{([^}]*)\}", links_source):
    actual_links[int(match.group(1))] = [int(value) for value in re.findall(r"\d+", match.group(2))]
assert actual_links == links, "Defold AI route graph differs from the audited 22-room graph"
doors_start = lua.index("local DOORS = {")
doors_end = lua.index("\nlocal DAY_TARGETS", doors_start)
doors_source = lua[doors_start:doors_end]
door_edges = set()
for match in re.finditer(r"\[(\d+)\]\s*=\s*\{([^}]*)\}", doors_source):
    for target in re.finditer(r"\[(\d+)\]\s*=", match.group(2)):
        door_edges.add((int(match.group(1)), int(target.group(1))))
route_edges = {(room, neighbor) for room, neighbors in links.items() for neighbor in neighbors}
assert route_edges == door_edges, "AI route graph must match every physical directed doorway"
# Every room must remain reachable from the office through the directed passage graph.
reachable = {0}
frontier = [0]
while frontier:
    current = frontier.pop()
    for neighbor in links[current]:
        if neighbor not in reachable:
            reachable.add(neighbor)
            frontier.append(neighbor)
assert reachable == set(range(22)), f"Unreachable rooms from office: {sorted(set(range(22)) - reachable)}"

# Runtime input actions must all have a physical/touch binding.
bindings = (project/"input"/"game.input_binding").read_text(encoding="utf-8")
bound_actions = set(re.findall(r'action:\s*"([^"]+)"', bindings))
runtime_actions = set(re.findall(r'action_id\s*==\s*hash\("([^"]+)"\)', lua))
assert runtime_actions <= bound_actions, f"Runtime actions without bindings: {sorted(runtime_actions - bound_actions)}"

# Local helper declarations must be unique; duplicate local functions silently shadow earlier definitions.
local_functions = re.findall(r"^local function ([A-Za-z0-9_]+)\s*\(", lua, re.MULTILINE)
duplicates = sorted({name for name in local_functions if local_functions.count(name) > 1})
assert not duplicates, f"Duplicate local function declarations: {duplicates}"
assert "main_collection = /main/main.collectionc" in (project/"game.project").read_text()
assert 'texture: "/assets/rooms.atlas"' in gui
assert 'texture: "/assets/characters.atlas"' in gui
assert 'texture: "/assets/items.atlas"' in gui
assert 'texture: "/assets/mascot_actions.atlas"' in gui
assert 'texture: "/assets/human_actions.atlas"' in gui
assert 'texture: "/assets/props.atlas"' in gui
assert 'if self.day_mode or self.night==1 then return' in lua, "First night and daytime must keep mascots stationary"
for expected in ['unlock=2','unlock=3','unlock=4','unlock=5','unlock=6']:
    assert expected in lua, f"Missing staged mascot unlock: {expected}"
assert 'if self.room==10 and self.player_x>=214 and self.player_x<=244 and self.player_y>=110 and self.player_y<=143 then' in lua, "Locker hiding must match the original H-04 interaction bounds"
assert 'sys.save' in lua and 'sys.load' in lua
pause_start = lua.index("local function toggle_pause(self)")
pause_end = lua.index("local function trigger_jumpscare(self,enemy,message)", pause_start + 1)
pause_source = lua[pause_start:pause_end]
assert "self.left=false; self.right=false; self.up=false; self.down=false" in pause_source
assert "self.touch_dir=0; self.touch_depth=0; self.touch_id=nil" in pause_source
assert "self.running=false" in pause_source and "save_game(self)" in pause_source
assert "if self.room_transition_pending then" in pause_source and "self.player_x=self.room_transition_start_x or self.player_x or 160" in pause_source and "self.room_transition_pending=nil" in pause_source, "Pausing during a doorway animation must roll back before saving"
assert lua.index("local function save_game(self)") < pause_start, "Pause checkpoint must call an already-defined save helper"
update_start = lua.index("function update(self,dt)")
pause_guard = lua.index("if self.started and self.paused then", update_start)
player_face_update = lua.index("update_player_face(self,dt)", update_start)
assert pause_guard < player_face_update, "Pause must freeze the player face animation clock"
transition_update = lua.index("if self.room_transition_pending then", update_start)
assert pause_guard < transition_update, "Pause guard must run before room-transition timers"
input_start = lua.index("function on_input(self,action_id,action)")
pause_input_guard = lua.index("if self.started and self.paused then", input_start)
first_input_action = lua.index('if action_id==hash("left") then', input_start)
assert pause_input_guard < first_input_action, "Paused input must be blocked before gameplay actions"
pause_input_block = lua[pause_input_guard:first_input_action]
assert 'action_id==hash("pause") and action.pressed' in pause_input_block
assert 'action_id==hash("touch") and action.pressed and action.y>=318 and action.y<=348 and action.x>=544 and action.x<=616' in pause_input_block
assert "refresh_ui(self)" in pause_input_block and "return" in pause_input_block
assert 'action_id==hash("touch") and action.pressed and action.y>=318 and action.y<=348 and action.x>=544 and action.x<=616' in pause_input_block, "Touch pause hitbox must match its visible button"
assert 'elseif action.y>=318 and action.y<=348 and action.x>=466 and action.x<514 then' in lua and 'elseif action.y>=318 and action.y<=348 and action.x>=544 and action.x<=616 then toggle_pause(self)' in lua, "Watch and pause touch zones must be disjoint"
assert 'self.watch_button=new_box(490,333,48,30' in lua, "Watch button visual bounds must match its touch zone"
pause_block = lua[pause_guard:transition_update]
assert "refresh_ui(self)" in pause_block and "return" in pause_block, "Paused update must refresh UI and stop gameplay clocks"
assert 'commute_active=self.commute_active' in lua and 'safe_save_boolean(data.commute_active,false)' in lua
assert 'cleanup_active=self.cleanup_active' in lua and 'cleanup_spots=self.cleanup_done' in lua
cleanup_function=lua[lua.index('local function clean_office_spot'):lua.index('\nlocal function ',lua.index('local function clean_office_spot')+25)]
assert cleanup_function.count('save_game(self)')==1 and cleanup_function.index('save_game(self)')>cleanup_function.index('say(self,"МУСОР УБРАН. ОСТАЛОСЬ МЕСТ: "..left..".",2)'), "Every office cleanup pickup must be checkpointed, including partial progress"
assert 'meal_used_this_night=self.meal_used_this_night' in lua and 'medicine_used_this_night=self.medicine_used_this_night' in lua
load_block=lua[lua.index('local function load_game'):lua.index('\nlocal function ',lua.index('local function load_game')+25)]
assert 'self.meal_used_this_night=safe_save_boolean(data.meal_used_this_night,false)' in load_block
assert 'self.medicine_used_this_night=safe_save_boolean(data.medicine_used_this_night,false)' in load_block
assert 'local saved_pickups=safe_save_table(data.canister_pickups,{false,false})' in load_block and 'self.canister_pickups={safe_save_boolean(saved_pickups[1],false),safe_save_boolean(saved_pickups[2],false)}' in load_block, "Consumed supplies must restore their saved availability state"
assert 'canister_pickups=self.canister_pickups' in lua and 'canister_pickups=self.canister_pickups' in lua[lua.index('local function save_game'):lua.index('local function load_game')]

assert 'self.meal_used_this_night=false; self.medicine_used_this_night=false' in lua
assert 'УСТАЛОСТЬ -42%' in lua and 'ПСИХИКА +38%' in lua
assert 'function set_camera' in lua and 'camera_channel' in lua
assert 'local CAMERA_ROOMS = {0,1,2,3,5,6,7,8,9,10,11,12,13,14,15}' in lua
assert 'camera_mascot_nodes' in lua and 'MOTION DETECTED' in lua and 'camera_scanlines' in lua
assert 'local function update_mascot_eyes(nodes,mascot,clock,look,threat)' in lua and 'MASCOT_EYE_DATA' in lua
assert 'local function refresh_map_overlay(self)' in lua and 'local function choose_map_room(self,room)' in lua
assert 'local function inventory_page_text(self)' in lua and 'self.inventory_tabs[i]' in lua
assert 'local function toggle_map(self)' in lua and 'if not self.tablet then' in lua
assert 'self.selected_note_index' in lua and 'note.body' in lua
assert 'self.locker_frame' in lua and 'self.spring_frame' in lua
assert 'set_visible(self.player,false)' in lua and 'set_visible(self.player,true)' in lua
assert 'self.selected_note_index' in lua and 'note.body' in lua
assert 'self.locker_frame' in lua and 'self.spring_frame' in lua
assert 'local function activate_menu_selection(self)' in lua and 'local function continue_game(self)' in lua
assert 'springlock_double_click' in lua and 'metal_body_shift' in lua
assert 'self.ending_backdrop' in lua and 'self.ending_summary' in lua
assert 'local function trigger_jumpscare(self,enemy,message)' in lua and 'self.jumpscare_timer=1.15' in lua
assert 'mascot_chase_sting' in lua and 'jumpscare_sting' in lua
assert 'if self.dead and (self.jumpscare_timer or 0)>0 then' in lua
assert 'ending_kind=self.ending_kind' in lua and 'local ending_aliases={truth="secret",escape="standard",sealed="bad"}' in lua
assert 'if self.ended or self.dead then interact(self)' in lua
assert 'secret={' in lua and 'standard={' in lua and 'bad={' in lua
assert 'АРХИВ H-01' in lua and 'АВАРИЙНЫЙ ЛИФТ РАЗБЛОКИРОВАН' in lua
assert 'self.springlock_active and self.springlock_stage<3' in lua and 'not self.springlock_active and self.springlock_stage==0' in lua
assert 'ПРУЖИННЫЙ МЕХАНИЗМ СОРВАЛСЯ' in lua and 'save_game(self)' not in lua[lua.index('if self.springlock_timer>=12 then'):lua.index('if self.day_mode then',lua.index('if self.springlock_timer>=12 then'))]
assert 'gui.set_enabled(self.player,not self.hidden and not self.springlock_active and not (self.dead and (self.jumpscare_timer or 0)>0) and (not self.camera or camera_player_visible))' in lua
assert 'local function inventory_page_text(self)' in lua and 'self.inventory_tabs[i]' in lua
assert 'elseif self.inventory then' in lua and 'self.inventory_page' in lua
assert 'map_destination_room' in lua and 'route_rooms[room]' in lua and 'БЫСТРОГО ПЕРЕМЕЩЕНИЯ НЕТ' in lua
assert 'elseif not self.camera and enemy.room==self.room then' in lua, "Stunned mascots must remain visible in their room"
assert 'camera_player_visible' in lua and 'update_mascot_eyes(self.camera_eye_nodes[i]' in lua
assert 'advance_location_objective' in lua and 'LOCATION_NOTE_BODIES' in lua
assert 'if self.room==19 then' in lua and 'self.spare_parts_taken' in lua
assert 'if self.room==21 then' in lua and 'self.old_store_searched' in lua
assert 'cafe_clue_heard' in lua and 'РАССКАЗ ХОЗЯЙКИ КАФЕ' in lua
assert 'hopper_first_store' in lua and 'parts_inventory' in lua
assert 'set_music' in lua and 'set_room_ambience' in lua and 'play_audio' in lua
assert 'player_y' in lua and 'depth_move' in lua
assert 'function update_mascots' in lua
assert not re.search(r'андроид|android|NPC UNIT 13F|ЗАПИСЬ О СОЗДАНИИ ИВАНА|ПРОФИЛЬ ИВАНА НЕ НАЙДЕН', lua + story_source + godot_source, re.IGNORECASE), 'Removed player-origin reveal must not return in either implementation'
assert 'ИВАН' in lua and 'ИВАН' in godot_source, 'Ivan must remain a playable/story character'
assert 'ПОДМЕНА ЛИЧНЫХ ДЕЛ' in lua and 'АРХИВ ГОЛОСОВ СОХРАНЁН' in lua
assert 'ЗАПИСЬ О СОЗДАНИИ ИВАНА' not in lua and 'андроид' not in lua.lower()
assert 'enemy.x=move_toward(enemy.x,enemy.last_x,chase_speed*dt)' in lua
assert 'enemy.y=move_toward(enemy.y,enemy.last_y,chase_speed*0.42*dt)' in lua
assert 'elseif self.current_music=="chase_theme" and not self.dead and not self.ended and not self.story_active then' in lua
assert 'local function start_boris_call(self,midcall)' in lua
assert 'local function start_intro(self)' in lua and 'local function advance_intro(self)' in lua
assert 'local function select_gallery_character(self,index)' in lua
assert 'gallery_signature_action' in lua and 'pose~=self.gallery_pose' in lua
assert 'mascot_actions' in lua and 'human_actions' in lua
assert r"\\n" not in lua, "Lua strings must contain real line-break escapes, not literal backslash-n text"
assert 'НАСТРОЙКИ И УПРАВЛЕНИЕ' in lua and 'АРХИВ ПЕРСОНАЖЕЙ' in lua
assert 'ПРЕДЫСТОРИЯ / 18:42' in lua and 'HOPPER INC. / 19:38' in lua
assert 'local function answer_boris_call(self)' in lua and 'local function advance_boris_call(self)' in lua
assert 'boris_midcall_sent' in lua and 'ВХОДЯЩИЙ ЗВОНОК · БОРИС' in lua
assert 'input: KEY_Q' in (project/"input"/"game.input_binding").read_text()
assert 'action_id==hash("up")' in lua and 'action_id==hash("down")' in lua
assert 'НАРУЧНЫЕ ЧАСЫ · HOPPER INC.' in lua
assert 'self.commute_active=true' in lua and 'commute_scare_stage' in lua
assert 'load_story_data' in lua and 'begin_story' in lua and 'advance_story' in lua
assert (project/'data/story.json').is_file(), 'Original story chapters must be bundled'
assert (project/'data/story.lua').is_file(), 'Compiled Lua story module must be generated'
story_text=(project/"data/story.json").read_text(encoding="utf-8")
for forbidden in ["личное дело заведено задолго до", "оформили раньше, чем я подписал договор", "ПРОФИЛЬ СОТРУДНИКА АКТИВИРОВАН", "сотрудник с моим именем, хотя я пришёл сюда только сейчас"]:
    assert forbidden not in story_text, f"Deferred Ivan-origin reveal leaked into first game: {forbidden}"
assert 'function set_room' in lua
assert 'if not self.day_mode and (next_room==16 or next_room==17 or next_room==18)' in lua
assert 'self.player_noise_timer=1.25' in lua and 'self.player_noise_strength=1.0' in lua
assert 'play_audio("sfx","door_handle_turn",0.38)' in lua
assert 'local function update_prop_interaction(self)' in lua
assert 'self.world_prop_node_index=nil' in lua
assert 'gui.set_scale(node,vmath.vector3(scale,scale,1))' in lua
assert 'local function update_door_interaction(self)' in lua
assert 'local hidden_props={}' in lua and 'self.canister_pickups[canister_index]' in lua
assert 'elseif self.room==11 and name=="medicine_bottle" and self.medicine_used_this_night then' in lua
assert 'elseif self.room==9 and name=="lunch_tray" and self.meal_used_this_night then' in lua
assert 'if x<=250 then' in lua and 'target="canister"' in lua
assert 'target="lunch_tray"' in lua and 'action_name="pickup"; held_item="drink"' in lua
assert 'elseif x>=200 then' in lua and 'target="medicine_bottle"' in lua
assert 'local preferred=self.player_x<160 and 2 or 4' in lua

assert 'gui.set_rotation(self.interaction_door_leaf,vmath.quat_rotation_z(math.rad(angle*facing)))' in lua
assert 'gui.set_pivot(self.interaction_door_leaf,gui.PIVOT_W)' in lua
assert 'FRAMES = 180' in animation_generator, "Authored character action generator must keep its 180-frame source cycle"
assert '"peek"' in animation_generator and '"blink"' in animation_generator and '"use_switch"' in animation_generator
assert '"door": {"idle": 96, "open": 96, "close": 96, "damaged": 96}' in world_generator
assert 'micro_x = __import__("math").sin(phase * 3.0)' in world_generator
assert 'total_source_frame_count' in builder
assert 'self.world_prop_open[prop_key]=(action_name=="open")' in lua
assert 'save_game(self)' in lua[lua.index('local function play_world_prop_action'):lua.index('local function play_player_action')]
assert 'local persistent_open=open_key and self.world_prop_open and self.world_prop_open[open_key]' in lua
assert 'if self.world_prop_open and self.world_prop_open[prop_key] then' in lua
assert 'world_prop_source_frame_count = world_library_manifest["frame_count"]' in builder
assert 'generate_mascot_animation_frames.py' in builder and 'validate_mascot_animation_frames.py' in builder
assert 'generate_world_asset_library.py' in builder and 'validate_world_asset_library.py' in builder
assert 'range(24)' in item_generator and 'for frame in range(24)' in builder

assert 'gui.set_rotation(self.interaction_door_inset,vmath.quat_rotation_z(math.rad(angle*facing)))' in lua
assert 'self.world_prop_target=="generator" or self.world_prop_target=="monitor"' in lua
assert 'gui.set_scale(self.player,vmath.vector3(self.player_facing or 1,1,1))' in lua
assert 'local ok,sizes=pcall(require,"data.props")' in lua and 'PROP_SIZES=sizes' in lua
assert 'local PROP_Y = {' in lua and 'local prop_y=PROP_Y[name] or positions[i][2]' in lua
assert 'for i=1,5 do' in lua and 'local room_props = {' in lua
room_block = lua.split("local room_props = {", 1)[1].split("local source_props=room_props[self.room]", 1)[0]
placed_props = set(re.findall(r'"([a-z_]+)"', room_block))
source_props = set(re.findall(r'^    "([^"]+)": \("', world_generator, re.MULTILINE))
assert len(placed_props) >= 60 and not (placed_props - source_props), "Room layouts reference missing world prop art"
assert len(re.findall(r'^        \[(?:[0-9]|1[0-9]|2[01])\]=', room_block, re.MULTILINE)) == 22

assert 'local mascot_facing=(self.player_x<self.visible_mascot.x) and -1 or 1' in lua and 'play_audio("sfx","door_hinge_creak",0.38)' in lua
assert 'self.camera=false' in lua and 'self.flashlight_on=false' in lua
assert 'id="madam_saldo", name="Мадам Сальдо", unlock=5, room=4' in lua
assert 'id="ping", name="Пинг", unlock=4, room=5' in lua
assert 'self.mascots[4].room=3' in lua and 'self.mascots[4].last_room=3' in lua
assert 'local route_starts={1,2,4,5,1}' in lua
assert 'local MASCOT_VISION = {66,58,62,68,102}' in lua
assert 'local MASCOT_HEARING = {122,88,138,108,116}' in lua
assert 'local MASCOT_LOCKER_TIME = {5.2,3.7,4.6,6.8,3.0}' in lua
assert 'fuel=self.fuel, threat=self.threat' in lua
assert 'springlock_safe_window=self.springlock_safe_window' in lua and 'self.springlock_safe_window=safe_save_boolean(data.springlock_safe_window,false)' in lua, "Springlock timing window must survive save/load"
assert 'self.fuel=150' in lua and 'self.fuel=math.max(0,self.fuel-dt)' in lua
assert 'local power_drain=0.012+(self.flashlight_on and 0.009 or 0)+(self.camera and 0.008 or 0)+shutter_drain' in lua
assert 'local psyche_drain=0.012' in lua and 'self.threat>9' in lua
assert 'local function player_step_sound(self,is_running)' in lua
assert 'player_step_gravel' in lua and 'player_step_metal' in lua and 'player_step_tile' in lua
assert 'local ambient_rooms=' in lua and 'car_passby' in lua and 'door_hinge_creak' in lua
assert 'self.tasks_done=self.tasks_done+1' in lua and 'local pickup_index=self.player_x<160 and 1 or 2' in lua
assert 'local is_running=self.running and is_moving and self.fatigue<96' in lua
assert 'self.player_noise_timer=is_running and 1.05 or 0.82' in lua
assert 'local function play_world_prop_action(self)' in lua
assert 'self.world_active_item_timer=0.9' in lua and 'gui.play_flipbook(self.active_item_icon,active_animation)' in lua
assert 'gui.play_flipbook(self.held_item,held_name.."_idle")' in lua
assert 'play_audio("sfx","character_cloth_rustle",0.35)' in lua
assert 'item_actions = ("idle", "pickup", "use", "inspect", "drop", "damaged", "open", "close")' in builder
assert 'item_animation_frame_count' in builder and 'item_animation_group_count' in builder
assert 'validate_item_animation_frames.py' in builder and 'item_svg = SVG / "item_sprites"' in builder
assert 'FRAMES = 24' in item_validator and 'checked != 2304' in item_validator
held_items=set(re.findall(r'held_item="([^"]+)"', lua))
atlas_items=set(re.findall(r'^\s*"([^"]+)":', item_generator, re.MULTILINE))
assert not (held_items-atlas_items), f"Missing item atlas entries: {held_items-atlas_items}"

assert 'write_atlas(ASSETS / "items.atlas", [], item_animations)' in builder
for sound in ("key_jingle","drawer_open","drawer_close","door_handle_turn","glass_clink","object_drop","bench_creak","chair_creak","crate_drag","tool_clank","springlock_double_click","mechanical_whirr","generator_switch","vending_dispense","character_cloth_rustle"):
    assert f'"{sound}"' in audio_builder, f"Missing generated prop sound: {sound}"
assert 'save_version=4' in lua and 'local function safe_save_number' in lua
assert 'Unsupported save version' in lua and 'flashlight_owned=self.flashlight' in lua
assert 'world_prop_open=self.world_prop_open' in lua and 'player_facing=self.player_facing' in lua
assert 'hidden=self.hidden' in lua and 'self.hidden=safe_save_boolean(data.hidden,false)' in lua, "Locker concealment must survive save/load"
interact=lua[lua.index('local function interact(self)'):lua.index('\nlocal function ',lua.index('local function interact(self)')+25)]
assert 'self.hidden=false; set_visible(self.player,true); say(self,"ВЫ ВЫШЛИ ИЗ ШКАФЧИКА.",2)\n        save_game(self); return' in interact, "Leaving locker must immediately checkpoint concealment state"
assert 'self.hidden=true; self.mascot_search=0; set_visible(self.player,false)\n        say(self,"ВЫ СПРЯТАЛИСЬ В ШКАФЧИК H-04. НЕ ШУМИТЕ.",3)\n        save_game(self); return' in interact, "Entering locker must immediately checkpoint concealment state"
assert 'sleep_transition_timer=self.sleep_transition_timer' in lua and 'self.sleep_transition_timer=safe_save_number(data.sleep_transition_timer,0,0,2.2)' in lua, "Day-to-night transition must resume after save/load"
restart=lua[lua.index('local function restart_current_night'):lua.index('\nlocal function ',lua.index('local function restart_current_night')+25)]
assert 'schedule_office_cleanup(self)' in restart and 'self.selected_note_index=1' in restart, "Restarting after the finale must reset the office event schedule and journal selection"
assert 'self.cleanup_event_checked=false' not in restart, "Finale restart must reset cleanup_checked through the schedule helper"
assert 'self.world_prop_open={}' in restart and 'self.ending_kind=""' in restart, "A new campaign after the finale must reset opened world props and ending state"
assert 'self.run_habit=0; self.flashlight_habit=0; self.hopper_was_watched=false' in restart, "A new campaign must clear mascot learning from the previous run"
assert 'local function journal_window_start(notes,selected)' in lua and 'local first=journal_window_start(notes,selected)' in lua and 'for i=first,math.min(#notes,first+4) do' in lua, "Journal must show a moving five-note window around the selected entry"
assert 'local marker=i==selected and "▶ " or "• "' in lua, "Journal selection marker must match the displayed note"
assert 'self.selected_note_index=math.max(1,(self.selected_note_index or #self.notes)-1); save_game(self); refresh_ui(self)' in lua
assert 'self.selected_note_index=math.min(#self.notes,(self.selected_note_index or 0)+1); save_game(self); refresh_ui(self)' in lua
assert 'local first=journal_window_start(self.notes,self.selected_note_index)' in lua and 'self.selected_note_index=math.max(first,math.min(#self.notes,first+row)); save_game(self); refresh_ui(self)' in lua
assert 'if self.room==10 and name=="locker" then prop_key=prop_key..":"..i end' in lua
assert 'if self.room==10 and target=="locker" and self.world_prop_node_index then' in lua
assert '[2]={"generator","canister","endoskeleton","canister","toolbox"}' in lua
assert '[10]={"locker","bench","shelf","crate","locker"}' in lua

assert 'self.world_prop_state_key=prop_key' in lua and 'local open_key=self.world_prop_state_key or' in lua

assert 'for key,value in pairs(saved_open) do' in lua
assert 'tablet_owned=self.tablet' in lua and 'evidence_collected=self.evidence' in lua
assert 'park_clue_collected=self.park_clue' in lua and 'readable_notes=self.notes' in lua
assert 'source_location_objectives[room-5]=self.location_objectives[room]==true' in lua
assert 'location_objectives=source_location_objectives' in lua and 'location_objectives_by_room=self.location_objectives' in lua
assert 'local saved_objectives=safe_save_table(data.location_objectives_by_room,data.location_objectives or {})' in lua
assert 'self.location_objectives[room]=safe_save_boolean(objective_value,false)' in lua
assert 'local legacy_target_layout=version<4 and not has_room_keyed_objectives' in lua
assert 'if legacy_target_layout or has_room_keyed_objectives then' in lua and 'objective_value=saved_objectives[room]' in lua and 'objective_value=saved_objectives[index]' in lua
assert 'cleanup_event_checked=self.cleanup_checked' in lua and 'cleanup_spots=self.cleanup_done' in lua
assert 'home_letter_read=self.home_letter' in lua and 'day_intro_pending=self.day_intro_pending' in lua
assert 'day_target=self.day_target' in lua and 'self.day_target=math.floor(safe_save_number(data.day_target,DAY_TARGETS[self.night] or -1,-1,21))' in lua
assert 'safe_save_boolean(data.flashlight_owned,data.flashlight or false)' in lua
assert 'safe_save_boolean(data.evidence_collected,data.evidence or false)' in lua
assert 'safe_save_boolean(data.park_clue_collected,data.park_clue or false)' in lua
assert 'local saved_mascots=data.mascots' in lua and 'if valid then self.mascots=saved_mascots end' in lua
assert 'for _,note in ipairs(saved_notes) do' in lua and '#self.notes>=200' in lua
assert 'local SAVE_FILE = sys.get_save_file("com.hopper.pererabotka","pererabotka.save")' in lua
assert 'pcall(sys.save,SAVE_FILE,data)' in lua
assert 'pcall(sys.load,SAVE_FILE)' in lua
assert '"/pererabotka.save"' not in lua, "Save data must use the platform-specific writable save directory"
assert 'local ok,result = pcall(sys.save,SAVE_FILE,data)' in lua
assert 'if ok and result~=false then' in lua, "A false sys.save result must not be reported as a successful save"
assert 'self.has_save=false' in lua and 'return false' in lua
assert 'self.has_save=true' in lua and 'return true' in lua
assert 'local function reset_mascots_for_new_shift(self)' in lua
assert 'enemy.cooldown=12+(i-1)*3' in lua
assert 'self.tasks_done=(self.tasks_done or 0)+1' in lua
assert 'for room=6,15 do if not self.location_objectives[room]' in lua
assert 'NPC UNIT 13F' not in lua and 'андроид' not in lua.lower()
assert 'local function play_player_action(self,action,duration)' in lua
assert 'gui.play_flipbook(self.player,"ivan_"..action)' in lua
assert 'self.story_line_duration=math.max(3.6,math.min(9,2.8+#self.story_text/34))' in lua
assert 'local phase_lengths={9,13,8,22,9}' in lua
assert 'self.story_portrait' in lua
assert 'local LOCATION_HOTSPOTS = {' in lua
assert 'local LOCATION_UNLOCK_NIGHT = {[6]=1,[7]=2,[8]=2,[9]=3,[10]=3,[11]=3,[12]=4,[13]=4,[14]=5,[15]=6}' in lua
assert 'math.abs(self.player_x-target_x)>13' in lua
assert 'self.sleep_transition_timer=2.2' in lua
assert 'Иван, я нашла старую фотографию у папы.' in lua
assert 'ПИСЬМО ИЗ ДОМА' in lua and 'Медведь не должен был покидать склад' in lua
assert 'local function tick_mascot_footsteps(self,dt)' in lua
assert 'local ambient_rooms=' in lua and 'self.body_audio_clock' in lua
assert 'local function update_lighting(self)' in lua
assert 'self.flashlight_beam=' in lua and 'self.held_item=' in lua
assert 'self.story_line_duration=math.max(3.6,math.min(9,2.8+#self.story_text/34))' in lua
assert 'local phase_lengths={9,13,8,22,9}' in lua
assert 'local function reset_mascots_for_new_shift(self)' in lua
assert 'ROOM_NAMES' in lua and 'LINKS' in lua
assert 'if (x>=214 and x<=244) or x<65 then target="locker"; action_name="open"; held_item="keyring"' in lua, "Room 10 hiding zone must match the locker prop selection"
assert 'f\'{door}<g transform="{transform}"><g transform="{source_transform}">{body}</g>{articulation}{face}{cue}</g></g></svg>\'' in animation_generator, "Generated character SVG must close every transform group"
assert 'walk_000.svg' in animation_generator and 'walk_075.svg' in animation_generator, "Walk aliases must use the generator's three-digit frame naming"
assert 'action.y>=318 and action.y<=348 and action.x>=544 and action.x<=616 then toggle_pause(self)' in lua, "Pause touch hitbox must match its visible button"
assert 'action.y>=318 and action.y<=348 and action.x>=466 and action.x<514 then' in lua, "Watch touch hitbox must not overlap adjacent controls"
assert 'action.y>=318 and action.y<=348 and action.x>=374 and action.x<=446 then' in lua and 'new_box(410,333,72,30' in lua, "Camera button and touch hitbox must be aligned"
assert 'action.y>=318 and action.y<=348 and action.x>=326 and action.x<374 then self.touch_depth=1' in lua, "Depth and camera touch zones must be disjoint"
assert 'action.y>=10 and action.y<=54 and action.x>=304 and action.x<=376 then self.running=true' in lua, "Top-row touch controls must match their visible hitboxes"
assert 'if x<66 then target="shutter"; action_name=self.left_shutter and "open" or "close"; held_item="keyring"' in lua, "Left office shutter must animate in the correct direction"
assert 'elseif x>250 then target="shutter"; action_name=self.right_shutter and "open" or "close"; held_item="keyring"' in lua, "Right office shutter must animate in the correct direction"
assert 'elseif x>=66 and x<116 then target="door"; action_name="open"; held_item="keyring"' in lua, "Office exits must use the doorway interaction animation"
assert 'elseif x>=202 and x<=246 then target="locker"; action_name="open"; held_item="keyring"' in lua, "Office equipment pickup must animate the locker, not the shutters"
assert 'self.player_x>=214 and self.player_x<=244 and self.player_y>=110 and self.player_y<=143 then hint="E — СПРЯТАТЬСЯ В ШКАФЧИК H-04"' in lua, "Locker hint must match the original H-04 hide zone"
assert 'local function room_exit_target(self)' in lua and 'local day_exit=room_exit_target(self)' in lua and 'local exit_target=room_exit_target(self)' in lua, "All room exits must use the original room-specific interaction zones"
assert '(self.room==15 and (self.player_x or 160)>250)' in lua and '(self.room==20 and (self.player_x or 160)>245)' in lua and '(self.room==21 and (self.player_x or 160)>265)' in lua and 'transition_door_x=270' in lua, "Dual exits to one destination must preserve the side Ivan actually uses"

assert 'if x<55 then return 0' in lua and 'elseif x<95 then return 6' in lua and 'elseif x<125 then return 7' in lua, "Corridor exits must preserve the original broad room ranges"
assert 'if x<45 then return 1 elseif x>270 then return 11 end' in lua, "Restroom exits must preserve the original broad room ranges"
assert 'if x<45 then' in lua and 'return self.night>=5 and 21 or 1' in lua, "Park exit must depend on daytime and the fifth-night unlock"
assert 'elseif x>=214 and x<=244 then return nil' in lua, "The H-04 locker zone must take priority over the changing-room exit"
assert 'nearest_door(' not in lua, "Player exits must not depend on a narrow nearest-door radius"
assert 'if self.room==10 and self.player_x>=214 and self.player_x<=244 then' in lua and 'ПОДОЙДИТЕ К ШКАФЧИКУ H-04 И НАЖМИТЕ E.' in lua, "The locker prompt must remain when Ivan is outside the hide depth"
assert 'local target=room_exit_target(self)' in lua and 'elseif target then hint="E — ДВЕРЬ: "..ROOM_NAMES[target+1]' in lua, "Doorway hints must use the same broad exit zones as interactions"
assert 'nearest_door(' not in lua, "No gameplay or hint path may use the old narrow nearest-door radius"
exit_contracts = [
    "if x>=66 and x<90 then return 19",
    "elseif x>=90 and x<116 then return 1",
    "elseif x<95 then return 6",
    "elseif x<125 then return 7",
    "elseif x<190 then return 3",
    "elseif x<205 then return 9",
    "elseif x<265 then return 4",
    "if x<38 then return 1 elseif x>250 then return 5 end",
    "if x<45 then return 1 elseif x>270 then return 11 end",
    "return self.night>=5 and 21 or 1",
    "if x<40 then return 2 elseif x>260 then return 14 end",
    "if x<55 then return 1",
    "elseif x>245 then return 8",
    "elseif x>=214 and x<=244 then return nil",
    "if x<55 then return 3 elseif x<125 then return 9 elseif x<250 then return 10 else return 13 end",
    "if x<52 then return 4 elseif x<125 then return 17 elseif x<220 then return 18 end",
    "elseif room==17 or room==18 then",
    "if x<55 or (x>245 and (self.springlock_stage or 0)>=3) then return 19",
    "if x<55 or x>265 then return 4"
]
for contract in exit_contracts:
    assert contract in lua, f"Missing original room-exit rule: {contract}"
assert 'local day_exit=room_exit_target(self)' in lua and 'local exit_target=room_exit_target(self)' in lua
assert 'if self.day_quest_done then' in lua and 'ПОЗДНО. ПОРА ДОМОЙ, ПЕРЕОДЕТЬСЯ И ЛЕЧЬ СПАТЬ.' in lua, "Completed daytime route must direct Ivan home from the street"
assert 'В СТОЛОВОЙ ОСТАЛИСЬ ХОЛОДНЫЕ ПОДНОСЫ.' in lua and 'ВЕТЕР ГУЛЯЕТ МЕЖДУ АНТЕННАМИ.' in lua, "Rooms 9 and 15 must retain their original interaction feedback"
assert 'НА ЗЕРКАЛЕ БОЛЬШЕ НИЧЕГО НЕТ.' in lua and 'ДО КОМПАНИИ ОСТАЛОСЬ НЕМНОГО. НЕ ОГЛЯДЫВАЙТЕСЬ.' in lua, "Completed clue and commute interactions must retain their source feedback"






if len(sys.argv) > 1:
    manifest_path = Path(sys.argv[1])
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["room_count"] == 22
    assert manifest["room_logical_size"] == [640, 360], "Room plates must render at the full 640x360 viewport resolution"
    assert manifest["character_count"] == 10
    assert manifest["character_pose_count"] == 849
    assert manifest["mascot_action_frame_count"] <= manifest["mascot_action_group_count"] * 24
    assert manifest["human_action_frame_count"] <= manifest["human_action_group_count"] * 24
    assert manifest["mobile_runtime_frame_policy"] == {"loop_frames_max": 12, "action_frames_max": 12, "jumpscare_frames_max": 24, "source_frames_preserved": True}
    assert manifest["mascot_action_group_count"] == 245
    assert manifest["human_action_group_count"] == 255
    assert manifest["item_icon_count"] == 12
    assert manifest["item_animation_frame_count"] == 2097
    assert manifest["item_animation_group_count"] == 96
    assert manifest["item_atlas_frame_count"] == 2097
    assert manifest["character_source_frame_count"] == 90000
    assert manifest["world_prop_source_frame_count"] == 35040
    assert manifest["total_source_frame_count"] == 127986
    assert manifest["world_prop_count"] == 115
    assert manifest["imported_inventory_icon_count"] == 9
    assert manifest["imported_object_count"] == 30
    assert manifest["imported_effect_animation_count"] == 14
    assert manifest["imported_effect_frame_count"] == 102
    assert manifest["release_ui_asset_count"] == 66
    assert manifest["story_chapter_count"] == 12
    for atlas in ["rooms.atlas","characters.atlas","mascot_actions.atlas","human_actions.atlas","items.atlas","props.atlas","effects.atlas","release_ui.atlas"]:
        assert (project/"assets"/atlas).is_file(), f"Missing atlas: {atlas}"
    assert (project/"assets"/"characters.atlas").read_text().count("animations {") == 20
    assert (project/"assets"/"mascot_actions.atlas").read_text().count("animations {") == 245
    assert (project/"assets"/"human_actions.atlas").read_text().count("animations {") == 255
    assert (project/"assets"/"items.atlas").read_text().count("animations {") == 96
    props_atlas = (project/"assets"/"props.atlas").read_text()
    # Every generated prop, imported object animation frame, and car-loop frame
    # contributes an images block to the atlas.
    assert props_atlas.count("images {") == manifest["world_prop_count"] + 24
    assert props_atlas.count("animations {") == 31
    assert 'id: "locker"' in props_atlas and "/assets/graphics_pack/imported/objects/locker/locker_closed.png" in props_atlas
    assert 'id: "door"' in props_atlas and "/assets/graphics_pack/imported/objects/door/door_closed.png" in props_atlas
    assert "/assets/props/car_sedan_loop_00.png" in props_atlas and "/assets/props/car_sedan_loop_23.png" in props_atlas
    release_ui_atlas=(project/"assets"/"release_ui.atlas").read_text(encoding="utf-8")
    assert release_ui_atlas.count("animations {") == 66
    for animation_id in ["menu_menu_background","menu_logo","menu_badge_betta","buttons_btn_new_normal","buttons_btn_continue_selected","extra_icon_camera","tablet_tablet_open"]:
        assert f'id: "{animation_id}"' in release_ui_atlas, f"Missing NEXORA release UI animation: {animation_id}"
    effects_atlas=(project/"assets"/"effects.atlas").read_text(encoding="utf-8")
    assert effects_atlas.count("animations {") == 14
    assert effects_atlas.count("images {") == 102
    assert (project/"data"/"props.lua").is_file()
    for name in rooms:
        assert (project/"assets"/"rooms"/f"{name}.png").is_file(), f"Missing room PNG: {name}"
        png=(project/"assets"/"rooms"/f"{name}.png").read_bytes()
        assert png[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG: {name}"
        # Room plates are rendered at native 960x540 resolution for the mobile runtime.
        assert struct.unpack(">II",png[16:24]) == (960,540), f"Room plate is not 960x540: {name}"
    characters_atlas=(project/"assets"/"characters.atlas").read_text(encoding="utf-8")
    mascot_atlas=(project/"assets"/"mascot_actions.atlas").read_text(encoding="utf-8")
    for name in ["ivan","bublik","miss_murr","madam_saldo","ping","hopper"]:
        assert f"/assets/graphics_pack/imported/characters/{name}/idle/" in characters_atlas
        assert f"/assets/graphics_pack/imported/characters/{name}/walk/" in characters_atlas
    for name in ["bublik","miss_murr","madam_saldo","ping","hopper"]:
        assert f'id: "{name}_jumpscare"' in mascot_atlas
        assert f"/assets/graphics_pack/imported/characters/{name}/jumpscare/" in mascot_atlas
        assert f'id: "{name}_mechanical"' in mascot_atlas
        assert f"/assets/graphics_pack/imported/characters/{name}/type/" in mascot_atlas
    items_atlas=(project/"assets"/"items.atlas").read_text(encoding="utf-8")
    imported_inventory_paths={
        "flashlight": "flashlight/flashlight_off.png",
        "keyring": "key/key_normal.png",
        "notebook": "notebook/notebook_normal.png",
        "canister": "oilcan/oilcan_normal.png",
        "medicine": "medkit/medkit_normal.png",
        "cassette": "tape/tape_normal.png",
        "badge": "keycard/keycard_normal.png",
        "fuse": "fuse/fuse_normal.png",
        "springlock_tool": "screwdriver/screwdriver_normal.png",
    }
    for name in ["flashlight","tablet","keyring","notebook","canister","medicine","drink","toolbox","cassette","badge","fuse","springlock_tool"]:
        if name in imported_inventory_paths:
            assert f"/assets/graphics_pack/imported/inventory/{imported_inventory_paths[name]}" in items_atlas
        else:
            assert (project/"assets"/"items"/f"{name}_idle_00.png").is_file(), f"Missing item idle frame: {name}"
        assert (project/"assets"/"items"/f"{name}_pickup_07.png").is_file(), f"Missing item pickup frame: {name}"
        assert (project/"assets"/"items"/f"{name}_pickup_23.png").is_file(), f"Missing final item pickup frame: {name}"
    human_atlas=(project/"assets"/"human_actions.atlas").read_text(encoding="utf-8")
    assert "/assets/graphics_pack/imported/characters/ivan/talk/" in human_atlas
    for name in ["asya","boris","cafe_owner","arkady"]:
        assert (project/"assets"/"human_actions"/f"{name}_talk_11.png").is_file(), f"Missing sampled talk frame: {name}"
print("Defold migration static checks passed: 22-room graph, staged mascot AI, restricted locker, saves, cinematic actions and generated art contracts.")
