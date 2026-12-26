extends Node2D
## PERERABOTKA — native 2D pixel-horror mode.
## 320x180 gameplay coordinates are rendered on a 640x360 viewport for finer pixel detail.

const W := 320
const H := 180
const NIGHT_LENGTH := 360.0
const ROOM_NAMES := ["ОФИС", "КОРИДОР", "МАСТЕРСКАЯ", "ТУАЛЕТ", "ПАРК", "ГЕНЕРАТОРНАЯ", "РЕСЕПШЕН", "АРХИВ", "ПОСТ ОХРАНЫ", "СТОЛОВАЯ", "РАЗДЕВАЛКА", "МЕДПУНКТ", "ПОГРУЗОЧНАЯ", "СКЛАД", "ТЕХНИЧЕСКИЙ ТОННЕЛЬ", "КРЫША", "ГОРОДСКАЯ УЛИЦА", "ДОМ ИВАНА", "КАФЕ «У МАЯКА»", "СКЛАД ЗАПЧАСТЕЙ", "КОМНАТА SPRINGLOCK", "СТАРЫЙ МАГАЗИН ХОППЕРА"]
const ROOM_HINTS := [
    "ПЕРЕЖИВИТЕ СМЕНУ. СЛЕДИТЕ ЗА ПИТАНИЕМ.",
    "НЕ СТОЙТЕ В ТЕМНОТЕ.",
    "ЗДЕСЬ МОЖНО НАЙТИ ЗАПАСЫ.",
    "ЗЕРКАЛО НЕ ВСЕГДА ПОКАЗЫВАЕТ ПРАВДУ.",
    "ПАРК ЗА ПРЕДЕЛАМИ ЗДАНИЯ. НЕ ЗАДЕРЖИВАЙТЕСЬ.",
    "КАНИСТРА НУЖНА ДЛЯ ГЕНЕРАТОРА.",
    "ПРИЁМНАЯ. ЗДЕСЬ ДОЛЖНЫ БЫЛИ ВСТРЕЧАТЬ СОТРУДНИКОВ.",
    "АРХИВ КАДРОВЫХ ДЕЛ. ЧАСТЬ ПАПОК ВСКРЫТА.",
    "ПОСТ ОХРАНЫ. МОНИТОРЫ НЕ ВСЕГДА ПОКАЗЫВАЮТ ПРАВДУ.",
    "СТОЛОВАЯ. СМЕНА ПИТАНИЯ ОСТАНОВЛЕНА.",
    "РАЗДЕВАЛКА ПЕРСОНАЛА. ШКАФЧИКИ НЕ ВСЕ ПУСТЫ.",
    "МЕДПУНКТ. ЖУРНАЛ ПОСЕЩЕНИЙ ИСЧЕЗ.",
    "ПОГРУЗОЧНАЯ. ВОРОТА ЗАКЛИНИЛО.",
    "СКЛАД. ПРОВЕРЬТЕ ЯЩИКИ И СТЕЛЛАЖИ.",
    "ТЕХНИЧЕСКИЙ ТОННЕЛЬ. НЕ ВЫКЛЮЧАЙТЕ ФОНАРЬ.",
    "КРЫША. ВЕТЕР ЗАГЛУШАЕТ ШАГИ.",
    "УТРОМ ГОРОД ОТКРЫТ ДЛЯ ПРОГУЛОК. ВЕЧЕРОМ ВОЗВРАЩАЙТЕСЬ В КОМПАНИЮ.",
    "ДОМ ИВАНА. СТАРЫЕ ФОТОГРАФИИ И СЕМЕЙНЫЕ СЕКРЕТЫ.",
    "КАФЕ «У МАЯКА». ХОЗЯЙКА ПОМНИТ СТАРУЮ ПОСТАВКУ.",
    "СКЛАД ЗАПЧАСТЕЙ. ЭНДОСКЕЛЕТЫ РАЗОБРАНЫ НА УЗЛЫ.",
    "КОМНАТА SPRINGLOCK. НЕ ТРОГАЙТЕ МЕХАНИЗМ БЕЗ ВНИМАНИЯ.",
    "ПЕРВЫЙ МАГАЗИН ХОППЕРА. ЗДЕСЬ ВСЁ НАЧАЛОСЬ — И КТО-ТО ПОСТАРАЛСЯ, ЧТОБЫ ЭТО ЗАБЫЛИ."
]
const MASCOTS := ["Бублик", "Мисс Мурр", "Мадам Сальдо", "Пинг", "Хоппер"]
const MASCOT_ART_KEYS := ["bublik", "miss_murr", "madam_saldo", "ping", "hopper"]
const MASCOT_COLORS := [Color("#b77c43"), Color("#b7b1a2"), Color("#398f83"), Color("#9baeb7"), Color("#5b453d")]

var room := 0
var day_mode := false
var day_intro_pending := false
var day_quest_done := false
var boris_call_stage := 0 # 0 idle, 1 incoming, 2 connected
var boris_call_lines: Array[String] = []
var boris_call_index := 0
var boris_line_clock := 0.0
var boris_line_duration := 3.0
var boris_call_night := 0
var boris_midcall_sent := false
var boris_ring_clock := 0.0
var commute_active := false
var sleep_transition_timer := 0.0
var commute_scare_stage := 0
var commute_scare_flash := 0.0
var commute_pause_timer := 0.0
var home_letter_read := false
var cafe_clue_heard := false
var springlock_stage := 0
var springlock_timer := 0.0
var springlock_safe_window := false
var springlock_death_armed := false
var springlock_inside := false
var spare_parts_taken := false
var old_store_searched := false
var player_x := 160.0
var player_y := 143.0
var facing := 1
var move_speed := 62.0
var night := 1
var night_clock := 0.0
var power := 100.0
var psyche := 100.0
var fatigue := 0.0
var meal_used_this_night := false
var medicine_used_this_night := false
var fuel := 0.0
var generator_on := false
var canisters := 0
var canister_pickups := [false, false]
var left_shutter := false
var right_shutter := false
var flashlight := false
var flashlight_owned := false
var tablet_owned := false
var camera_mode := false
var watch_open := false
var paused := false
var dead := false
var won := false
var started := false
var incompatible_save_detected := false
var menu_panel: Panel
var settings_panel: Panel
var story_panel: Panel
var gallery_panel: Panel
var gallery_name_label: Label
var gallery_description_label: Label
var gallery_open := false
var gallery_selected := 0
var story_speaker: Label
var story_text: Label
var story_lines: Array = []
var story_index := 0
var story_line_clock := 0.0
var story_line_duration := 3.0
var story_chapter := ""
var story_active := false
var clues := 0
var evidence_collected := false
var bathroom_body_found := false
var park_clue_collected := false
var camera_channel := 1
var tasks_done := 0
var task_total := 15
var location_objectives: Array[bool] = [false, false, false, false, false, false, false, false, false, false]
# Each investigation is a two-part physical task; progress persists between sessions.
var objective_stage: Array[int] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
# Occasional office-maintenance event: a few mess piles appear at a random point in a shift.
var cleanup_event_due := -1.0
var cleanup_event_checked := false
var cleanup_active := false
var cleanup_deadline := 0.0
var cleanup_spots: Array[bool] = [false, false, false]
var cleanup_spot_x := [88.0, 160.0, 232.0]
var cleanup_spots_total := 0
var interact_text := ""
var message := ""
var message_time := 0.0
var threat := 0.0
var last_death_index := 4
var finale_active := false
var finale_clock := 0.0
var ending_kind := ""
var newspaper_ending_active := false
var intro_active := false
var intro_phase := 0
var intro_clock := 0.0
var intro_fade := 0.0
var hopper_was_watched := false
var mascot_sprite_textures: Array = []
var mascot_side_textures: Array = []
var mascot_front_textures: Array = []
var mascot_back_textures: Array = []
var mascot_animation_textures: Array[Dictionary] = []
var mascot_walk_a_textures: Array = []
var mascot_walk_a_side_textures: Array = []
var mascot_walk_a_front_textures: Array = []
var mascot_walk_a_back_textures: Array = []
var mascot_walk_b_textures: Array = []
var mascot_walk_b_side_textures: Array = []
var mascot_walk_b_front_textures: Array = []
var mascot_walk_b_back_textures: Array = []
var player_sprite_textures: Array = []
var player_side_textures: Array = []
var player_back_textures: Array = []
var player_front_textures: Array = []
var player_animation_textures: Dictionary = {}
var player_action_override := ""
var player_action_timer := 0.0
var player_action_next := ""
var mascot_voice_players: Array[AudioStreamPlayer2D] = []
var mascot_door_players: Array[AudioStreamPlayer2D] = []
var mascot_sound_cooldowns: Array[float] = [8.0, 10.0, 12.0, 14.0, 16.0]
var human_sprite_textures: Array = []
var human_side_textures: Array = []
var human_back_textures: Array = []
var human_front_textures: Array = []
var human_animation_textures: Array[Dictionary] = []
var animation_texture_cache: Dictionary = {}
var animation_texture_cache_order: Array[String] = []
const ANIMATION_TEXTURE_CACHE_LIMIT := 192
var room_background_textures: Array = []
var release_room_layer_textures: Array[Dictionary] = []
var release_menu_background: Texture2D
var full_release_room_background_textures: Array = []
var full_release_animation_frame_counts: Dictionary = {}
var full_release_object_frame_counts: Dictionary = {}
var full_release_inventory_icon_cache: Dictionary = {}
var item_animation_textures: Dictionary = {}
var world_prop_textures: Dictionary = {}
var world_prop_action_target := ""
var world_prop_action := "idle"
var world_prop_action_timer := 0.0
var world_active_item := ""
var world_active_item_action := "use"
var world_active_item_timer := 0.0
var jumpscare_time := 0.0
var jumpscare_variant := 0.0
var enemy_room: Array[int] = [1, 2, 4, 5, 1]
var enemy_x: Array[float] = [25.0, 280.0, 145.0, 70.0, 250.0]
var enemy_y: Array[float] = [125.0, 117.0, 133.0, 121.0, 128.0]
var enemy_facing: Array[int] = [1, -1, 1, -1, 1]
var enemy_cooldown: Array[float] = [5.0, 9.0, 13.0, 17.0, 22.0]
const MASCOT_PATROL := "PATROL"
const MASCOT_INVESTIGATE := "INVESTIGATE"
const MASCOT_SEARCH := "SEARCH"
const MASCOT_CHASE := "CHASE"
const MASCOT_RETURN := "RETURN"
var enemy_state: Array[String] = ["PATROL", "PATROL", "PATROL", "PATROL", "PATROL"]
var enemy_waypoint_index: Array[int] = [0, 0, 0, 0, 0]
var enemy_next_room: Array[int] = [-1, -1, -1, -1, -1]
var enemy_goal_room: Array[int] = [-1, -1, -1, -1, -1]
var enemy_transition_timer: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var enemy_suspicion: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var enemy_last_known_room: Array[int] = [-1, -1, -1, -1, -1]
var enemy_last_known_x: Array[float] = [160.0, 160.0, 160.0, 160.0, 160.0]
var enemy_last_known_y: Array[float] = [130.0, 130.0, 130.0, 130.0, 130.0]
var enemy_lost_sight: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var enemy_search_timer: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var enemy_search_clock: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var enemy_locker_search: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var enemy_stun_timer: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var enemy_seen_this_tick: Array[bool] = [false, false, false, false, false]
var enemy_heard_this_tick: Array[bool] = [false, false, false, false, false]
var enemy_walking: Array[bool] = [false, false, false, false, false]
var player_noise_timer := 0.0
var player_noise_strength := 0.0
var hide_progress := 0.0
var in_locker := false
var inventory_open := false
var inventory_page := 0
var readable_notes: Array[Dictionary] = []
var selected_note_index := 0
var map_open := false
# A tablet destination is a navigation marker, never a teleport target.
var map_destination_room := -1
var ambience_clock := 0.0
var player_move_axis: float = 0.0
var player_depth_axis: float = 0.0
var depth_up_held := false
var depth_down_held := false
var touch_left_held := false
var touch_right_held := false
var touch_run_held := false
var player_is_running := false
var depth_facing := 0
var ambience_event_clock := 0.0
var ambience_event_room := -1
var flicker := 0.0
var font: Font
var ambience_player: AudioStreamPlayer
var sfx_player: AudioStreamPlayer
var sfx_players: Array[AudioStreamPlayer] = []
var sfx_player_cursor := 0
var music_player: AudioStreamPlayer
var audio_listener: AudioListener2D
var player_step_player: AudioStreamPlayer2D
var mascot_step_players: Array[AudioStreamPlayer2D] = []
var current_music := ""
var player_step_clock := 0.0
var body_audio_clock := 0.0
var mascot_step_clocks: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var audio_cache: Dictionary = {}
var ui: CanvasLayer
var status_label: Label
var message_label: Label
var prompt_label: Label
var touch_left: TouchScreenButton
var touch_right: TouchScreenButton
var touch_interact: TouchScreenButton
var touch_flash: TouchScreenButton
var touch_camera: TouchScreenButton
var touch_menu: TouchScreenButton
var touch_controls: Array[Button] = []
var touch_interact_button: Button

func _ready() -> void:
    scale = Vector2(2.0, 2.0)
    get_window().content_scale_size = Vector2i(W * 2, H * 2)
    get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
    get_viewport().canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
    _build_ui()
    _load_mascot_sprites()
    _load_player_sprites()
    _load_human_sprites()
    _load_room_backgrounds()
    _load_item_and_world_art()
    _setup_audio()
    randomize()
    _load_progress()
    if incompatible_save_detected:
        _say("СОХРАНЕНИЕ ИЗ БОЛЕЕ НОВОЙ ВЕРСИИ. ВЫБЕРИТЕ «НОВАЯ ИГРА», ЧТОБЫ НЕ ПОВРЕДИТЬ ЕГО.", 7.0)
    else:
        _say("СМЕНА %d. НЕ ДОВЕРЯЙТЕ ТИШИНЕ." % night, 4.0)
    set_process(true)

func _load_mascot_sprites() -> void:
    for textures in [mascot_sprite_textures, mascot_side_textures, mascot_front_textures, mascot_back_textures,
            mascot_walk_a_textures, mascot_walk_a_side_textures, mascot_walk_a_front_textures, mascot_walk_a_back_textures,
            mascot_walk_b_textures, mascot_walk_b_side_textures, mascot_walk_b_front_textures, mascot_walk_b_back_textures]:
        textures.clear()
    mascot_animation_textures.clear()
    var sprite_names := ["bublik", "miss_murr", "madam_saldo", "ping", "hopper"]
    var animation_names := ["idle", "walk", "run", "turn", "investigate", "attack", "jumpscare", "locker_search", "damaged", "death", "door_open", "door_close", "interact", "item_pickup", "hurt", "vocalize", "mechanical"]
    for sprite_name in sprite_names:
        var base_path: String = "res://art/mascot_sprites/" + str(sprite_name)
        mascot_sprite_textures.append(_load_sprite_texture(base_path))
        mascot_side_textures.append(_load_sprite_texture(base_path + "_side"))
        mascot_front_textures.append(_load_sprite_texture(base_path + "_front"))
        mascot_back_textures.append(_load_sprite_texture(base_path + "_back"))
        for pose in ["walk_a", "walk_b"]:
            var pose_path: String = base_path + "_" + str(pose)
            var base_texture = _load_sprite_texture(pose_path)
            var side_texture = _load_sprite_texture(pose_path + "_side")
            var front_texture = _load_sprite_texture(pose_path + "_front")
            var back_texture = _load_sprite_texture(pose_path + "_back")
            if pose == "walk_a":
                mascot_walk_a_textures.append(base_texture)
                mascot_walk_a_side_textures.append(side_texture)
                mascot_walk_a_front_textures.append(front_texture)
                mascot_walk_a_back_textures.append(back_texture)
            else:
                mascot_walk_b_textures.append(base_texture)
                mascot_walk_b_side_textures.append(side_texture)
                mascot_walk_b_front_textures.append(front_texture)
                mascot_walk_b_back_textures.append(back_texture)
        var action_library: Dictionary = {}
        for action_name in animation_names:
            var action_frames: Array = []
            for frame_index in range(24):
                var frame_path: String = base_path + "_" + str(action_name) + "_" + str(frame_index).pad_zeros(2)
                action_frames.append({
                    "side_path": frame_path + "_side",
                    "front_path": frame_path + "_front",
                    "back_path": frame_path + "_back"
                })
            action_library[action_name] = action_frames
        mascot_animation_textures.append(action_library)

func _load_sprite_texture(base_path: String) -> Texture2D:
    # Characters with a complete release library stay on that art generation.
    # Never fall through to an older SVG/companion sheet when one new frame is absent.
    var full_release_character := _full_release_character_name(base_path)
    if not full_release_character.is_empty():
        var full_release_texture := _load_full_release_pose_texture(base_path)
        if full_release_texture is Texture2D:
            return full_release_texture
        var safe_release_fallback := _load_full_release_frame(full_release_character, "idle", 0)
        if safe_release_fallback is Texture2D:
            return safe_release_fallback
        return null

    # Boris and Arkady keep their complete original SVG animation libraries.
    # Their companion PNGs are static/small sheets and caused a visible style switch
    # between idle poses and action frames.
    var file_name := base_path.get_file()
    var is_legacy_human := base_path.contains("/human_sprites/") and (file_name.begins_with("boris") or file_name.begins_with("arkady"))
    if not is_legacy_human:
        var release_texture := _load_release_character_texture(base_path)
        if release_texture is Texture2D:
            return release_texture

    for extension in [".svg", ".png"]:
        var texture_path: String = base_path + str(extension)
        if ResourceLoader.exists(texture_path):
            var resource = load(texture_path)
            if resource is Texture2D:
                return resource
    return null

func _uses_full_release_mascot(index: int) -> bool:
    if index < 0 or index >= MASCOT_ART_KEYS.size():
        return false
    return _full_release_frame_count(str(MASCOT_ART_KEYS[index]), "idle") > 0

func _uses_full_release_player() -> bool:
    return _full_release_frame_count("ivan", "idle") > 0

func _full_release_character_name(base_path: String) -> String:
    var file_name: String = base_path.get_file()
    if base_path.contains("/mascot_sprites/"):
        for candidate in ["madam_saldo", "miss_murr", "bublik", "ping", "hopper"]:
            if file_name.begins_with(candidate):
                return candidate
    elif base_path.contains("/player_sprites/") and file_name.begins_with("ivan"):
        return "ivan"
    return ""

func _full_release_frame_path(character_name: String, folder_name: String, frame_index: int) -> String:
    return "res://art/release_import_full/characters/%s/%s/%s_%s_%s.png" % [
        character_name, folder_name, character_name, folder_name, str(frame_index).pad_zeros(3)
    ]

func _full_release_frame_count(character_name: String, folder_name: String) -> int:
    var cache_key := character_name + "|" + folder_name
    if full_release_animation_frame_counts.has(cache_key):
        return int(full_release_animation_frame_counts[cache_key])
    var count := 0
    for frame_index in range(60):
        if ResourceLoader.exists(_full_release_frame_path(character_name, folder_name, frame_index)):
            count += 1
        else:
            break
    full_release_animation_frame_counts[cache_key] = count
    return count

func _load_full_release_frame(character_name: String, folder_name: String, frame_index: int) -> Texture2D:
    var frame_count := _full_release_frame_count(character_name, folder_name)
    if frame_count <= 0:
        return null
    var path := _full_release_frame_path(character_name, folder_name, posmod(frame_index, frame_count))
    if not ResourceLoader.exists(path):
        return null
    return load(path) as Texture2D

func _load_full_release_pose_texture(base_path: String) -> Texture2D:
    var character_name := _full_release_character_name(base_path)
    if character_name.is_empty():
        return null
    var file_name: String = base_path.get_file()
    var action_name := "idle"
    var direction := "front"
    var frame_index := 0
    if file_name.contains("_walk_a"):
        action_name = "walk"
        frame_index = 0
    elif file_name.contains("_walk_b"):
        action_name = "walk"
        frame_index = 16
    if file_name.ends_with("_side"):
        direction = "right"
    elif file_name.ends_with("_back"):
        direction = "back"
    var folder_name := action_name
    if direction == "right" and _full_release_frame_count(character_name, action_name + "_right") > 0:
        folder_name = action_name + "_right"
    elif direction == "back" and action_name in ["idle", "walk", "run"] and _full_release_frame_count(character_name, action_name + "_back") > 0:
        folder_name = action_name + "_back"
    return _load_full_release_frame(character_name, folder_name, frame_index)

func _load_full_release_animation_texture(base_path: String) -> Texture2D:
    var character_name := _full_release_character_name(base_path)
    if character_name.is_empty():
        return null
    var file_name: String = base_path.get_file()
    var action_map := {
        "locker_search": "search",
        "door_open": "door_handle",
        "door_close": "door_handle",
        "item_pickup": "pick_up",
        "use_tool": "use_item",
        "investigate": "glance",
        "mechanical": "breathing",
        "damaged": "stagger",
        "death": "collapse",
        "interact": "use_item",
        "hurt": "flinch",
        "vocalize": "talk"
    }
    var legacy_actions := [
        "locker_search", "door_open", "door_close", "item_pickup", "investigate",
        "mechanical", "use_tool", "jumpscare", "attack", "damaged", "death", "interact",
        "hurt", "vocalize", "idle", "walk", "run", "turn"
    ]
    var action_name := ""
    var direction := "front"
    var frame_index := 0
    for legacy_action in legacy_actions:
        var prefix := character_name + "_" + str(legacy_action) + "_"
        if not file_name.begins_with(prefix):
            continue
        var frame_token := file_name.substr(prefix.length())
        if frame_token.ends_with("_side"):
            direction = "right"
            frame_token = frame_token.substr(0, frame_token.length() - 5)
        elif frame_token.ends_with("_front"):
            direction = "front"
            frame_token = frame_token.substr(0, frame_token.length() - 6)
        elif frame_token.ends_with("_back"):
            direction = "back"
            frame_token = frame_token.substr(0, frame_token.length() - 5)
        if not frame_token.is_valid_int():
            return null
        frame_index = int(frame_token)
        action_name = str(action_map.get(legacy_action, legacy_action))
        break
    if action_name.is_empty():
        return null

    var folder_name := action_name
    if direction == "right" and _full_release_frame_count(character_name, action_name + "_right") > 0:
        folder_name = action_name + "_right"
    elif direction == "back" and action_name in ["idle", "walk", "run"] and _full_release_frame_count(character_name, action_name + "_back") > 0:
        folder_name = action_name + "_back"
    return _load_full_release_frame(character_name, folder_name, frame_index)

func _load_release_character_texture(base_path: String) -> Texture2D:
    var file_name: String = base_path.get_file()
    var character_name := ""
    if base_path.contains("/mascot_sprites/"):
        if file_name.begins_with("bublik"):
            character_name = "bublik"
        elif file_name.begins_with("madam_saldo"):
            character_name = "madam"
        elif file_name.begins_with("ping"):
            character_name = "ping"
        elif file_name.begins_with("hopper"):
            character_name = "hopper"
    elif base_path.contains("/human_sprites/"):
        if file_name.begins_with("boris"):
            character_name = "boris"
        elif file_name.begins_with("arkady"):
            character_name = "arkady"
    if character_name.is_empty():
        return null

    var direction := "front"
    if file_name.ends_with("_side"):
        direction = "side"
    elif file_name.ends_with("_back"):
        direction = "back"
    var action := "idle"
    var frame_index := 0
    if file_name.contains("_walk_a"):
        action = "walk"
        frame_index = 0
    elif file_name.contains("_walk_b"):
        action = "walk"
        frame_index = 3

    var release_path := "res://art/release_import/NEXORA_ASSETS/CHARACTERS/%s/%s_%s.png" % [character_name.to_upper(), character_name, direction]
    if action == "walk":
        release_path = "res://art/release_import/NEXORA_ASSETS/CHARACTERS/%s/%s_walk_%s.png" % [character_name.to_upper(), character_name, direction]
    if not ResourceLoader.exists(release_path):
        return null
    var source_texture = load(release_path)
    if not source_texture is Texture2D:
        return null
    if action != "walk":
        return source_texture

    # Release walk sheets contain six equal frames; expose two authored frames
    # through the existing walk_a / walk_b slots without changing game timing.
    var frame_count := 6
    var frame_width := int(source_texture.get_width() / frame_count)
    if frame_width <= 0 or frame_width * frame_count != source_texture.get_width():
        return null
    var atlas := AtlasTexture.new()
    atlas.atlas = source_texture
    atlas.region = Rect2(frame_index * frame_width, 0, frame_width, source_texture.get_height())
    return atlas

func _load_animation_texture(base_path: String) -> Texture2D:
    if base_path.is_empty():
        return null
    if animation_texture_cache.has(base_path):
        return animation_texture_cache[base_path] as Texture2D

    var texture: Texture2D = null
    var full_release_character := _full_release_character_name(base_path)
    if not full_release_character.is_empty():
        # Missing special-action frames reuse a pose from the SAME release library.
        # This prevents old SVG frames from flashing into a new PNG character cycle.
        texture = _load_full_release_animation_texture(base_path)
        if not texture is Texture2D:
            texture = _load_full_release_pose_texture(base_path)
        if not texture is Texture2D:
            texture = _load_full_release_frame(full_release_character, "idle", 0)
    else:
        # Boris and Arkady use their original SVG action libraries consistently.
        var legacy_frame_path: String = base_path + ".svg"
        if ResourceLoader.exists(legacy_frame_path):
            texture = load(legacy_frame_path) as Texture2D
        else:
            texture = _load_sprite_texture(base_path)

    if texture is Texture2D:
        animation_texture_cache[base_path] = texture
        animation_texture_cache_order.append(base_path)
        while animation_texture_cache_order.size() > ANIMATION_TEXTURE_CACHE_LIMIT:
            var expired_path: String = animation_texture_cache_order.pop_front()
            animation_texture_cache.erase(expired_path)
    return texture

func _load_player_sprites() -> void:
    player_sprite_textures.clear()
    player_side_textures.clear()
    player_back_textures.clear()
    player_front_textures.clear()
    for sprite_name in ["ivan_idle", "ivan_walk_a", "ivan_walk_b"]:
        var sprite_path: String = "res://art/player_sprites/" + sprite_name
        var side_path: String = "res://art/player_sprites/" + sprite_name + "_side"
        var back_path: String = "res://art/player_sprites/" + sprite_name + "_back"
        var front_path: String = "res://art/player_sprites/" + sprite_name + "_front"
        player_sprite_textures.append(_load_sprite_texture(sprite_path))
        player_side_textures.append(_load_sprite_texture(side_path))
        player_back_textures.append(_load_sprite_texture(back_path))
        player_front_textures.append(_load_sprite_texture(front_path))
    player_animation_textures = _load_character_animation_library("res://art/player_sprites/ivan")

func _load_human_sprites() -> void:
    human_sprite_textures.clear()
    human_side_textures.clear()
    human_back_textures.clear()
    human_front_textures.clear()
    human_animation_textures.clear()
    var sprite_names := ["asya_idle", "asya_walk_a", "asya_walk_b", "boris_idle", "boris_walk_a", "boris_walk_b", "unknown_employee_body", "cafe_owner_idle", "cafe_owner_walk_a", "cafe_owner_walk_b", "arkady_idle", "arkady_walk_a", "arkady_walk_b"]
    for sprite_name in sprite_names:
        var sprite_path: String = "res://art/human_sprites/" + sprite_name + ".svg"
        var side_path: String = "res://art/human_sprites/" + sprite_name + "_side.svg"
        var back_path: String = "res://art/human_sprites/" + sprite_name + "_back.svg"
        var front_path: String = "res://art/human_sprites/" + sprite_name + "_front.svg"
        human_sprite_textures.append(_load_sprite_texture(sprite_path.replace(".svg", "")))
        human_side_textures.append(_load_sprite_texture(side_path.replace(".svg", "")))
        human_back_textures.append(_load_sprite_texture(back_path.replace(".svg", "")))
        human_front_textures.append(_load_sprite_texture(front_path.replace(".svg", "")))
    human_animation_textures.append(_load_character_animation_library("res://art/human_sprites/asya"))
    human_animation_textures.append(_load_character_animation_library("res://art/human_sprites/boris"))
    human_animation_textures.append(_load_character_animation_library("res://art/human_sprites/cafe_owner"))
    human_animation_textures.append(_load_character_animation_library("res://art/human_sprites/arkady"))

func _load_character_animation_library(base_path: String) -> Dictionary:
    var library: Dictionary = {}
    var animation_names := ["idle", "walk", "run", "turn", "investigate", "attack", "jumpscare", "locker_search", "damaged", "death", "door_open", "door_close", "interact", "item_pickup", "use_tool", "hurt", "talk"]
    for animation_name in animation_names:
        var frames: Array = []
        for frame_index in range(24):
            var frame_path: String = base_path + "_" + str(animation_name) + "_" + str(frame_index).pad_zeros(2)
            frames.append({
                "side_path": frame_path + "_side",
                "front_path": frame_path + "_front",
                "back_path": frame_path + "_back"
            })
        library[animation_name] = frames
    return library

func _load_room_backgrounds() -> void:
    room_background_textures.clear()
    release_room_layer_textures.clear()
    full_release_room_background_textures.clear()
    var names := ["office", "corridor", "workshop", "restroom", "public_park", "generator_shed", "reception", "archive", "security_room", "cafeteria", "locker_room", "infirmary", "loading_bay", "storage", "service_tunnel", "roof"]
    names.append_array(["city_street", "ivan_home", "mayak_cafe", "parts_storage", "springlock_room", "old_hopper_store"])
    # Only rooms with an exact or defensible semantic match are replaced.
    # The other original location plates remain untouched.
    var release_room_names := {
        0: "LOCATION_01_OFFICE",
        1: "LOCATION_03_MAIN_CORRIDOR",
        2: "LOCATION_09_WORKSHOP",
        3: "LOCATION_15_RESTROOMS",
        4: "LOCATION_16_PARK",
        6: "LOCATION_02_RECEPTION",
        7: "LOCATION_14_ARCHIVE",
        8: "LOCATION_13_SECURITY",
        9: "LOCATION_06_CAFETERIA",
        10: "LOCATION_05_STAFF_ROOM",
        13: "LOCATION_08_STORAGE"
    }
    for room_index in range(names.size()):
        var room_name: String = names[room_index]
        var texture_path: String = "res://art/room_backgrounds/" + room_name + ".svg"
        room_background_textures.append(load(texture_path) if ResourceLoader.exists(texture_path) else null)
        var full_background_path := "res://art/release_import_full/backgrounds/logic_320x180/" + room_name + ".png"
        full_release_room_background_textures.append(load(full_background_path) if ResourceLoader.exists(full_background_path) else null)
        var room_layers: Dictionary = {}
        if release_room_names.has(room_index):
            var release_room_path := "res://art/release_import/NEXORA_ASSETS/LOCATIONS/" + str(release_room_names[room_index])
            for layer_name in ["layer_0_background", "layer_1_wall", "layer_1b_shadows", "layer_2_mid", "layer_4_front"]:
                var layer_path: String = release_room_path + "/" + str(layer_name) + ".png"
                if ResourceLoader.exists(layer_path):
                    var layer_texture = load(layer_path)
                    if layer_texture is Texture2D:
                        room_layers[layer_name] = layer_texture
        release_room_layer_textures.append(room_layers)
    var menu_path := "res://art/release_import/NEXORA_ASSETS/UI/MENU/menu_background.png"
    if ResourceLoader.exists(menu_path):
        release_menu_background = load(menu_path) as Texture2D

func _draw_room_plate(room_id: int) -> void:
    if room_id >= 0 and room_id < full_release_room_background_textures.size():
        var full_release_plate = full_release_room_background_textures[room_id]
        if full_release_plate is Texture2D:
            draw_texture_rect(full_release_plate, Rect2(0, 0, W, H), false)
            return
    if room_id >= 0 and room_id < release_room_layer_textures.size():
        var release_layers: Dictionary = release_room_layer_textures[room_id]
        for layer_name in ["layer_0_background", "layer_1_wall", "layer_1b_shadows", "layer_2_mid"]:
            var layer_texture = release_layers.get(layer_name)
            if layer_texture is Texture2D:
                draw_texture_rect(layer_texture, Rect2(0, 0, W, H), false)
        if release_layers.get("layer_0_background") is Texture2D:
            return
    if room_id >= 0 and room_id < room_background_textures.size():
        var plate = room_background_textures[room_id]
        if plate is Texture2D:
            draw_texture_rect(plate, Rect2(0, 0, W, H), false)
            return
    draw_rect(Rect2(0, 0, W, H), Color("#252b2c"))

func _draw_release_room_front() -> void:
    # Full 320x180 release plates are complete backgrounds; do not paint legacy
    # procedural walls/floors over them.
    if room >= 0 and room < full_release_room_background_textures.size() and full_release_room_background_textures[room] is Texture2D:
        return
    if room < 0 or room >= release_room_layer_textures.size():
        return
    var release_layers: Dictionary = release_room_layer_textures[room]
    var front_texture = release_layers.get("layer_4_front")
    if front_texture is Texture2D:
        draw_texture_rect(front_texture, Rect2(0, 0, W, H), false)


func _load_item_and_world_art() -> void:
    item_animation_textures.clear()
    var item_names := ["flashlight", "tablet", "keyring", "notebook", "canister", "medicine", "drink", "toolbox", "cassette", "badge", "fuse", "springlock_tool"]
    var item_actions := ["idle", "pickup", "use", "inspect", "drop", "damaged", "open", "close"]
    for item_name in item_names:
        var actions: Dictionary = {}
        for action_name in item_actions:
            var frames: Array = []
            for frame_index in range(8):
                var path: String = "res://art/item_sprites/" + str(item_name) + "/" + str(action_name) + "_" + str(frame_index).pad_zeros(2) + ".svg"
                frames.append(load(path) if ResourceLoader.exists(path) else null)
            actions[action_name] = frames
        item_animation_textures[item_name] = actions
    # Keep legacy static props as a fallback; the expanded library is loaded lazily per visible frame.
    world_prop_textures.clear()
    for prop_name in ["bench", "street_car", "park_lamp", "trash_bin", "vending_machine", "wall_clock", "vent_fan", "pipe_bundle", "plant_pot", "wet_floor_sign", "poster_frame", "road_barrier"]:
        var prop_path: String = "res://art/world_props/" + str(prop_name) + ".svg"
        world_prop_textures[prop_name] = load(prop_path) if ResourceLoader.exists(prop_path) else null

func _world_prop_texture(prop_name: String, action_name: String, frame_index: int) -> Texture2D:
    var cache_key := prop_name + "|" + action_name + "|" + str(frame_index)
    if world_prop_textures.has(cache_key):
        return world_prop_textures[cache_key] as Texture2D
    var release_texture := _load_full_release_object_texture(prop_name, action_name, frame_index)
    if release_texture is Texture2D:
        world_prop_textures[cache_key] = release_texture
        return release_texture
    var frame_path: String = "res://art/world_props/" + prop_name + "/" + action_name + "_" + str(frame_index).pad_zeros(2) + ".svg"
    if not ResourceLoader.exists(frame_path) and action_name != "idle":
        frame_path = "res://art/world_props/" + prop_name + "/idle_00.svg"
    if not ResourceLoader.exists(frame_path):
        frame_path = "res://art/world_props/" + prop_name + ".svg"
    var texture: Texture2D = load(frame_path) if ResourceLoader.exists(frame_path) else null
    world_prop_textures[cache_key] = texture
    return texture

func _full_release_object_frame_path(object_name: String, action_name: String, frame_index: int) -> String:
    return "res://art/release_import_full/objects/%s/%s/%s_%s_%s.png" % [
        object_name, action_name, object_name, action_name, str(frame_index).pad_zeros(3)
    ]

func _full_release_object_frame_count(object_name: String, action_name: String) -> int:
    var cache_key := object_name + "|" + action_name
    if full_release_object_frame_counts.has(cache_key):
        return int(full_release_object_frame_counts[cache_key])
    var count := 0
    for index in range(60):
        if ResourceLoader.exists(_full_release_object_frame_path(object_name, action_name, index)):
            count += 1
        else:
            break
    full_release_object_frame_counts[cache_key] = count
    return count

func _load_full_release_object_texture(prop_name: String, action_name: String, frame_index: int) -> Texture2D:
    var object_map := {
        "monitor": "monitor", "office_chair": "chair", "desk_lamp": "lamp",
        "filing_cabinet": "archive_cab", "locker": "locker", "door": "door",
        "cctv_camera": "camera", "ceiling_light": "lamp", "street_bin": "trash",
        "toolbox": "toolcab", "vent_fan": "fan", "sink": "sink", "toilet": "stall",
        "mirror": "mirror", "tree": "tree", "bench": "bench", "street_lamp": "streetlamp",
        "bush": "plant", "generator": "generator", "desk": "desk", "shelf": "shelf",
        "table": "table", "stool": "stool", "vending_machine": "vending", "bed": "cot",
        "delivery_truck": "car", "pallet": "pallet", "crate": "crate",
        "endoskeleton": "spring_rack", "shutter": "shutter", "antenna": "antenna",
        "radio": "radio", "car_sedan": "car", "car_van": "car", "city_bus": "car",
        "couch": "sofa", "fridge": "fridge", "springlock_suit": "spring_rack",
        "traffic_light": "neon", "coffee_machine": "vending", "rolling_cart": "pallet",
        "bus_stop": "bench", "park_sign": "neon", "cable_spool": "pipe",
        "mechanical_arm": "conveyor", "forklift": "conveyor", "street_car": "car",
        "park_lamp": "streetlamp", "trash_bin": "trash", "wall_clock": "clock",
        "pipe_bundle": "pipe", "plant_pot": "plant", "wet_floor_sign": "puddle",
        "poster_frame": "neon"
    }
    var object_name := str(object_map.get(prop_name, ""))
    if object_name.is_empty():
        return null
    var loop_actions := {
        "monitor": "flicker", "camera": "pan", "fan": "spin", "generator": "run",
        "vending": "flicker", "streetlamp": "flicker", "lamp": "flicker",
        "door": "open", "fridge": "open", "locker": "open", "shutter": "raise",
        "radio": "play", "antenna": "blink", "sink": "drip", "clock": "tick",
        "conveyor": "run", "archive_cab": "drawer", "neon": "flicker"
    }
    var release_action := ""
    if action_name == "loop":
        release_action = str(loop_actions.get(object_name, ""))
    elif action_name in ["open", "close", "raise", "run", "play", "flicker", "pan", "spin", "drip", "rattle", "blink", "sparks", "drawer", "turn"]:
        release_action = action_name
        if object_name == "shutter" and action_name == "open":
            release_action = "raise"
    if not release_action.is_empty() and _full_release_object_frame_count(object_name, release_action) > 0:
        var animation_path := _full_release_object_frame_path(object_name, release_action, frame_index % _full_release_object_frame_count(object_name, release_action))
        if ResourceLoader.exists(animation_path):
            return load(animation_path) as Texture2D

    var static_names := {
        "monitor": "monitor_on", "chair": "chair_upright", "lamp": "lamp_on",
        "archive_cab": "archive_cab_closed", "locker": "locker_closed",
        "door": "door_closed", "camera": "camera_static", "trash": "trash_normal",
        "toolcab": "toolcab_normal", "fan": "fan_stopped", "sink": "sink_normal",
        "stall": "stall_closed", "mirror": "mirror_intact", "tree": "tree_normal",
        "bench": "bench_normal", "streetlamp": "streetlamp_on", "plant": "plant_normal",
        "generator": "generator_running", "desk": "desk_normal", "shelf": "shelf_full",
        "table": "table_normal", "stool": "stool_normal", "vending": "vending_on",
        "cot": "cot_normal", "car": "car_normal", "pallet": "pallet_normal",
        "crate": "crate_normal", "spring_rack": "spring_rack_occupied",
        "shutter": "shutter_closed", "antenna": "antenna_normal", "radio": "radio_off",
        "sofa": "sofa_normal", "fridge": "fridge_closed", "neon": "neon_on",
        "pipe": "pipe_normal", "clock": "clock_normal", "conveyor": "conveyor_stopped",
        "puddle": "puddle_still"
    }
    var static_name := str(static_names.get(object_name, ""))
    if static_name.is_empty():
        return null
    var static_path := "res://art/release_import_full/objects/%s/%s.png" % [object_name, static_name]
    if ResourceLoader.exists(static_path):
        return load(static_path) as Texture2D
    return null

func _draw_world_props() -> void:
    # Each location gets its own dressing. Looping frames animate machinery, foliage, lights and traffic.
    var placements: Array[Dictionary] = []
    match room:
        0:
            placements = [{"name":"monitor","x":116,"y":91,"w":30,"h":24},{"name":"keyboard","x":122,"y":119,"w":28,"h":9},{"name":"office_chair","x":157,"y":112,"w":27,"h":35},{"name":"desk_lamp","x":222,"y":76,"w":19,"h":29},{"name":"coffee_cup","x":191,"y":113,"w":10,"h":13},{"name":"filing_cabinet","x":12,"y":101,"w":29,"h":41},{"name":"locker","x":258,"y":86,"w":30,"h":52}]
        1:
            placements = [{"name":"door","x":143,"y":75,"w":38,"h":70},{"name":"exit_sign","x":143,"y":39,"w":31,"h":15},{"name":"cctv_camera","x":270,"y":47,"w":23,"h":18},{"name":"ceiling_light","x":62,"y":32,"w":44,"h":13},{"name":"street_bin","x":24,"y":121,"w":18,"h":27}]
        2:
            placements = [{"name":"toolbox","x":28,"y":117,"w":31,"h":27},{"name":"cable_spool","x":266,"y":103,"w":32,"h":37},{"name":"vent_fan","x":239,"y":43,"w":28,"h":28,"loop":true},{"name":"wrench","x":82,"y":124,"w":14,"h":17},{"name":"canister","x":82,"y":114,"w":17,"h":27},{"name":"mechanical_arm","x":118,"y":96,"w":24,"h":31}]
        3:
            placements = [{"name":"sink","x":20,"y":104,"w":37,"h":34},{"name":"toilet","x":258,"y":106,"w":32,"h":37},{"name":"mirror","x":47,"y":45,"w":32,"h":35},{"name":"road_cone","x":226,"y":124,"w":15,"h":20},{"name":"street_bin","x":90,"y":125,"w":17,"h":22}]
        4:
            placements = [{"name":"tree","x":10,"y":73,"w":40,"h":63,"loop":true},{"name":"bench","x":177,"y":115,"w":54,"h":34},{"name":"street_lamp","x":270,"y":49,"w":20,"h":83,"loop":true},{"name":"bush","x":76,"y":118,"w":29,"h":24,"loop":true},{"name":"fountain","x":115,"y":108,"w":42,"h":38,"loop":true},{"name":"park_sign","x":245,"y":91,"w":20,"h":31}]
        5:
            placements = [{"name":"generator","x":112,"y":84,"w":72,"h":58,"loop":true},{"name":"vent_fan","x":242,"y":42,"w":28,"h":28,"loop":true},{"name":"battery","x":34,"y":121,"w":18,"h":25},{"name":"cable_spool","x":265,"y":111,"w":29,"h":31},{"name":"toolbox","x":55,"y":124,"w":29,"h":23}]
        6:
            placements = [{"name":"desk","x":88,"y":105,"w":70,"h":35},{"name":"office_chair","x":154,"y":113,"w":25,"h":33},{"name":"monitor","x":106,"y":82,"w":26,"h":21},{"name":"desk_lamp","x":232,"y":79,"w":18,"h":28},{"name":"bush","x":275,"y":120,"w":24,"h":24,"loop":true},{"name":"filing_cabinet","x":16,"y":102,"w":28,"h":40}]
        7:
            placements = [{"name":"shelf","x":18,"y":80,"w":39,"h":63},{"name":"filing_cabinet","x":266,"y":99,"w":33,"h":42},{"name":"printer","x":114,"y":103,"w":29,"h":28,"loop":true},{"name":"paper_note","x":165,"y":122,"w":12,"h":13},{"name":"rolling_cart","x":211,"y":111,"w":31,"h":33}]
        8:
            placements = [{"name":"desk","x":78,"y":109,"w":72,"h":32},{"name":"monitor","x":93,"y":83,"w":28,"h":22,"loop":true},{"name":"monitor","x":126,"y":83,"w":28,"h":22,"loop":true},{"name":"keyboard","x":100,"y":119,"w":27,"h":8},{"name":"cctv_camera","x":269,"y":49,"w":23,"h":18},{"name":"office_chair","x":163,"y":112,"w":26,"h":35}]
        9:
            placements = [{"name":"table","x":27,"y":115,"w":53,"h":32},{"name":"table","x":222,"y":114,"w":56,"h":33},{"name":"stool","x":90,"y":123,"w":19,"h":23},{"name":"vending_machine","x":267,"y":66,"w":35,"h":68,"loop":true},{"name":"lunch_tray","x":51,"y":113,"w":18,"h":12},{"name":"coffee_cup","x":235,"y":104,"w":8,"h":11},{"name":"paper_note","x":137,"y":112,"w":13,"h":14}]
        10:
            placements = [{"name":"locker","x":16,"y":72,"w":34,"h":69},{"name":"locker","x":258,"y":72,"w":34,"h":69},{"name":"bench","x":119,"y":118,"w":58,"h":30},{"name":"crate","x":208,"y":120,"w":22,"h":25},{"name":"mirror","x":143,"y":47,"w":28,"h":34}]
        11:
            placements = [{"name":"bed","x":25,"y":106,"w":61,"h":37},{"name":"medical_cart","x":235,"y":104,"w":34,"h":38},{"name":"monitor","x":240,"y":79,"w":26,"h":20,"loop":true},{"name":"first_aid_kit","x":125,"y":115,"w":22,"h":20},{"name":"medicine_bottle","x":158,"y":122,"w":10,"h":16},{"name":"stool","x":91,"y":123,"w":18,"h":22}]
        12:
            placements = [{"name":"delivery_truck","x":14,"y":91,"w":88,"h":51,"loop":true},{"name":"forklift","x":216,"y":99,"w":51,"h":43,"loop":true},{"name":"pallet","x":114,"y":126,"w":39,"h":19},{"name":"crate","x":154,"y":112,"w":28,"h":30},{"name":"road_cone","x":275,"y":126,"w":13,"h":17}]
        13:
            placements = [{"name":"shelf","x":13,"y":79,"w":40,"h":64},{"name":"crate","x":74,"y":117,"w":28,"h":28},{"name":"endoskeleton","x":126,"y":78,"w":35,"h":66,"loop":true},{"name":"mask","x":180,"y":118,"w":21,"h":24},{"name":"mechanical_arm","x":240,"y":98,"w":34,"h":43,"loop":true},{"name":"toolbox","x":282,"y":119,"w":25,"h":25}]
        14:
            placements = [{"name":"cable_spool","x":20,"y":109,"w":29,"h":33},{"name":"vent_fan","x":264,"y":45,"w":28,"h":28,"loop":true},{"name":"cctv_camera","x":270,"y":91,"w":22,"h":18},{"name":"battery","x":72,"y":123,"w":16,"h":22},{"name":"shutter","x":125,"y":83,"w":57,"h":59}]
        15:
            placements = [{"name":"antenna","x":255,"y":31,"w":31,"h":99,"loop":true},{"name":"vent_fan","x":25,"y":47,"w":28,"h":28,"loop":true},{"name":"radio","x":160,"y":105,"w":25,"h":24,"loop":true},{"name":"road_cone","x":78,"y":126,"w":13,"h":17}]
        16:
            placements = [{"name":"car_sedan","x":-65,"y":98,"w":70,"h":45,"loop":true,"moving":true,"offset":0},{"name":"car_van","x":-170,"y":120,"w":78,"h":45,"loop":true,"moving":true,"offset":185},{"name":"city_bus","x":240,"y":95,"w":80,"h":48,"loop":true},{"name":"bus_stop","x":243,"y":113,"w":54,"h":35},{"name":"street_lamp","x":20,"y":51,"w":17,"h":80,"loop":true},{"name":"traffic_light","x":290,"y":45,"w":18,"h":75,"loop":true},{"name":"street_bin","x":174,"y":123,"w":17,"h":23}]
        17:
            placements = [{"name":"couch","x":19,"y":106,"w":69,"h":39},{"name":"table","x":129,"y":119,"w":45,"h":27},{"name":"desk_lamp","x":141,"y":86,"w":16,"h":25,"loop":true},{"name":"shelf","x":250,"y":75,"w":46,"h":68},{"name":"photograph","x":94,"y":107,"w":12,"h":15},{"name":"coffee_cup","x":151,"y":112,"w":8,"h":10}]
        18:
            placements = [{"name":"table","x":17,"y":118,"w":48,"h":28},{"name":"office_chair","x":68,"y":116,"w":23,"h":31},{"name":"coffee_machine","x":233,"y":89,"w":45,"h":51,"loop":true},{"name":"coffee_cup","x":246,"y":117,"w":10,"h":13},{"name":"awning","x":17,"y":48,"w":76,"h":43,"loop":true},{"name":"fridge","x":281,"y":95,"w":27,"h":47}]
        19:
            placements = [{"name":"shelf","x":14,"y":80,"w":39,"h":63},{"name":"rolling_cart","x":72,"y":110,"w":32,"h":34},{"name":"endoskeleton","x":127,"y":80,"w":34,"h":64,"loop":true},{"name":"mechanical_arm","x":181,"y":99,"w":32,"h":42,"loop":true},{"name":"toolbox","x":254,"y":117,"w":32,"h":27},{"name":"gear","x":215,"y":120,"w":17,"h":18,"loop":true}]
        20:
            placements = [{"name":"springlock_suit","x":117,"y":75,"w":59,"h":69,"loop":true},{"name":"mechanical_arm","x":226,"y":99,"w":31,"h":42,"loop":true},{"name":"gear","x":56,"y":118,"w":20,"h":20,"loop":true},{"name":"wrench","x":194,"y":122,"w":14,"h":17},{"name":"first_aid_kit","x":269,"y":119,"w":22,"h":21}]
        21:
            placements = [{"name":"toy_bear","x":38,"y":105,"w":28,"h":38},{"name":"doll","x":85,"y":111,"w":22,"h":33},{"name":"wooden_blocks","x":120,"y":124,"w":24,"h":19},{"name":"shelf","x":251,"y":78,"w":43,"h":65},{"name":"crate","x":189,"y":119,"w":29,"h":26},{"name":"photograph","x":159,"y":113,"w":11,"h":14}]
        _:
            placements = [{"name":"cable_spool","x":278,"y":90,"w":25,"h":38},{"name":"vent_fan","x":18,"y":42,"w":27,"h":28,"loop":true}]
    for placement in placements:
        var prop_name := str(placement.name)
        var action_name := "loop" if bool(placement.get("loop", false)) else "idle"
        var frame_count := 8 if action_name == "loop" else 4
        if world_prop_action_timer > 0.0 and world_prop_action_target == prop_name:
            action_name = world_prop_action
            frame_count = 6 if action_name == "pickup" else 8
        var frame_index := int(floor(ambience_clock * (8.0 if action_name == "loop" else 2.0))) % frame_count
        if action_name == world_prop_action and world_prop_action_timer > 0.0:
            frame_index = int((0.9 - world_prop_action_timer) * 9.0) % frame_count
        var texture := _world_prop_texture(prop_name, action_name, frame_index)
        if texture == null and world_prop_textures.get(prop_name) is Texture2D:
            texture = world_prop_textures[prop_name]
        if texture is Texture2D:
            var size := Vector2(float(placement.w), float(placement.h))
            var origin := Vector2(float(placement.x), float(placement.y))
            if bool(placement.get("moving", false)):
                origin.x = fposmod(ambience_clock * 19.0 + float(placement.get("offset", 0.0)), 430.0) - 90.0
            draw_texture_rect(texture, Rect2(origin, size), false)
            if prop_name == "street_lamp" or prop_name == "desk_lamp":
                var lamp_flicker := 0.70 + 0.25 * absf(sin(ambience_clock * 3.2))
                draw_circle(origin + Vector2(size.x * 0.5, size.y * 0.35), 8.0, Color("#e5c98d", 0.035 * lamp_flicker))

func _draw_held_item() -> void:
    if in_locker or camera_mode or springlock_inside:
        return
    var item_name := ""
    var action_name := "idle"
    if world_active_item_timer > 0.0 and not world_active_item.is_empty():
        item_name = world_active_item
        action_name = world_active_item_action
    elif flashlight_owned and flashlight:
        item_name = "flashlight"
    elif tablet_owned and map_open:
        item_name = "tablet"
    if item_name.is_empty():
        return
    var item_actions: Dictionary = item_animation_textures.get(item_name, {})
    var frames: Array = item_actions.get(action_name, item_actions.get("idle", []))
    if frames.is_empty():
        return
    var frame_rate := 9.0 if action_name != "idle" else 2.0
    var frame_index := int(floor(ambience_clock * frame_rate)) % frames.size()
    if world_active_item_timer > 0.0:
        frame_index = int((0.9 - world_active_item_timer) * frame_rate) % frames.size()
    var texture = frames[frame_index]
    if texture is Texture2D:
        draw_texture_rect(texture, Rect2(player_x + float(facing) * 8.0 - 4.0, player_y - 27.0, 9.0, 13.0), false)

func _trigger_room_prop_action() -> void:
    var target := ""
    var action_name := "use"
    var held_item := ""
    var held_action := "use"
    match room:
        0:
            if player_x >= 205.0:
                target = "locker"
                action_name = "open"
                held_item = "keyring"
            else:
                target = "monitor"
                held_item = "tablet"
        1:
            target = "door"
            action_name = "open"
            held_item = "keyring"
        2:
            if player_x < 150.0:
                target = "canister"
                action_name = "pickup"
                held_item = "canister"
                held_action = "pickup"
            else:
                target = "toolbox"
                action_name = "open"
                held_item = "springlock_tool"
        3:
            if player_x >= 220.0:
                target = "toilet"
                action_name = "use"
            elif player_x < 75.0:
                target = "sink"
                action_name = "use"
            else:
                target = "mirror"
                held_item = "notebook"
                held_action = "inspect"
        4:
            target = "park_sign"
            action_name = "loop"
            held_item = "notebook"
            held_action = "inspect"
        5:
            target = "generator"
            held_item = "canister"
        6:
            if player_x < 72.0:
                target = "filing_cabinet"
                action_name = "open"
                held_item = "keyring"
            elif player_x > 200.0:
                target = "desk_lamp"
                held_item = "badge"
            else:
                target = "desk"
                held_item = "badge"
        7:
            if player_x > 250.0:
                target = "filing_cabinet"
                action_name = "open"
                held_item = "keyring"
            elif player_x > 195.0:
                target = "rolling_cart"
                held_item = "notebook"
                held_action = "inspect"
            elif player_x < 75.0:
                target = "shelf"
                held_item = "notebook"
                held_action = "inspect"
            else:
                target = "printer"
                held_item = "badge"
        8:
            if player_x > 220.0:
                target = "cctv_camera"
                held_item = "tablet"
            else:
                target = "monitor"
                held_item = "tablet"
        9:
            if player_x > 205.0:
                target = "table"
                held_item = "notebook"
                held_action = "inspect"
            else:
                target = "paper_note"
                held_item = "notebook"
                held_action = "inspect"
        10:
            if player_x > 235.0 or player_x < 65.0:
                target = "locker"
                action_name = "open"
                held_item = "keyring"
            elif player_x >= 195.0:
                target = "crate"
                action_name = "open"
                held_item = "keyring"
            else:
                target = "bench"
                held_item = "keyring"
        11:
            if player_x > 215.0:
                target = "medical_cart"
                held_item = "medicine"
            elif player_x > 145.0:
                target = "medicine_bottle"
                action_name = "pickup"
                held_item = "medicine"
                held_action = "pickup"
            else:
                target = "first_aid_kit"
                action_name = "open"
                held_item = "medicine"
        12:
            if player_x > 185.0:
                target = "forklift"
                action_name = "loop"
                held_item = "toolbox"
            elif player_x > 110.0:
                target = "crate"
                action_name = "open"
                held_item = "keyring"
            else:
                target = "delivery_truck"
                action_name = "open"
                held_item = "keyring"
        13:
            if player_x > 225.0:
                target = "mechanical_arm"
                held_item = "springlock_tool"
            elif player_x < 110.0:
                target = "crate"
                action_name = "open"
                held_item = "toolbox"
            else:
                target = "endoskeleton"
                held_item = "springlock_tool"
        14:
            if player_x > 215.0:
                target = "vent_fan"
                held_item = "springlock_tool"
            elif player_x > 110.0:
                target = "shutter"
                held_item = "springlock_tool"
            else:
                target = "battery"
                action_name = "pickup"
                held_item = "fuse"
                held_action = "pickup"
        15:
            if player_x > 220.0:
                target = "antenna"
                held_item = "fuse"
            elif player_x > 100.0:
                target = "radio"
                held_item = "cassette"
                held_action = "inspect"
            else:
                target = "vent_fan"
                held_item = "springlock_tool"
        16:
            target = "car_sedan"
            action_name = "open"
            held_item = "keyring"
        17:
            if player_x > 220.0:
                target = "shelf"
                held_item = "notebook"
                held_action = "inspect"
            else:
                target = "photograph"
                action_name = "pickup"
                held_item = "notebook"
                held_action = "pickup"
        18:
            if player_x > 205.0:
                target = "coffee_machine"
                held_item = "keyring"
            else:
                target = "coffee_cup"
                action_name = "pickup"
                held_item = "drink"
                held_action = "pickup"
        19:
            if player_x > 225.0:
                target = "toolbox"
                action_name = "open"
                held_item = "toolbox"
            elif player_x > 160.0:
                target = "mechanical_arm"
                held_item = "springlock_tool"
            else:
                target = "endoskeleton"
                held_item = "springlock_tool"
        20:
            if player_x > 205.0:
                target = "mechanical_arm"
                held_item = "springlock_tool"
            else:
                target = "springlock_suit"
                held_item = "springlock_tool"
        21:
            if player_x > 220.0:
                target = "shelf"
                held_item = "cassette"
                held_action = "inspect"
            elif player_x > 100.0:
                target = "wooden_blocks"
                action_name = "pickup"
                held_item = "cassette"
                held_action = "pickup"
            else:
                target = "toy_bear"
                held_item = "cassette"
    world_prop_action_target = target
    world_prop_action = action_name
    world_prop_action_timer = 0.9
    world_active_item = held_item
    world_active_item_action = held_action
    world_active_item_timer = 0.9
    if action_name == "open" or action_name == "close":
        if target == "locker" or target == "filing_cabinet" or target == "crate" or target == "toolbox":
            _play_sound("key_jingle.wav")
            _play_sound("drawer_open.wav" if action_name == "open" else "drawer_close.wav")
        else:
            _play_sound("door_handle_turn.wav")
            _play_sound("door_hinge_creak.wav")
    elif action_name == "pickup":
        _play_sound("pickup.wav")
        if target == "photograph" or target == "notebook" or target == "cassette":
            _play_sound("paper_rustle.wav")
        elif target == "coffee_cup" or target == "lunch_tray":
            _play_sound("glass_clink.wav")
        elif held_item == "keyring":
            _play_sound("key_jingle.wav")
        else:
            _play_sound("object_drop.wav")
    elif target == "bench":
        _play_sound("bench_creak.wav")
    elif target == "office_chair" or target == "stool":
        _play_sound("chair_creak.wav")
    elif target == "crate" or target == "cardboard_box":
        _play_sound("crate_drag.wav")
    elif target == "endoskeleton" or target == "mechanical_arm" or target == "gear":
        _play_sound("tool_clank.wav")
    elif room == 20:
        _play_sound("springlock_double_click.wav")
        _play_sound("mechanical_whirr.wav")
    elif room == 5:
        _play_sound("generator_switch.wav")
        _play_sound("mechanical_whirr.wav")
    elif target == "vending_machine":
        _play_sound("vending_dispense.wav")
    elif room == 17:
        _play_sound("paper_rustle.wav")
    elif room == 18:
        _play_sound("glass_clink.wav")
    elif room == 2 or room == 13 or room == 19:
        _play_sound("tool_clank.wav")
    else:
        _play_sound("character_cloth_rustle.wav")

func _setup_audio() -> void:
    ambience_player = AudioStreamPlayer.new()
    ambience_player.name = "RoomAmbience"
    ambience_player.volume_db = -17.0
    add_child(ambience_player)

    music_player = AudioStreamPlayer.new()
    music_player.name = "OriginalSoundtrack"
    music_player.volume_db = -10.0
    music_player.process_mode = Node.PROCESS_MODE_ALWAYS
    add_child(music_player)

    sfx_players.clear()
    for channel in range(7):
        var channel_player := AudioStreamPlayer.new()
        channel_player.name = "SFX_%02d" % channel
        channel_player.volume_db = -7.0 if channel == 0 else -9.0
        add_child(channel_player)
        sfx_players.append(channel_player)
    sfx_player = sfx_players[0]

    audio_listener = AudioListener2D.new()
    audio_listener.name = "PlayerAudioListener"
    audio_listener.position = Vector2(player_x, player_y)
    add_child(audio_listener)
    audio_listener.make_current()

    player_step_player = AudioStreamPlayer2D.new()
    player_step_player.name = "PlayerFootsteps"
    player_step_player.volume_db = -6.0
    player_step_player.max_distance = 230.0
    player_step_player.attenuation = 1.15
    add_child(player_step_player)

    mascot_step_players.clear()
    for mascot_index in range(5):
        var step_player := AudioStreamPlayer2D.new()
        step_player.name = "MascotFootsteps_%d" % mascot_index
        step_player.volume_db = -5.0
        step_player.max_distance = 250.0
        step_player.attenuation = 1.25
        add_child(step_player)
        mascot_step_players.append(step_player)

    mascot_voice_players.clear()
    for mascot_index in range(5):
        var voice_player := AudioStreamPlayer2D.new()
        voice_player.name = "MascotVoice_%d" % mascot_index
        voice_player.volume_db = -8.0
        voice_player.max_distance = 235.0
        voice_player.attenuation = 1.35
        add_child(voice_player)
        mascot_voice_players.append(voice_player)

    mascot_door_players.clear()
    for mascot_index in range(5):
        var door_player := AudioStreamPlayer2D.new()
        door_player.name = "MascotDoorFoley_%d" % mascot_index
        door_player.volume_db = -9.0
        door_player.max_distance = 230.0
        door_player.attenuation = 1.3
        add_child(door_player)
        mascot_door_players.append(door_player)

    _set_room_ambience()
    _set_music("menu_theme")

func _set_music(track_name: String) -> void:
    if music_player == null:
        return
    if track_name == "silence":
        music_player.stop()
        current_music = "silence"
        return
    if current_music == track_name and music_player.playing:
        return
    var path := "res://audio/" + track_name + ".wav"
    if not audio_cache.has(path):
        var stream = load(path) if ResourceLoader.exists(path) else null
        if stream is AudioStreamWAV:
            stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
        audio_cache[path] = stream
    var next_stream = audio_cache[path]
    if next_stream == null:
        push_warning("Missing soundtrack: " + path)
        return
    music_player.stop()
    music_player.stream = next_stream
    current_music = track_name
    music_player.play()

func _set_room_ambience() -> void:
    if ambience_player == null:
        return
    var room_tracks := [
        "office_hum", "corridor_hum", "workshop_ambience", "restroom_ambience",
        "park_ambience", "generator_ambience", "reception_ambience", "archive_ambience",
        "security_ambience", "cafeteria_ambience", "locker_ambience", "infirmary_ambience",
        "loading_bay_ambience", "storage_ambience", "tunnel_ambience", "roof_wind",
        "city_morning", "home_morning", "cafe_morning", "parts_storage_hum", "springlock_room_hum",
        "old_store_ambience"
    ]
    var track_name: String = "locker_inside" if in_locker else room_tracks[clampi(room, 0, room_tracks.size() - 1)]
    _set_ambient_track(track_name)
    ambience_event_clock = 0.0
    ambience_event_room = room

func _set_ambient_track(track_name: String) -> void:
    if ambience_player == null:
        return
    var path := "res://audio/" + track_name + ".wav"
    if not ResourceLoader.exists(path):
        path = "res://audio/hum.wav"
    if not audio_cache.has(path):
        var stream = load(path)
        if stream is AudioStreamWAV:
            stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
        audio_cache[path] = stream
    ambience_player.stream = audio_cache[path]
    if ambience_player.stream != null:
        ambience_player.play()

func _play_sound(file_name: String) -> void:
    if sfx_players.is_empty():
        return
    var path := "res://audio/" + file_name
    if not audio_cache.has(path):
        audio_cache[path] = load(path) if ResourceLoader.exists(path) else null
    var stream = audio_cache[path]
    if stream == null:
        return
    var channel := sfx_players[sfx_player_cursor]
    sfx_player_cursor = (sfx_player_cursor + 1) % sfx_players.size()
    channel.stream = stream
    channel.play()

func _play_positioned_sound(file_name: String, at_position: Vector2, channel: AudioStreamPlayer2D) -> void:
    if channel == null:
        return
    var path := "res://audio/" + file_name
    if not audio_cache.has(path):
        audio_cache[path] = load(path) if ResourceLoader.exists(path) else null
    var stream = audio_cache[path]
    if stream == null:
        return
    channel.position = at_position
    channel.stream = stream
    channel.play()

func _player_footstep_file() -> String:
    if player_is_running:
        return "player_step_run.wav"
    if room in [4, 21]:
        return "player_step_gravel.wav"
    if room in [3, 6, 9, 10, 11]:
        return "player_step_tile.wav"
    if room in [2, 5, 8, 12, 13, 14, 15]:
        return "player_step_metal.wav"
    return "player_step.wav"

func _build_ui() -> void:
    ui = CanvasLayer.new()
    ui.transform = Transform2D(Vector2(2.0, 0.0), Vector2(0.0, 2.0), Vector2.ZERO)
    add_child(ui)
    var panel := Panel.new()
    panel.position = Vector2(4, 4)
    panel.size = Vector2(312, 40)
    panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
    panel.add_theme_stylebox_override("panel", _style(Color("#080d10dd"), Color("#657077")))
    ui.add_child(panel)
    status_label = Label.new()
    status_label.position = Vector2(8, 3)
    status_label.size = Vector2(296, 34)
    status_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
    status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    status_label.clip_text = true
    status_label.add_theme_color_override("font_color", Color("#d5d0bd"))
    status_label.add_theme_font_size_override("font_size", 10)
    panel.add_child(status_label)
    message_label = Label.new()
    message_label.position = Vector2(8, 44)
    message_label.size = Vector2(304, 25)
    message_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
    message_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    message_label.clip_text = true
    message_label.add_theme_color_override("font_color", Color("#e6d9b8"))
    message_label.add_theme_font_size_override("font_size", 9)
    ui.add_child(message_label)
    prompt_label = Label.new()
    prompt_label.position = Vector2(8, 72)
    prompt_label.size = Vector2(304, 22)
    prompt_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
    prompt_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    prompt_label.clip_text = true
    prompt_label.add_theme_color_override("font_color", Color("#c2c0b5"))
    prompt_label.add_theme_font_size_override("font_size", 8)
    ui.add_child(prompt_label)
    _make_touch_button("◀", Vector2(8, 96), "left")
    _make_touch_button("▶", Vector2(48, 96), "right")
    _make_touch_button("▲", Vector2(8, 132), "up")
    _make_touch_button("▼", Vector2(48, 132), "down")
    _make_touch_button("БЕГ", Vector2(88, 132), "run")
    _make_touch_button("E", Vector2(276, 132), "interact")
    _make_touch_button("⌚", Vector2(194, 132), "watch")
    _make_touch_button("F", Vector2(276, 96), "flash")
    _make_touch_button("I", Vector2(194, 96), "inventory")
    _make_touch_button("M", Vector2(234, 96), "map")
    _make_touch_button("C", Vector2(234, 132), "camera")
    _make_touch_button("Ⅱ", Vector2(276, 48), "menu")
    menu_panel = Panel.new()
    menu_panel.position = Vector2.ZERO
    menu_panel.size = Vector2(W, H)
    var menu_clear := StyleBoxFlat.new()
    menu_clear.bg_color = Color(0, 0, 0, 0)
    menu_clear.set_border_width_all(0)
    menu_panel.add_theme_stylebox_override("panel", menu_clear)
    ui.add_child(menu_panel)
    var title := Label.new()
    title.text = "ПЕРЕРАБОТКА"
    title.position = Vector2(10, 7)
    title.size = Vector2(200, 25)
    title.clip_text = true
    title.add_theme_font_size_override("font_size", 20)
    title.add_theme_color_override("font_color", Color("#e6ddd0"))
    menu_panel.add_child(title)
    var subtitle := Label.new()
    subtitle.text = "ТВОЯ СМЕНА НИКОГДА НЕ ЗАКОНЧИТСЯ..."
    subtitle.position = Vector2(14, 33)
    subtitle.size = Vector2(190, 13)
    subtitle.add_theme_font_size_override("font_size", 7)
    subtitle.add_theme_color_override("font_color", Color("#d0c5b5"))
    menu_panel.add_child(subtitle)
    # Compact menu controls sized for the 320x180 viewport.
    var menu_specs := [
        ["НОВАЯ ИГРА", _start_new_game],
        ["ПРОДОЛЖИТЬ", _start_game],
        ["ПЕРСОНАЖИ", _open_character_gallery],
        ["НАСТРОЙКИ", _toggle_settings],
        ["АВТОРЫ", _show_credits]
    ]
    for i in range(menu_specs.size()):
        var menu_button := Button.new()
        menu_button.text = menu_specs[i][0]
        menu_button.position = Vector2(14, 60 + i * 19)
        menu_button.size = Vector2(132, 17)
        menu_button.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
        _style_menu_button(menu_button, i == 0)
        menu_button.pressed.connect(menu_specs[i][1])
        menu_panel.add_child(menu_button)
    settings_panel = Panel.new()
    settings_panel.position = Vector2(40, 30)
    settings_panel.size = Vector2(240, 120)
    settings_panel.visible = false
    settings_panel.add_theme_stylebox_override("panel", _style(Color("#090e11f2"), Color("#9a8569")))
    ui.add_child(settings_panel)
    var settings_text := Label.new()
    settings_text.text = "УПРАВЛЕНИЕ\nA/D ИЛИ ◀ ▶ — ВЛЕВО/ВПРАВО\nW/S ИЛИ ↑/↓ — В ГЛУБИНУ\nE — ДЕЙСТВИЕ / ДВЕРИ\nF — ФОНАРЬ   C — КАМЕРЫ\nНА ЭКРАНЕ: ▲ ▼ — ГЛУБИНА"
    settings_text.position = Vector2(10, 8)
    settings_text.size = Vector2(220, 82)
    settings_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    settings_text.add_theme_font_size_override("font_size", 10)
    settings_text.add_theme_color_override("font_color", Color("#c7c0ad"))
    settings_panel.add_child(settings_text)
    var close_settings := Button.new()
    close_settings.text = "НАЗАД"
    close_settings.position = Vector2(84, 94)
    close_settings.size = Vector2(72, 19)
    close_settings.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
    close_settings.add_theme_font_size_override("font_size", 10)
    close_settings.pressed.connect(func(): settings_panel.visible = false)
    settings_panel.add_child(close_settings)
    gallery_panel = Panel.new()
    gallery_panel.position = Vector2(12, 10)
    gallery_panel.size = Vector2(296, 160)
    gallery_panel.visible = false
    gallery_panel.add_theme_stylebox_override("panel", _style(Color("#080d10", 0.34), Color("#9a8569")) )
    ui.add_child(gallery_panel)
    var gallery_title := Label.new()
    gallery_title.text = "АРХИВ ПЕРСОНАЖЕЙ"
    gallery_title.position = Vector2(9, 4)
    gallery_title.size = Vector2(180, 13)
    gallery_title.add_theme_font_size_override("font_size", 12)
    gallery_title.add_theme_color_override("font_color", Color("#e0d3bd"))
    gallery_panel.add_child(gallery_title)
    var gallery_subtitle := Label.new()
    gallery_subtitle.text = "ДОСЬЕ / НАБЛЮДЕНИЕ"
    gallery_subtitle.position = Vector2(190, 6)
    gallery_subtitle.size = Vector2(96, 10)
    gallery_subtitle.clip_text = true
    gallery_subtitle.add_theme_font_size_override("font_size", 7)
    gallery_subtitle.add_theme_color_override("font_color", Color("#8c9a91"))
    gallery_panel.add_child(gallery_subtitle)
    for i in range(9):
        var character_button := Button.new()
        character_button.text = ["ИВАН", "АСЯ", "БОРИС", "Б. ХОППЕР", "БУЛЬБИК", "МИСС МУРР", "МАДАМ САЛЬДО", "ПИНГ", "ХОЗЯЙКА КАФЕ"][i]
        character_button.position = Vector2(7, 22 + i * 14)
        character_button.size = Vector2(91, 13)
        character_button.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
        character_button.add_theme_font_size_override("font_size", 8)
        character_button.focus_mode = Control.FOCUS_NONE
        character_button.add_theme_color_override("font_color", Color("#d0c7b5"))
        character_button.add_theme_stylebox_override("normal", _style(Color("#11191b"), Color("#46514e")))
        character_button.add_theme_stylebox_override("hover", _style(Color("#29312f"), Color("#b09a76")))
        character_button.pressed.connect(_select_gallery_character.bind(i))
        gallery_panel.add_child(character_button)
    gallery_name_label = Label.new()
    gallery_name_label.position = Vector2(163, 23)
    gallery_name_label.size = Vector2(123, 25)
    gallery_name_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    gallery_name_label.add_theme_font_size_override("font_size", 10)
    gallery_name_label.add_theme_color_override("font_color", Color("#e2c99e"))
    gallery_panel.add_child(gallery_name_label)
    gallery_description_label = Label.new()
    gallery_description_label.position = Vector2(163, 52)
    gallery_description_label.size = Vector2(123, 68)
    gallery_description_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    gallery_description_label.clip_text = true
    gallery_description_label.add_theme_font_size_override("font_size", 8)
    gallery_description_label.add_theme_color_override("font_color", Color("#c2c0b5"))
    gallery_panel.add_child(gallery_description_label)
    var gallery_motion := Label.new()
    gallery_motion.text = "АНИМАЦИЯ: ОЖИДАНИЕ"
    gallery_motion.position = Vector2(163, 123)
    gallery_motion.size = Vector2(123, 11)
    gallery_motion.add_theme_font_size_override("font_size", 8)
    gallery_motion.add_theme_color_override("font_color", Color("#8b9b91"))
    gallery_panel.add_child(gallery_motion)
    var gallery_back := Button.new()
    gallery_back.text = "НАЗАД"
    gallery_back.position = Vector2(216, 139)
    gallery_back.size = Vector2(69, 17)
    gallery_back.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
    gallery_back.add_theme_font_size_override("font_size", 9)
    gallery_back.pressed.connect(_close_character_gallery)
    gallery_panel.add_child(gallery_back)
    _select_gallery_character(0)

    story_panel = Panel.new()
    story_panel.position = Vector2(30, 101)
    story_panel.size = Vector2(260, 48)
    story_panel.visible = false
    story_panel.add_theme_stylebox_override("panel", _style(Color("#080d10ee"), Color("#9b8768")))
    ui.add_child(story_panel)
    story_speaker = Label.new()
    story_speaker.position = Vector2(7, 3)
    story_speaker.size = Vector2(245, 11)
    story_speaker.add_theme_font_size_override("font_size", 10)
    story_speaker.add_theme_color_override("font_color", Color("#d7b98c"))
    story_panel.add_child(story_speaker)
    story_text = Label.new()
    story_text.position = Vector2(7, 15)
    story_text.size = Vector2(245, 28)
    story_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    story_text.clip_text = true
    story_text.add_theme_font_size_override("font_size", 8)
    story_text.add_theme_color_override("font_color", Color("#d1d0c4"))
    story_panel.add_child(story_text)

func _style_menu_button(button: Button, highlighted: bool) -> void:
    button.pressed.connect(func(): _play_sound("ui_select.wav"))
    button.add_theme_font_size_override("font_size", 8)
    button.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
    button.alignment = HORIZONTAL_ALIGNMENT_CENTER
    button.focus_mode = Control.FOCUS_NONE
    button.add_theme_color_override("font_color", Color("#f0e9df"))
    button.add_theme_color_override("font_hover_color", Color("#ffddd0"))
    button.add_theme_color_override("font_pressed_color", Color("#ffffff"))
    button.add_theme_stylebox_override("normal", _style(Color("#08090ab8"), Color("#8d2826") if highlighted else Color("#4c4540")))
    button.add_theme_stylebox_override("hover", _style(Color("#32100fcf"), Color("#d64a3f")))
    button.add_theme_stylebox_override("pressed", _style(Color("#681b18"), Color("#ef7868")))

func _start_new_game() -> void:
    # Explicitly starting over is the only action allowed to replace a newer save.
    incompatible_save_detected = false
    # A new run must be isolated from every previous save, including late-game flags.
    night = 1
    night_clock = 0.0
    room = 0
    day_mode = false
    day_intro_pending = false
    day_quest_done = false
    home_letter_read = false
    cafe_clue_heard = false
    spare_parts_taken = false
    old_store_searched = false
    commute_active = false
    sleep_transition_timer = 0.0
    commute_scare_stage = 0
    commute_scare_flash = 0.0
    commute_pause_timer = 0.0
    springlock_stage = 0
    springlock_timer = 0.0
    springlock_safe_window = false
    springlock_death_armed = false
    springlock_inside = false
    in_locker = false
    hide_progress = 0.0
    player_x = 160.0
    player_y = 143.0
    facing = 1
    depth_facing = 0
    boris_call_stage = 0
    boris_call_lines.clear()
    boris_call_index = 0
    boris_call_night = 0
    boris_midcall_sent = false
    boris_ring_clock = 0.0
    boris_line_clock = 0.0
    boris_line_duration = 3.0
    story_lines.clear()
    story_index = 0
    story_line_clock = 0.0
    story_line_duration = 3.0
    story_chapter = ""
    story_active = false
    intro_active = false
    intro_phase = 0
    intro_clock = 0.0
    intro_fade = 0.0
    finale_active = false
    finale_clock = 0.0
    newspaper_ending_active = false
    ending_kind = ""
    dead = false
    won = false
    paused = false
    started = false
    camera_mode = false
    watch_open = false
    inventory_open = false
    inventory_page = 0
    map_open = false
    map_destination_room = -1
    player_noise_timer = 0.0
    player_noise_strength = 0.0
    jumpscare_time = 0.0
    threat = 0.0
    hopper_was_watched = false
    message = ""
    message_time = 0.0
    interact_text = ""
    ambience_event_clock = 0.0
    ambience_event_room = -1
    player_step_clock = 0.0
    body_audio_clock = 0.0
    power = 100.0
    psyche = 100.0
    fatigue = 0.0
    meal_used_this_night = false
    medicine_used_this_night = false
    fuel = 0.0
    generator_on = false
    canisters = 0
    canister_pickups = [false, false]
    left_shutter = false
    right_shutter = false
    flashlight = false
    flashlight_owned = false
    tablet_owned = false
    clues = 0
    evidence_collected = false
    bathroom_body_found = false
    park_clue_collected = false
    tasks_done = 0
    location_objectives = [false, false, false, false, false, false, false, false, false, false]
    objective_stage = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    readable_notes.clear()
    selected_note_index = 0
    cleanup_event_checked = false
    cleanup_active = false
    cleanup_deadline = 0.0
    cleanup_spots = [false, false, false]
    cleanup_spots_total = 0
    _schedule_office_cleanup()
    enemy_room = [1, 2, 4, 3, 5]
    enemy_x = [25.0, 280.0, 145.0, 70.0, 250.0]
    enemy_y = [125.0, 117.0, 133.0, 121.0, 128.0]
    enemy_facing = [1, -1, 1, -1, 1]
    enemy_cooldown = [5.0, 9.0, 13.0, 17.0, 22.0]
    _reset_mascot_ai()
    _save_progress()
    _start_game()

func _show_credits() -> void:
    story_active = true
    story_panel.visible = true
    story_chapter = "credits"
    story_lines = [{"speaker": "HOPPER INC. / АВТОРЫ", "text": "ПЕРЕРАБОТКА\nИгра и история: команда проекта.\nСпасибо, что вышли на смену."}]
    story_index = 0
    _advance_story()

func _style(bg: Color, border: Color) -> StyleBoxFlat:
    var s := StyleBoxFlat.new()
    s.bg_color = bg
    s.border_color = border
    s.set_border_width_all(1)
    s.set_corner_radius_all(0)
    return s

func _make_touch_button(label_text: String, pos: Vector2, action: String) -> void:
    var b := Button.new()
    b.text = label_text
    b.position = pos
    b.size = Vector2(36, 32)
    b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
    b.add_theme_font_size_override("font_size", 10 if label_text.length() > 2 else 12)
    b.focus_mode = Control.FOCUS_NONE
    b.add_theme_color_override("font_color", Color("#e0d9c8"))
    b.add_theme_stylebox_override("normal", _style(Color("#11191dcc"), Color("#768087")))
    b.add_theme_stylebox_override("pressed", _style(Color("#5b3028"), Color("#c58c69")))
    b.pressed.connect(func(): _play_sound("ui_select.wav"))
    ui.add_child(b)
    touch_controls.append(b)
    if action == "interact":
        touch_interact_button = b
        b.pressed.connect(_interact)
    elif action == "left":
        b.button_down.connect(func(): touch_left_held = true)
        b.button_up.connect(func(): touch_left_held = false)
        b.mouse_exited.connect(func(): touch_left_held = false)
    elif action == "right":
        b.button_down.connect(func(): touch_right_held = true)
        b.button_up.connect(func(): touch_right_held = false)
        b.mouse_exited.connect(func(): touch_right_held = false)
    elif action == "up":
        b.button_down.connect(func(): depth_up_held = true)
        b.button_up.connect(func(): depth_up_held = false)
        b.mouse_exited.connect(func(): depth_up_held = false)
    elif action == "down":
        b.button_down.connect(func(): depth_down_held = true)
        b.button_up.connect(func(): depth_down_held = false)
        b.mouse_exited.connect(func(): depth_down_held = false)
    elif action == "run":
        b.button_down.connect(func(): touch_run_held = true)
        b.button_up.connect(func(): touch_run_held = false)
        b.mouse_exited.connect(func(): touch_run_held = false)
    elif action == "flash":
        b.pressed.connect(func(): _toggle_flashlight())
    elif action == "camera":
        b.pressed.connect(func(): _toggle_tablet_camera())
    elif action == "map":
        b.pressed.connect(func(): _toggle_tablet_map())
    elif action == "inventory":
        b.pressed.connect(func(): inventory_open = not inventory_open)
    elif action == "watch":
        b.pressed.connect(_toggle_wristwatch)
    elif action == "menu":
        b.pressed.connect(func(): paused = not paused)

func _open_character_gallery() -> void:
    gallery_open = true
    menu_panel.visible = false
    gallery_panel.visible = true
    _select_gallery_character(gallery_selected)

func _close_character_gallery() -> void:
    gallery_open = false
    gallery_panel.visible = false
    menu_panel.visible = true

func _select_gallery_character(index: int) -> void:
    gallery_selected = clampi(index, 0, 8)
    var names := ["ИВАН — НОВЫЙ СОТРУДНИК", "АСЯ — СОТРУДНИЦА КОМПАНИИ", "БОРИС — СОПРОВОЖДАЮЩИЙ", "АРКАДИЙ ХОППЕР — ВЛАДЕЛЕЦ", "БУЛЬБИК — МАСКОТ-ХОМЯК", "МИСС МУРР — МАСКОТ-КОШКА", "МАДАМ САЛЬДО — МАСКОТ-ПОПУГАЙ", "ПИНГ — МАСКОТ-ПИНГВИН", "ХОЗЯЙКА КАФЕ — СВИДЕТЕЛЬ"]
    var descriptions := [
        "Игрок. Иван устраивается на ночную смену и постепенно раскрывает, что скрывает 13-й этаж. В движении чередует шаги; в покое едва заметно дышит. Часы проверяет только на запястье.",
        "Ася связана с внутренней жизнью компании и оставляет важные следы в истории. Её образ раскрывается через разговоры и найденные материалы. В сценах — спокойная живая поза и небольшие движения головы.",
        "Борис встречает Ивана в здании и проводит первоначальное знакомство. За его приветливостью скрывается знание о правилах ночной смены. В диалогах использует сдержанные жесты и повороты корпуса.",
        "Аркадий Хоппер — человек внутри старого пружинного костюма кролика. Главный антагонист: потёртая серая оболочка, длинные уши, тёмные глазницы и видимые детали механизма. Его движения резкие и механические; в конце костюм губит самого владельца.",
        "Бублик — хомяк-маскот. Передвигается короткими быстрыми рывками, принюхивается и подёргивает усами. Его маршрут проходит через коридор, приёмную, столовую и архив.",
        "Мисс Мурр — кошка-маскот. Двигается тихо, прислушивается и слегка подёргивает ушами. Появляется в мастерской, раздевалке и служебных помещениях.",
        "Мадам Сальдо — попугай-маскот. Перья подрагивают, голова поворачивается короткими рывками. Использует верхние и наружные служебные маршруты.",
        "Пинг — пингвин-маскот. Дышит холодным паром и движется тяжеловато. Может вмешиваться в работу генератора, поэтому его появление особенно опасно.",
        "Хозяйка кафе — независимый свидетель истории Хоппера. Она помнит семейную лавку, старых работников и то, как компания присвоила чужие записи. Говорит спокойно, но заметно нервничает, когда речь заходит о H-01."
    ]
    gallery_name_label.text = names[gallery_selected]
    gallery_description_label.text = descriptions[gallery_selected]
    queue_redraw()

func _draw_character_gallery_art() -> void:
    var t := ambience_clock
    var x := 132.0
    var y := 133.0
    var idx := gallery_selected - 4
    var gallery_angle := int(floor(t / 2.8)) % 3
    if gallery_selected == 3 and mascot_sprite_textures.size() > 4 and mascot_sprite_textures[4] is Texture2D:
        var servo := sin(t * 0.42) * 0.18
        var hopper_view: Texture2D = mascot_sprite_textures[4]
        if gallery_angle == 1 and mascot_side_textures.size() > 4 and mascot_side_textures[4] is Texture2D:
            hopper_view = mascot_side_textures[4]
        elif gallery_angle == 2 and mascot_back_textures.size() > 4 and mascot_back_textures[4] is Texture2D:
            hopper_view = mascot_back_textures[4]
        var hopper_frames: Array = mascot_animation_textures[4].get("idle", []) if mascot_animation_textures.size() > 4 else []
        if hopper_frames.size() == 24:
            var hopper_frame: Dictionary = hopper_frames[int(floor(t * 1.8)) % 24]
            var hopper_direction := "front" if gallery_angle == 0 else ("side" if gallery_angle == 1 else "back")
            var hopper_texture := _load_animation_texture(str(hopper_frame.get(hopper_direction + "_path", "")))
            if hopper_texture is Texture2D:
                hopper_view = hopper_texture
        draw_set_transform(Vector2(x, y + servo), sin(t * 0.31) * 0.004, Vector2.ONE)
        var hopper_gallery_rect := Rect2(-34, -108, 68, 108)
        if _uses_full_release_mascot(4):
            hopper_gallery_rect = Rect2(-56, -128, 112, 128)
        draw_texture_rect(hopper_view, hopper_gallery_rect, false)
        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
        if gallery_angle == 0 and not _uses_full_release_mascot(4):
            _draw_mascot_animation_overlay(4, x, y + servo)
    elif gallery_selected >= 4 and gallery_selected <= 7 and idx < mascot_sprite_textures.size() and mascot_sprite_textures[idx] is Texture2D:
        var bob: float = sin(t * [1.4, 1.0, 1.2, 0.8, 0.9][idx]) * [1.2, 0.55, 0.8, 0.4, 0.25][idx]
        var sway: float = sin(t * 0.7 + float(idx)) * [1.2, 0.6, 0.8, 0.3, 0.15][idx]
        var stride: float = sin(t * [8.5, 6.8, 6.2, 7.7, 4.8][idx])
        var gait := absf(stride) * 0.8
        var mascot_view: Texture2D = mascot_sprite_textures[idx]
        if gallery_angle == 1 and mascot_side_textures.size() > idx and mascot_side_textures[idx] is Texture2D:
            mascot_view = mascot_side_textures[idx]
        elif gallery_angle == 2 and mascot_back_textures.size() > idx and mascot_back_textures[idx] is Texture2D:
            mascot_view = mascot_back_textures[idx]
        if idx == 4:
            bob = sin(t * 0.75) * 0.15
            sway = sin(t * 0.38) * 0.12
        var mascot_gallery_frames: Array = mascot_animation_textures[idx].get("idle", []) if mascot_animation_textures.size() > idx else []
        if mascot_gallery_frames.size() == 24:
            var mascot_gallery_frame: Dictionary = mascot_gallery_frames[int(floor(t * 2.4 + float(idx))) % 24]
            var mascot_gallery_direction := "front" if gallery_angle == 0 else ("side" if gallery_angle == 1 else "back")
            var mascot_gallery_path := str(mascot_gallery_frame.get(mascot_gallery_direction + "_path", ""))
            var mascot_gallery_texture := _load_animation_texture(mascot_gallery_path)
            if mascot_gallery_texture is Texture2D:
                mascot_view = mascot_gallery_texture
        draw_set_transform(Vector2(x + sway, y + bob - gait), sin(t * 0.8 + float(idx)) * 0.018, Vector2(1.0 + gait * 0.004, 1.0 - gait * 0.004))
        var mascot_gallery_rect := Rect2(-31, -100, 62, 100)
        if _uses_full_release_mascot(idx):
            mascot_gallery_rect = Rect2(-56, -128, 112, 128)
        draw_texture_rect(mascot_view, mascot_gallery_rect, false)
        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
        if gallery_angle == 0 and not _uses_full_release_mascot(idx):
            _draw_mascot_animation_overlay(idx, x + sway, y + bob - gait)
    elif gallery_selected == 0 and player_sprite_textures.size() > 0 and player_sprite_textures[0] is Texture2D:
        var bob := sin(t * 1.6) * 0.45
        var player_view: Texture2D = player_sprite_textures[0]
        if gallery_angle == 1 and player_side_textures.size() > 0 and player_side_textures[0] is Texture2D:
            player_view = player_side_textures[0]
        elif gallery_angle == 2 and player_back_textures.size() > 0 and player_back_textures[0] is Texture2D:
            player_view = player_back_textures[0]
        var player_gallery_frames: Array = player_animation_textures.get("idle", [])
        if player_gallery_frames.size() == 24:
            var player_gallery_frame: Dictionary = player_gallery_frames[int(floor(t * 2.3)) % 24]
            var player_gallery_direction := "front" if gallery_angle == 0 else ("side" if gallery_angle == 1 else "back")
            var player_gallery_texture := _load_animation_texture(str(player_gallery_frame.get(player_gallery_direction + "_path", "")))
            if player_gallery_texture is Texture2D:
                player_view = player_gallery_texture
        draw_set_transform(Vector2(x, y + bob), sin(t * 1.1) * 0.008, Vector2.ONE)
        var player_gallery_rect := Rect2(-26, -76, 52, 76)
        if _uses_full_release_player():
            player_gallery_rect = Rect2(-56, -128, 112, 128)
        draw_texture_rect(player_view, player_gallery_rect, false)
        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
        if gallery_angle == 0:
            var blink := pow(maxf(0.0, sin(t * 0.65 + 1.2)), 18.0)
            draw_rect(Rect2(x - 4, y - 59, 2, 1), Color("#e4d3b8", blink * 0.55))
    elif (gallery_selected == 1 or gallery_selected == 2 or gallery_selected == 8) and human_sprite_textures.size() >= 10:
        var human_offset := 0 if gallery_selected == 1 else (3 if gallery_selected == 2 else 7)
        var pose := 0
        if fposmod(t * 2.2, 1.0) > 0.5:
            pose = 1 if int(t * 5.0) % 2 == 0 else 2
        var human_texture = human_sprite_textures[human_offset + pose]
        if gallery_angle == 1 and human_side_textures.size() > human_offset + pose and human_side_textures[human_offset + pose] is Texture2D:
            human_texture = human_side_textures[human_offset + pose]
        elif gallery_angle == 2 and human_back_textures.size() > human_offset + pose and human_back_textures[human_offset + pose] is Texture2D:
            human_texture = human_back_textures[human_offset + pose]
        var human_animation_index := 0 if gallery_selected == 1 else (1 if gallery_selected == 2 else 2)
        if human_animation_textures.size() > human_animation_index:
            var preview_action := "walk" if pose > 0 else "idle"
            var preview_frames: Array = human_animation_textures[human_animation_index].get(preview_action, [])
            if preview_frames.size() == 24:
                var preview_frame: Dictionary = preview_frames[int(floor(t * (7.0 if pose > 0 else 2.2))) % 24]
                var preview_texture = human_texture
                var preview_direction := "front" if gallery_angle == 0 else ("side" if gallery_angle == 1 else "back")
                var preview_frame_texture := _load_animation_texture(str(preview_frame.get(preview_direction + "_path", "")))
                if preview_frame_texture is Texture2D:
                    preview_texture = preview_frame_texture
                if preview_texture is Texture2D:
                    human_texture = preview_texture
        var breath := sin(t * (1.35 if gallery_selected == 1 else (0.9 if gallery_selected == 2 else 0.72))) * 0.5
        draw_set_transform(Vector2(x, y + breath), sin(t * 0.8) * 0.006, Vector2.ONE)
        if human_texture is Texture2D:
            draw_texture_rect(human_texture, Rect2(-34, -108, 68, 108), false)
        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
        draw_rect(Rect2(x - 27, y - 3, 54, 3), Color("#090d0e", 0.65))
    else:
        draw_rect(Rect2(x - 20, y - 50, 40, 48), Color("#242d30"))
        draw_rect(Rect2(x - 14, y - 74, 28, 27), Color("#8b705a"))
    draw_rect(Rect2(96, 19, 195, 140), Color("#0c1315", 0.16), false, 1)
    draw_rect(Rect2(99, 24, 58, 112), Color("#101719", 0.55), false, 1)

func _start_game() -> void:
    if incompatible_save_detected:
        _say("ЭТО СОХРАНЕНИЕ СОЗДАНО В БОЛЕЕ НОВОЙ ВЕРСИИ. НАЧНИТЕ НОВУЮ ИГРУ, ЧТОБЫ СОЗДАТЬ ОТДЕЛЬНОЕ СОХРАНЕНИЕ.", 7.0)
        return
    started = true
    paused = false
    night_clock = 0.0
    menu_panel.visible = false
    if night >= 7:
        _set_music("finale_theme")
        _start_hopper_finale()
    elif day_intro_pending:
        _set_music("dawn_theme")
        _begin_story("day_%d" % maxi(1, night - 1))
    elif commute_active:
        day_mode = false
        room = 16
        player_x = clampf(player_x, 13.0, 307.0)
        player_y = 143.0
        _set_room_ambience()
        _set_music("night_theme")
        _say("НОЧНОЙ ПУТЬ ВОЗОБНОВЛЁН. ДОЙДИТЕ ДО ВХОДА В КОМПАНИЮ.", 4.0)
    elif day_mode:
        if room not in [4, 16, 17, 18]:
            room = 16
        _set_room_ambience()
        _set_music("dawn_theme")
        _say("ДНЕВНОЕ ДЕЛО ВОЗОБНОВЛЕНО. " + _day_quest_prompt(), 5.0)
    elif night == 1 and clues == 0 and tasks_done == 0:
        _set_music("prologue_theme")
        _start_intro_sequence()
    else:
        _set_music("night_theme")
        _begin_story("night_%d" % night)

func _start_intro_sequence() -> void:
    _set_music("prologue_theme")
    intro_active = true
    intro_phase = 0
    intro_clock = 0.0
    intro_fade = 1.0
    story_active = false
    story_panel.visible = false
    room = 0
    _play_sound("phone_ring.wav")
    _set_room_ambience()

func _advance_intro() -> void:
    intro_phase += 1
    intro_clock = 0.0
    intro_fade = 1.0
    match intro_phase:
        1:
            _set_ambient_track("car_drive")
            _play_sound("car_engine_start.wav")
        2:
            _set_ambient_track("park_ambience")
            _play_sound("car_door.wav")
        3:
            _set_ambient_track("reception_ambience")
            _play_sound("door_open.wav")
        4:
            _set_ambient_track("office_hum")
            _play_sound("door_close.wav")
    if intro_phase >= 5:
        intro_active = false
        room = 0
        player_x = 160.0
        night_clock = 0.0
        _set_room_ambience()
        _begin_story("prologue")

func _begin_story(chapter_id: String) -> void:
    var file := FileAccess.open("res://data/story.json", FileAccess.READ)
    if file == null:
        story_active = false
        _say("СМЕНА %d. НЕ ДОВЕРЯЙТЕ ТИШИНЕ." % night, 4.0)
        return
    var parser := JSON.new()
    if parser.parse(file.get_as_text()) != OK:
        story_active = false
        _say("СМЕНА %d. НЕ ДОВЕРЯЙТЕ ТИШИНЕ." % night, 4.0)
        return
    var data: Dictionary = parser.data
    var chapters: Array = data.get("chapters", [])
    var selected: Dictionary = {}
    for chapter in chapters:
        if str(chapter.get("id", "")) == chapter_id:
            selected = chapter
            break
    if selected.is_empty():
        story_active = false
        return
    story_chapter = chapter_id
    story_lines = selected.get("lines", [])
    story_index = 0
    story_active = true
    story_panel.visible = true
    _advance_story()

func _advance_story() -> void:
    story_line_clock = 0.0
    if story_index >= story_lines.size():
        story_active = false
        story_panel.visible = false
        if story_chapter == "credits":
            story_active = false
            story_panel.visible = false
        elif story_chapter == "prologue":
            _begin_story("night_1")
        elif story_chapter.begins_with("day_"):
            day_intro_pending = false
            day_mode = true
            room = 16
            player_x = 160.0
            player_y = 143.0
            _set_room_ambience()
            _set_music("dawn_theme")
            _say("УТРО. " + _day_quest_prompt() + " ПОСЛЕ ДЕЛА ВЕРНИТЕСЬ ДОМОЙ И ЛОЖИТЕСЬ СПАТЬ.", 7.0)
            _save_progress()
        elif story_chapter.begins_with("night_"):
            _set_music("night_theme")
            match night:
                1:
                    _say("ПЕРВАЯ СМЕНА. МАСКОТЫ ОСТАЮТСЯ НЕПОДВИЖНЫМИ. ИЗУЧИТЕ ЗДАНИЕ.", 4.0)
                2:
                    _say("БУЛИК ПОКИНУЛ СВОЁ МЕСТО. ПРОВЕРЯЙТЕ КОРИДОР И РЕСЕПШЕН.", 4.0)
                3:
                    _say("В АРХИВЕ СЛЫШНЫ ЦАРАПАНЬЕ. МИСС МУРР УЖЕ НЕ СПИТ.", 4.0)
                4:
                    _say("ПИТАНИЕ СКАЧЕТ. ПИНГ ИЩЕТ ДОРОГУ К ГЕНЕРАТОРУ.", 4.0)
                5:
                    _say("С КРЫШИ ДОНОСИТСЯ СВИСТ. МАДАМ САЛЬДО ВЫШЛА ИЗ ПАРКА.", 4.0)
                6:
                    _say("АРХИВНЫЕ КАМЕРЫ ПОКАЗЫВАЮТ ХОППЕРА. НЕ ОТВОДИТЕ ВЗГЛЯД.", 4.0)
            boris_midcall_sent = false
            _start_boris_call(night, false)
        elif story_chapter == "hopper_finale":
            finale_active = false
            story_active = false
            newspaper_ending_active = true
            won = true
            night = 7
            story_panel.visible = false
            _set_music("silence")
            _play_sound("alarm.wav")
            _save_progress()
        return
    var line: Dictionary = story_lines[story_index]
    story_speaker.text = str(line.get("speaker", ""))
    story_text.text = str(line.get("text", ""))
    _play_dialogue_voice(story_speaker.text)
    story_index += 1
    story_line_duration = clampf(2.8 + str(line.get("text", "")).length() / 17.0, 3.6, 9.0)
    story_line_clock = 0.0

func _toggle_settings() -> void:
    settings_panel.visible = not settings_panel.visible

func _investigation_hotspot_x(room_id: int, stage: int) -> float:
    # Each room has two inspect points placed clear of its actual door anchors.
    # This avoids the old bug where the evidence zone intercepted door inputs.
    var hotspots: Dictionary = {
        6: [120.0, 226.0],
        7: [125.0, 230.0],
        8: [125.0, 230.0],
        9: [145.0, 215.0],
        10: [130.0, 205.0],
        11: [130.0, 155.0],
        12: [130.0, 205.0],
        13: [130.0, 230.0],
        14: [130.0, 230.0],
        15: [175.0, 230.0]
    }
    var points: Array = hotspots.get(room_id, [])
    if stage < 0 or stage >= points.size():
        return -1.0
    return float(points[stage])


func _investigation_hotspot_label(room_id: int, stage: int) -> String:
    var labels: Dictionary = {
        6: ["ЖУРНАЛ", "НАСТОЛЬНАЯ ЛАМПА"],
        7: ["ПРИНТЕР", "ТЕЛЕЖКА С ПАПКАМИ"],
        8: ["МОНИТОРЫ", "КАМЕРА НАБЛЮДЕНИЯ"],
        9: ["ЗАПИСКА", "СТОЛИК"],
        10: ["СКАМЬЯ", "ЯЩИК У ШКАФЧИКОВ"],
        11: ["АПТЕЧКА", "ФЛАКОН"],
        12: ["ГРУЗОВОЙ ЯЩИК", "ПОГРУЗЧИК"],
        13: ["ЭНДОСКЕЛЕТ", "МЕХАНИЧЕСКАЯ РУКА"],
        14: ["АВАРИЙНЫЙ ЩИТОК", "ВЕНТИЛЯТОР"],
        15: ["РАЦИЯ", "АНТЕННА"]
    }
    var room_labels: Array = labels.get(room_id, [])
    if stage < 0 or stage >= room_labels.size():
        return "УЛИКА"
    return str(room_labels[stage])


func _nearby_room_exit() -> int:
    if player_y < 108.0:
        return -1
    var nearest_room := -1
    var nearest_distance := 11.0
    for neighbor in _room_neighbors(room):
        var door_x := _player_route_door_x(room, neighbor)
        if door_x < 0.0:
            continue
        var distance := absf(player_x - door_x)
        if distance <= nearest_distance:
            nearest_distance = distance
            nearest_room = neighbor
    return nearest_room


func _player_route_door_x(from_room: int, to_room: int) -> float:
    # Player door anchors mirror the actual E-interaction branches in _interact().
    var anchors: Dictionary = {
        0: {1: 103.0, 19: 78.0},
        1: {0: 30.0, 6: 75.0, 7: 110.0, 3: 157.0, 9: 200.0, 4: 235.0, 2: 285.0},
        2: {1: 30.0, 5: 280.0},
        3: {1: 30.0, 11: 285.0},
        4: {1: 30.0, 16: 30.0, 21: 30.0},
        5: {2: 30.0, 14: 280.0},
        6: {1: 30.0, 7: 90.0, 8: 270.0, 9: 180.0},
        7: {6: 30.0, 10: 270.0, 12: 160.0},
        8: {6: 30.0, 9: 270.0, 13: 160.0},
        9: {6: 30.0, 10: 90.0, 11: 270.0},
        10: {7: 30.0, 9: 90.0, 11: 180.0, 12: 270.0},
        11: {3: 30.0, 9: 90.0, 10: 180.0, 13: 270.0},
        12: {7: 30.0, 10: 90.0, 13: 180.0, 14: 270.0},
        13: {8: 30.0, 11: 90.0, 12: 180.0, 14: 270.0},
        14: {5: 30.0, 12: 90.0, 13: 180.0, 15: 270.0},
        15: {14: 30.0},
        16: {4: 30.0, 17: 88.0, 18: 170.0},
        17: {16: 30.0},
        18: {16: 30.0},
        19: {0: 30.0, 20: 270.0},
        20: {19: 30.0},
        21: {4: 30.0}
    }
    var room_anchors: Dictionary = anchors.get(from_room, {})
    return float(room_anchors.get(to_room, -1.0))

func _interaction_hint_text() -> String:
    if dead or won or paused or intro_active or story_active or finale_active or camera_mode or map_open or inventory_open or in_locker:
        return ""
    var nearby_exit := _nearby_room_exit()
    if nearby_exit >= 0:
        return "E — ДВЕРЬ: " + ROOM_NAMES[nearby_exit]
    if room >= 6 and room <= 15:
        var objective_index := room - 6
        var hotspot_x := _investigation_hotspot_x(room, objective_stage[objective_index])
        if not location_objectives[objective_index] and hotspot_x >= 0.0 and absf(player_x - hotspot_x) <= 13.0:
            if not _quest_room_unlocked(room):
                return "УЛИКА ПОКА НЕДОСТУПНА"
            return "E — ИЗУЧИТЬ: " + _investigation_hotspot_label(room, objective_stage[objective_index])
    match room:
        0:
            if player_x >= 202.0 and player_x <= 246.0 and not flashlight_owned:
                return "E — ЗАБРАТЬ ФОНАРЬ И ПЛАНШЕТ"
            if player_x >= 125.0 and player_x <= 194.0:
                return "E — ОТКРЫТЬ СИСТЕМУ КАМЕР" if tablet_owned else "СНАЧАЛА ЗАБЕРИТЕ ПЛАНШЕТ"
            if player_x < 66.0 or player_x > 250.0:
                return "E — УПРАВЛЯТЬ ДВЕРЬЮ ОФИСА"
        2:
            var pickup_index := 0 if player_x < 160.0 else 1
            if player_x >= 38.0 and player_x <= 250.0 and not canister_pickups[pickup_index]:
                return "E — ПОДНЯТЬ КАНИСТРУ"
        3:
            if night >= 3 and not bathroom_body_found and player_x >= 112.0 and player_x <= 194.0:
                return "E — ОСМОТРЕТЬ ТЕЛО"
            if not evidence_collected and player_x >= 90.0 and player_x <= 220.0:
                return "E — ИЗУЧИТЬ НАДПИСЬ НА ЗЕРКАЛЕ"
        4:
            if day_mode and _day_quest_target_room() == 4 and not day_quest_done:
                return "E — ВЫПОЛНИТЬ ЗАДАНИЕ ДНЯ"
            if not park_clue_collected:
                return "E — ИЗУЧИТЬ СЛЕДЫ И ТАБЛИЧКУ"
        5:
            if canisters > 0 and not generator_on and player_x >= 40.0 and player_x <= 260.0:
                return "E — ЗАПУСТИТЬ ГЕНЕРАТОР"
        9:
            if player_x >= 225.0 and player_x <= 250.0 and not meal_used_this_night:
                return "E — ПЕРЕКУСИТЬ / ВОССТАНОВИТЬ СИЛЫ"
        10:
            if _can_hide_at_current_position():
                return "E — СПРЯТАТЬСЯ В ШКАФЧИК H-04"
        11:
            if player_x >= 200.0 and player_x <= 250.0 and not medicine_used_this_night:
                return "E — ВЗЯТЬ УСПОКОИТЕЛЬНОЕ"
        17:
            if not home_letter_read:
                return "E — ПРОЧИТАТЬ ПИСЬМО"
            if day_mode and day_quest_done and player_x >= 90.0 and player_x <= 245.0:
                return "E — ЗАПЕРЕТЬ ДОМ И ЛЕЧЬ СПАТЬ"
        18:
            if day_mode and _day_quest_target_room() == 18 and not day_quest_done:
                return "E — ВЫПОЛНИТЬ ЗАДАНИЕ ДНЯ"
            if not cafe_clue_heard:
                return "E — ПОГОВОРИТЬ С ХОЗЯЙКОЙ"
        19:
            if not spare_parts_taken and player_x >= 55.0 and player_x <= 250.0:
                return "E — ИЗУЧИТЬ СТЕЛЛАЖИ И ЖУРНАЛ"
        20:
            if not springlock_inside and springlock_stage == 0:
                return "E — ВОЙТИ В КОСТЮМ H-01"
            if springlock_stage < 3 and springlock_safe_window:
                return "E — ЗАКРЕПИТЬ ФИКСАТОР"
            if springlock_inside:
                return "ЖДИТЕ ДВОЙНОГО ЩЕЛЧКА МЕХАНИЗМА"
            if springlock_stage >= 3:
                return "E — ЗАВЕРШИТЬ ПРОВЕРКУ КОСТЮМА"
        21:
            if night < 5:
                return "ЗАМОК ОТКРОЕТСЯ ПО СЮЖЕТУ"
            if not old_store_searched and player_x >= 126.0 and player_x <= 194.0:
                return "E — ИЗУЧИТЬ ИГРУШКИ И ДОКУМЕНТЫ"
    return ""

func _draw_interaction_hint() -> void:
    var hint := _interaction_hint_text()
    if hint.is_empty():
        return
    var panel_width := minf(302.0, maxf(120.0, float(hint.length()) * 5.2 + 14.0))
    draw_rect(Rect2(7, 20, panel_width, 15), Color("#07100f", 0.88))
    draw_rect(Rect2(7, 20, panel_width, 15), Color("#9c8965", 0.64), false, 1)
    _pixel_text(hint, 13, 31, Color("#ead9b5"), panel_width - 12.0, 1)

func _draw_navigation_guidance() -> void:
    if map_destination_room < 0 or map_open or camera_mode or inventory_open or in_locker or watch_open:
        return
    var route := _find_room_path(room, map_destination_room)
    if route.size() < 2:
        return
    var next_room := route[1]
    var door_x := _player_route_door_x(room, next_room)
    if door_x < 0.0:
        return
    var pulse := 0.55 + 0.45 * absf(sin(ambience_clock * 4.0))
    var arrow_y := 105.0 + sin(ambience_clock * 4.0) * 2.0
    var arrow_color := Color("#e7c77f", pulse)
    draw_line(Vector2(door_x, 119), Vector2(door_x, 91), arrow_color, 2)
    draw_line(Vector2(door_x, 91), Vector2(door_x - 5, 98), arrow_color, 2)
    draw_line(Vector2(door_x, 91), Vector2(door_x + 5, 98), arrow_color, 2)
    draw_rect(Rect2(door_x - 25, 122, 50, 12), Color("#101817", 0.88))
    draw_rect(Rect2(door_x - 25, 122, 50, 12), Color("#b99b68", 0.7), false, 1)
    _pixel_text("E · ВЫХОД", int(door_x - 22), 131, Color("#f0dfbd"))
    draw_rect(Rect2(8, 151, 190, 15), Color("#07100f", 0.76))
    _pixel_text("ДАЛЕЕ: " + ROOM_NAMES[next_room], 14, 162, Color("#e2c58f"))

func _camera_room_for_channel(channel: int) -> int:
    # Fifteen fixed CCTV feeds cover company interiors and rooftop; the public park is excluded.
    var feeds := [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    return feeds[clampi(channel - 1, 0, feeds.size() - 1)]

func _unhandled_input(event: InputEvent) -> void:
    var pointer_position := Vector2.ZERO
    if event is InputEventScreenTouch or event is InputEventMouseButton:
        pointer_position = event.position * 0.5
    var direct_interact: bool = event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_E, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]
    if intro_active or story_active or finale_active or newspaper_ending_active or boris_call_stage == 2:
        # Cinematic scenes and recorded dialogue play to completion; all input is ignored.
        get_viewport().set_input_as_handled()
        return
    if inventory_open and event is InputEventScreenTouch and event.pressed:
        _handle_inventory_pointer(pointer_position)
        get_viewport().set_input_as_handled()
        return
    if inventory_open and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
        _handle_inventory_pointer(pointer_position)
        get_viewport().set_input_as_handled()
        return
    if inventory_open and event is InputEventKey and event.pressed and not event.echo:
        if event.keycode == KEY_LEFT or event.keycode == KEY_PAGEUP:
            inventory_page = posmod(inventory_page - 1, 5)
            _play_sound("camera_switch.wav")
            get_viewport().set_input_as_handled()
            return
        if event.keycode == KEY_RIGHT or event.keycode == KEY_PAGEDOWN:
            inventory_page = posmod(inventory_page + 1, 5)
            _play_sound("camera_switch.wav")
            get_viewport().set_input_as_handled()
            return
        if inventory_page == 4 and event.keycode in [KEY_UP, KEY_DOWN] and not readable_notes.is_empty():
            selected_note_index = clampi(selected_note_index + (-1 if event.keycode == KEY_UP else 1), 0, readable_notes.size() - 1)
            _play_sound("paper_rustle.wav")
            get_viewport().set_input_as_handled()
            return
        if event.keycode == KEY_TAB or event.keycode == KEY_ESCAPE:
            inventory_open = false
            get_viewport().set_input_as_handled()
            return
    if map_open and event is InputEventScreenTouch and event.pressed:
        var picked_room := _map_room_at(pointer_position)
        if picked_room >= 0:
            _travel_from_map(picked_room)
            get_viewport().set_input_as_handled()
            return
    if map_open and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
        var picked_room := _map_room_at(pointer_position)
        if picked_room >= 0:
            _travel_from_map(picked_room)
            get_viewport().set_input_as_handled()
            return
    if camera_mode and event is InputEventScreenTouch and event.pressed:
        var logical_size := Vector2(W, H)
        if pointer_position.y <= 36.0:
            var segment_width := logical_size.x / 15.0
            camera_channel = clampi(int(pointer_position.x / segment_width) + 1, 1, 15)
        else:
            camera_channel = clampi(camera_channel + (1 if pointer_position.x >= logical_size.x * 0.5 else -1), 1, 15)
        _play_sound("camera.wav")
        get_viewport().set_input_as_handled()
        return
    if event is InputEventKey and event.pressed and not event.echo:
        if camera_mode and (event.keycode == KEY_LEFT or event.keycode == KEY_RIGHT or event.keycode == KEY_PAGEUP or event.keycode == KEY_PAGEDOWN):
            var step := -1 if event.keycode == KEY_LEFT or event.keycode == KEY_PAGEUP else 1
            camera_channel = clampi(camera_channel + step, 1, 15)
            _play_sound("camera.wav")
            get_viewport().set_input_as_handled()
            return
        if camera_mode and event.keycode == KEY_0:
            camera_channel = 10
            _play_sound("camera.wav")
            get_viewport().set_input_as_handled()
            return
        if event.keycode == KEY_F and started:
            _toggle_flashlight()
            get_viewport().set_input_as_handled()
            return
        if event.keycode == KEY_M and started:
            _toggle_tablet_map()
            get_viewport().set_input_as_handled()
            return
        if event.keycode == KEY_TAB and started:
            inventory_open = not inventory_open
            get_viewport().set_input_as_handled()
            return
        if event.keycode == KEY_C and started:
            _toggle_tablet_camera()
            get_viewport().set_input_as_handled()
            return
        if event.keycode == KEY_Q and started and not intro_active and not story_active:
            _toggle_wristwatch()
            get_viewport().set_input_as_handled()
            return
        if event.keycode >= KEY_1 and event.keycode <= KEY_9 and camera_mode:
            camera_channel = clampi(event.keycode - KEY_0, 1, 15)
            get_viewport().set_input_as_handled()
            return
    if intro_active or story_active or boris_call_stage == 2:
        get_viewport().set_input_as_handled()
        return
    elif (direct_interact or event.is_action_pressed("interact")) and started and (dead or won):
        _restart_or_next()
        get_viewport().set_input_as_handled()
    elif event.is_action_pressed("ui_cancel") and started:
        paused = not paused
        get_viewport().set_input_as_handled()
    elif (direct_interact or event.is_action_pressed("interact")) and paused and started:
        paused = false
        get_viewport().set_input_as_handled()
    elif (direct_interact or event.is_action_pressed("ui_accept")) and not started:
        _start_game()
        get_viewport().set_input_as_handled()

func _toggle_wristwatch() -> void:
    if boris_call_stage == 1:
        boris_call_stage = 2
        boris_call_index = 0
        boris_line_clock = 0.0
        if not boris_call_lines.is_empty():
            boris_line_duration = clampf(3.2 + boris_call_lines[0].length() / 18.0, 4.0, 9.0)
            _play_dialogue_voice("БОРИС")
        watch_open = true
        _play_sound("camera_switch.wav")
        queue_redraw()
    elif boris_call_stage == 2:
        watch_open = true
    else:
        watch_open = not watch_open

func _start_boris_call(call_night: int, is_midcall: bool) -> void:
    if call_night < 1 or call_night > 6 or boris_call_stage != 0:
        return
    boris_call_night = call_night
    boris_call_index = 0
    boris_line_clock = 0.0
    boris_call_lines.clear()
    match call_night:
        1:
            boris_call_lines = ["Иван? Это Борис. Слышишь меня? Хорошо. Фонарик и планшет лежат в нижнем шкафчике офиса. Забери их, прежде чем начнёшь обход.", "Сегодня маскоты не должны двигаться. Просто запомни план здания и не трать питание зря. Если услышишь щелчок из коридора — не беги проверять. Сначала посмотри на камеры."]
        2:
            boris_call_lines = ["Это снова Борис. Бублик иногда покидает своё место после полуночи. Смотри камеры ресепшена и коридора, но не держи планшет включённым постоянно.", "Если увидишь его рядом, не пытайся пройти мимо вплотную. Отступи, закрой проход и пережди. И ещё... в архиве есть папки, которых официально не существует."]
        3:
            boris_call_lines = ["Иван, сегодня проверь туалет и медпункт. Если найдёшь чужой пропуск — не оставляй его на виду.", "Мисс Мурр реагирует на шум. Не топай без причины и не стой долго у шкафчиков. Я должен был рассказать тебе это раньше."]
        4:
            boris_call_lines = ["Слушай внимательно. Питание будет проседать, а Пинг может добраться до генераторной. Проверь канистры в мастерской и держи генератор в рабочем состоянии.", "Если камеры на секунду покажут пустую комнату, не считай её безопасной. Иногда изображение отстаёт от настоящего времени."]
        5:
            boris_call_lines = ["Сегодня опаснее парк и крыша. Мадам Сальдо меняет маршрут, когда слышит шаги. Не используй один и тот же путь дважды.", "Я видел старый костюм H-01 в складе. Не надевай его без крайней необходимости. Если придётся войти, слушай двойной щелчок каждого фиксатора и не делай резких движений. Иван... я не смог вытащить остальных работников тогда."]
        6:
            boris_call_lines = ["Последняя смена. Хоппер уже не просто ходит по зданию — он следит за тем, что ты смотришь. Если увидишь его на камере, не переключайся.", "Я должен признаться: я знал, что тебя позовут сюда. В архиве ищи исходный журнал. После этой ночи у компании не останется возможности всё скрыть."]
    if is_midcall:
        match call_night:
            1: boris_call_lines = ["Ещё кое-что. Не верь старым часам на стене. Они остановились задолго до твоего прихода. Смотри только на свои электронные часы."]
            2: boris_call_lines = ["Я слышал три удара из закрытого архива. Если услышишь их сам — не открывай дверь сразу. Подожди, пока шаги уйдут."]
            3: boris_call_lines = ["Нашёл запись о человеке, которого уволили до того, как он вышел на смену. Его пропуск всё ещё открывает служебные двери. Это не ошибка."]
            4: boris_call_lines = ["Иван, если увидишь медведя на улице, не думай, что это маскот. В здании в это время все костюмы должны быть заперты."]
            5: boris_call_lines = ["Я проверил старую накладную. H-01 отправили в склад уже после официального списания. Подпись получателя похожа на мою."]
            6: boris_call_lines = ["Если доберёшься до комнаты старого диспетчера, включи запись до того, как Хоппер заметит тебя. Там мой настоящий голос."]
    boris_call_stage = 1
    boris_line_clock = 0.0
    watch_open = false
    boris_ring_clock = 0.0
    _play_sound("camera_switch.wav")
    _say("ВХОДЯЩИЙ ЗВОНОК: БОРИС. НАЖМИТЕ Q ИЛИ ⌚, ЧТОБЫ ОТВЕТИТЬ.", 5.0)
    queue_redraw()

func _advance_boris_call() -> void:
    if boris_call_stage != 2:
        return
    boris_call_index += 1
    boris_line_clock = 0.0
    if boris_call_index >= boris_call_lines.size():
        boris_call_stage = 0
        watch_open = false
        _say("ЗВОНОК ЗАВЕРШЁН.", 2.0)
        _play_sound("camera_switch.wav")
        queue_redraw()
        return
    _play_sound("ui_select.wav")
    if boris_call_index < boris_call_lines.size():
        _play_dialogue_voice("БОРИС")
        boris_line_duration = clampf(3.2 + boris_call_lines[boris_call_index].length() / 18.0, 4.0, 9.0)
    queue_redraw()

func _draw_boris_call_overlay() -> void:
    if boris_call_stage == 0:
        return
    if boris_call_stage == 1:
        var pulse := 0.72 + 0.28 * absf(sin(ambience_clock * 5.0))
        draw_rect(Rect2(54, 78, 212, 38), Color("#080d10", 0.97))
        draw_rect(Rect2(54, 78, 212, 38), Color("#b58c62", pulse), false, 1.0)
        _pixel_text("ВХОДЯЩИЙ ЗВОНОК", 100, 91, Color("#e6d9bd"))
        _pixel_text("БОРИС  •  Q / ⌚ ОТВЕТИТЬ", 75, 105, Color("#d5a77e"))
    elif boris_call_stage == 2 and not boris_call_lines.is_empty():
        draw_rect(Rect2(18, 106, 284, 70), Color("#070d10", 0.98))
        draw_rect(Rect2(18, 106, 284, 70), Color("#8d9b91"), false, 1.0)
        _draw_dialogue_portrait("БОРИС", 23, 117)
        _pixel_text("СОЕДИНЕНИЕ  //  БОРИС  //  НОЧЬ %d" % boris_call_night, 60, 122, Color("#a8c4ad"))
        _pixel_text(boris_call_lines[boris_call_index], 60, 153, Color("#e1dac9"), 218.0, 3)
        _pixel_text("СООБЩЕНИЕ %d/%d" % [boris_call_index + 1, boris_call_lines.size()], 137, 170, Color("#c59b78"))

func _set_player_action(action: String, duration: float, next_action: String = "") -> void:
    player_action_override = action
    player_action_timer = maxf(0.05, duration)
    player_action_next = next_action
    if action == "interact":
        _trigger_room_prop_action()
        if world_prop_action == "open":
            player_action_override = "door_open"
        elif world_prop_action == "close":
            player_action_override = "door_close"
        elif world_prop_action == "pickup":
            player_action_override = "item_pickup"
        elif world_active_item == "springlock_tool" or world_active_item == "toolbox" or world_active_item == "fuse":
            player_action_override = "use_tool"
        elif world_active_item_action == "inspect":
            player_action_override = "investigate"

func _tick_player_action(delta: float) -> void:
    if world_prop_action_timer > 0.0:
        world_prop_action_timer = maxf(0.0, world_prop_action_timer - delta)
        world_active_item_timer = maxf(0.0, world_active_item_timer - delta)
        if world_prop_action_timer <= 0.0:
            world_prop_action_target = ""
            world_prop_action = "idle"
            world_active_item = ""
    if player_action_timer <= 0.0:
        return
    player_action_timer = maxf(0.0, player_action_timer - delta)
    if player_action_timer <= 0.0:
        if not player_action_next.is_empty():
            player_action_override = player_action_next
            player_action_next = ""
            player_action_timer = 0.34
            _play_sound("door_latch_lock.wav")
        else:
            player_action_override = ""

func _tick_mascot_audio(delta: float) -> void:
    var names := ["bublik", "miss_murr", "madam_saldo", "ping", "hopper"]
    for i in range(5):
        mascot_sound_cooldowns[i] = maxf(0.0, mascot_sound_cooldowns[i] - delta)
        if night < _mascot_unlock_night(i) or camera_mode:
            continue
        var same_room := enemy_room[i] == room
        var behind_door := not same_room and _room_neighbors(room).has(enemy_room[i])
        if not same_room and not behind_door:
            continue
        var distance := Vector2(enemy_x[i] - player_x, (enemy_y[i] - player_y) * 1.15).length()
        if same_room and distance > 180.0:
            continue
        var sound_kind := ""
        var cooldown := 9.0
        if enemy_state[i] == MASCOT_CHASE:
            sound_kind = "chase"
            cooldown = 3.8
        elif enemy_state[i] == MASCOT_SEARCH:
            sound_kind = "search"
            cooldown = 4.8
        elif enemy_state[i] == MASCOT_INVESTIGATE:
            sound_kind = "alert"
            cooldown = 6.2
        elif enemy_stun_timer[i] > 0.0 or enemy_walking[i]:
            sound_kind = "servo"
            cooldown = 5.0
        elif behind_door or distance < 145.0:
            sound_kind = "idle"
            cooldown = 11.0 if same_room else 13.5
        if not sound_kind.is_empty() and mascot_sound_cooldowns[i] <= 0.0:
            var sound_position := Vector2(enemy_x[i], enemy_y[i])
            mascot_voice_players[i].volume_db = -15.0 if behind_door else (-13.0 if in_locker else -8.0)
            if behind_door:
                var doorway_x := _mascot_exit_x(room, enemy_room[i])
                sound_position = Vector2(doorway_x if doorway_x >= 0.0 else (18.0 if enemy_x[i] < 160.0 else 302.0), player_y)
            _play_positioned_sound("mascot_" + names[i] + "_" + sound_kind + ".wav",
                sound_position, mascot_voice_players[i])
            if sound_kind == "servo":
                _play_sound("servo_motor_short.wav")
            mascot_sound_cooldowns[i] = cooldown

func _play_dialogue_voice(speaker: String) -> void:
    var voice := ""
    if speaker.contains("БОРИС"):
        voice = "voice_boris.wav"
    elif speaker.contains("АСЯ"):
        voice = "voice_asya.wav"
    elif speaker.contains("ИВАН"):
        voice = "voice_ivan.wav"
    elif speaker.contains("ХОЗЯЙКА"):
        voice = "voice_cafe_owner.wav"
    elif speaker.contains("АРКАДИЙ"):
        voice = "voice_arkady.wav"
    elif speaker.contains("НЕИЗВЕСТНЫЙ ГОЛОС"):
        voice = "whisper.wav"
    if not voice.is_empty():
        _play_sound("dialogue_tick.wav")
        _play_sound(voice)

func _draw_dialogue_portrait(speaker: String, x: float, y: float) -> void:
    var frames: Array = []
    if speaker.contains("БОРИС") and human_animation_textures.size() > 1:
        frames = human_animation_textures[1].get("talk", [])
    elif speaker.contains("АСЯ") and human_animation_textures.size() > 0:
        frames = human_animation_textures[0].get("talk", [])
    elif speaker.contains("ХОЗЯЙКА") and human_animation_textures.size() > 2:
        frames = human_animation_textures[2].get("talk", [])
    elif speaker.contains("АРКАДИЙ") and human_animation_textures.size() > 3:
        frames = human_animation_textures[3].get("talk", [])
    elif speaker.contains("ИВАН"):
        frames = player_animation_textures.get("talk", [])
    if frames.size() != 24:
        return
    var frame_index := int(floor(ambience_clock * 12.0)) % 24
    var portrait := _load_animation_texture(str(frames[frame_index].get("side_path", "")))
    if portrait is Texture2D:
        draw_rect(Rect2(x - 1, y - 1, 31, 47), Color("#080d10", 0.96))
        draw_texture_rect(portrait, Rect2(x, y, 29, 45), false)

func _process(delta: float) -> void:
    # Release held mobile directions whenever gameplay input is unavailable.
    # This prevents a finger leaving a button or opening a modal from trapping movement.
    if not started or paused or dead or won or intro_active or story_active or map_open or gallery_open or camera_mode or in_locker or watch_open or inventory_open:
        touch_left_held = false
        touch_right_held = false
        touch_run_held = false
        player_is_running = false
        depth_up_held = false
        depth_down_held = false
    ambience_clock += delta
    _tick_player_action(delta)
    if boris_call_stage == 1:
        boris_ring_clock += delta
        if boris_ring_clock >= 1.65:
            boris_ring_clock = 0.0
            _play_sound("camera_switch.wav")
    elif boris_call_stage == 2:
        boris_line_clock += delta
        if boris_line_clock >= boris_line_duration:
            boris_line_clock = 0.0
            _advance_boris_call()
    flicker = 0.92 + 0.08 * sin(ambience_clock * 3.1)
    if started and not paused and not dead and not won and not camera_mode and room in [3, 4, 8, 10, 14, 16, 18, 21]:
        ambience_event_clock += delta
        if ambience_event_clock >= 10.0 + float((room * 7) % 6):
            ambience_event_clock = 0.0
            if room == 3:
                _play_sound("restroom_drip.wav")
            elif room == 8:
                _play_sound("crt_tone.wav")
            elif room == 14:
                _play_sound("radio_static.wav")
            elif room == 4:
                _play_sound("steps.wav")
            elif room == 16:
                _play_sound("car_passby.wav")
                _play_sound("tire_roll.wav")
            elif room == 18:
                _play_sound("paper_rustle.wav")
            elif room == 21:
                _play_sound("door_hinge_creak.wav")
            else:
                _play_sound("door_rattle.wav")
    if started and not paused and not dead and not won and not intro_active and not story_active:
        body_audio_clock += delta
        if body_audio_clock >= 6.5:
            body_audio_clock = 0.0
            if psyche < 28.0:
                _play_sound("heartbeat.wav")
            elif fatigue > 84.0:
                _play_sound("player_breath.wav")
            elif power < 18.0:
                _play_sound("power_low.wav")
    for touch_button in touch_controls:
        var is_interact := touch_button == touch_interact_button
        var modal_needs_interact := paused or dead or (won and not newspaper_ending_active) or boris_call_stage == 1
        var cinematic_input_locked := intro_active or story_active or finale_active or newspaper_ending_active or boris_call_stage == 2
        touch_button.visible = started and not cinematic_input_locked and not map_open and not gallery_open and not inventory_open and ((is_interact and modal_needs_interact) or (not modal_needs_interact and not paused and not dead and not won))
    if jumpscare_time > 0.0:
        jumpscare_time = maxf(0.0, jumpscare_time - delta)
    if finale_active:
        finale_clock += delta
    if story_active:
        story_line_clock += delta
        if story_line_clock >= story_line_duration:
            _advance_story()
    if intro_active:
        intro_clock += delta
        intro_fade = maxf(0.0, intro_fade - delta * 0.75)
        var phase_lengths := [9.0, 13.0, 8.0, 22.0, 9.0]
        if intro_phase < phase_lengths.size() and intro_clock >= phase_lengths[intro_phase]:
            _advance_intro()
    if message_time > 0.0:
        message_time -= delta
        if message_time <= 0.0:
            message_label.text = ""
    if started and not intro_active and not story_active and not paused and not dead and not won and night_clock >= 0.0:
        _tick_game(delta)
    _update_labels()
    queue_redraw()

func _tick_game(delta: float) -> void:
    if sleep_transition_timer > 0.0:
        sleep_transition_timer = maxf(0.0, sleep_transition_timer - delta)
        if sleep_transition_timer <= 0.0:
            day_mode = false
            commute_active = true
            commute_scare_stage = 0
            commute_scare_flash = 0.0
            commute_pause_timer = 0.0
            room = 16
            player_x = 18.0
            player_y = 143.0
            _set_room_ambience()
            _set_music("night_theme")
            _say("НОЧЬ. ИВАН ИДЁТ К КОМПАНИИ. УЛИЦЫ ПОЧТИ ПУСТЫ.", 4.0)
            _save_progress()
        return
    if day_mode:
        _tick_day_world(delta)
        return
    if commute_active:
        _tick_commute_world(delta)
        return
    if room == 20:
        _tick_springlock(delta)
    var axis: float = (1.0 if touch_right_held else 0.0) - (1.0 if touch_left_held else 0.0)
    if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
        axis = -1.0
    elif Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
        axis = 1.0
    var depth_axis: float = (-1.0 if depth_up_held else 0.0) + (1.0 if depth_down_held else 0.0)
    if Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_W):
        depth_axis = -1.0
    elif Input.is_key_pressed(KEY_DOWN) or Input.is_key_pressed(KEY_S):
        depth_axis = 1.0
    # Four-way movement supports real front/back/side sprite orientation.
    var movement_locked := camera_mode or in_locker or watch_open or map_open or inventory_open
    player_move_axis = 0.0 if movement_locked else axis
    player_depth_axis = 0.0 if movement_locked else depth_axis
    if not movement_locked:
        var fatigue_speed_factor := 0.68 if fatigue >= 85.0 else 0.82 if fatigue >= 65.0 else 1.0
        var moving_input := absf(player_move_axis) > 0.01 or absf(player_depth_axis) > 0.01
        player_is_running = (touch_run_held or Input.is_key_pressed(KEY_SHIFT)) and moving_input and fatigue < 96.0
        var actual_move_speed := move_speed * fatigue_speed_factor * (1.55 if player_is_running else 1.0)
        player_x = clampf(player_x + player_move_axis * actual_move_speed * delta, 13.0, 307.0)
        player_y = clampf(player_y + player_depth_axis * actual_move_speed * 0.62 * delta, 105.0, 143.0)
        if absf(player_move_axis) > 0.01:
            facing = 1 if player_move_axis > 0.0 else -1
            depth_facing = 0
        elif absf(player_depth_axis) > 0.01:
            depth_facing = -1 if player_depth_axis < 0.0 else 1
    if Input.is_action_just_pressed("interact"):
        _interact()
    if Input.is_action_just_pressed("flashlight"):
        _toggle_flashlight()
    if Input.is_action_just_pressed("ui_cancel"):
        paused = not paused
    if Input.is_action_just_pressed("ui_accept"):
        _toggle_tablet_camera()
    if room == 0:
        if left_shutter and right_shutter:
            power -= delta * 0.18
        elif left_shutter or right_shutter:
            power -= delta * 0.11
    power -= delta * (0.012 + (0.009 if flashlight else 0.0) + (0.008 if camera_mode else 0.0))
    if generator_on and fuel > 0.0:
        fuel = maxf(0.0, fuel - delta)
        power = minf(100.0, power + delta * 0.055)
        if fuel <= 0.0:
            generator_on = false
            _say("ГЕНЕРАТОР ОСТАНОВИЛСЯ.", 3.0)
    power = clampf(power, 0.0, 100.0)
    var is_moving := absf(player_move_axis) > 0.01 or absf(player_depth_axis) > 0.01
    if audio_listener != null:
        audio_listener.position = Vector2(player_x, player_y)
    if is_moving and not movement_locked:
        player_step_clock += delta
        var step_interval := 0.31 if player_is_running else (0.49 if fatigue < 65.0 else 0.57)
        if player_step_clock >= step_interval:
            player_step_clock = 0.0
            _play_positioned_sound(_player_footstep_file(), Vector2(player_x, player_y), player_step_player)
            player_noise_timer = 1.05 if player_is_running else 0.82
            player_noise_strength = 0.88 if player_is_running else 0.48
    else:
        player_step_clock = 0.0
    fatigue = clampf(fatigue + delta * (0.075 + (0.045 if is_moving else 0.0) + (0.16 if player_is_running else 0.0)), 0.0, 100.0)
    var psyche_drain := 0.012
    if power < 25.0: psyche_drain += 0.045
    if room == 14: psyche_drain += 0.055
    if room == 4 and night_clock < 90.0: psyche_drain -= 0.006
    player_noise_timer = maxf(0.0, player_noise_timer - delta)
    if player_noise_timer <= 0.0:
        player_noise_strength = 0.0
    for enemy_index in range(5):
        if night >= _mascot_unlock_night(enemy_index) and enemy_room[enemy_index] == room and not in_locker and not camera_mode:
            var enemy_distance := Vector2(enemy_x[enemy_index] - player_x, (enemy_y[enemy_index] - player_y) * 1.15).length()
            if enemy_distance < 105.0:
                psyche_drain += (105.0 - enemy_distance) * 0.0009
    if in_locker: psyche_drain = maxf(0.0, psyche_drain - 0.018)
    psyche = clampf(psyche - delta * psyche_drain, 0.0, 100.0)
    night_clock += delta
    if night_clock >= 185.0 and not boris_midcall_sent and boris_call_stage == 0:
        boris_midcall_sent = true
        _start_boris_call(night, true)
    _tick_office_cleanup(delta)
    _update_enemies(delta)
    _tick_mascot_audio(delta)
    if power <= 0.0:
        threat += delta * 0.06
        if threat > 9.0:
            _die(4)
    if night_clock >= NIGHT_LENGTH:
        _finish_night()

func _hopper_is_observed() -> bool:
    # CCTV observation is independent of Ivan's current room: watching Hopper
    # on any powered camera freezes him, even while the player is elsewhere.
    if night < _mascot_unlock_night(4):
        return false
    if camera_mode:
        return power > 0.5 and _camera_room_for_channel(camera_channel) == enemy_room[4]
    if enemy_room[4] != room or in_locker:
        return false
    var dx := enemy_x[4] - player_x
    var in_front := (dx >= 0.0 and facing > 0) or (dx <= 0.0 and facing < 0)
    return in_front and absf(dx) < 126.0

func _mascot_route_waypoints(index: int) -> Array[int]:
    # The five authored routes deliberately cross different wings of the sixteen-room facility.
    match index:
        0: # Bublik: reception, cafeteria, lockers, archive, loading and the office.
            return [1, 6, 9, 10, 7, 12, 10, 9, 6, 1, 0]
        1: # Miss Murr: workshop, restroom, infirmary, storage, tunnel and staff rooms.
            return [2, 1, 3, 11, 13, 14, 12, 7, 10, 9, 6, 1]
        2: # Madam Saldo: public park, reception, security, warehouse, roof and service routes.
            return [4, 1, 6, 8, 13, 12, 14, 15, 14, 5, 2, 1]
        3: # Ping: generator sabotage loop through tunnel, storage, infirmary and cafeteria.
            return [5, 14, 13, 11, 10, 9, 6, 1, 2, 5]
        4: # Hopper: archive, loading, tunnel, roof, security, reception and office.
            return [1, 7, 12, 14, 15, 14, 13, 8, 6, 1, 0]
    return [1]

func _mascot_next_hop(index: int, from_room: int, goal_room: int) -> int:
    if index < 0 or from_room == goal_room:
        return from_room
    var queue: Array[int] = [from_room]
    var previous: Dictionary = {from_room: -1}
    var head := 0
    while head < queue.size():
        var current: int = queue[head]
        head += 1
        for neighbor in _room_neighbors(current):
            if previous.has(neighbor):
                continue
            previous[neighbor] = current
            queue.append(neighbor)
    if not previous.has(goal_room):
        return -1
    var hop := goal_room
    while int(previous[hop]) != from_room and int(previous[hop]) >= 0:
        hop = int(previous[hop])
    return hop

func _mascot_exit_x(from_room: int, to_room: int) -> float:
    if not _room_neighbors(from_room).has(to_room):
        return -1.0
    var doors: Dictionary = {
        0: {1: 104.0},
        1: {0: 32.0, 6: 75.0, 7: 110.0, 3: 160.0, 9: 195.0, 4: 235.0, 2: 285.0},
        2: {1: 30.0, 5: 280.0},
        3: {1: 30.0, 11: 285.0},
        4: {1: 30.0},
        5: {2: 30.0, 14: 280.0},
        6: {1: 30.0, 7: 90.0, 8: 270.0, 9: 180.0},
        7: {6: 30.0, 10: 270.0, 12: 180.0},
        8: {6: 30.0, 9: 270.0, 13: 180.0},
        9: {6: 30.0, 10: 90.0, 11: 270.0},
        10: {7: 30.0, 9: 90.0, 11: 180.0, 12: 270.0},
        11: {3: 30.0, 9: 90.0, 10: 180.0, 13: 270.0},
        12: {7: 30.0, 10: 90.0, 13: 180.0, 14: 270.0},
        13: {8: 30.0, 11: 90.0, 12: 180.0, 14: 270.0},
        14: {5: 30.0, 12: 90.0, 13: 180.0, 15: 270.0},
        15: {14: 30.0}
    }
    var exits: Dictionary = doors.get(from_room, {})
    return float(exits.get(to_room, -1.0))

func _mascot_entry_x(into_room: int, from_room: int) -> float:
    var reciprocal_exit := _mascot_exit_x(into_room, from_room)
    if reciprocal_exit >= 0.0:
        if reciprocal_exit <= 60.0:
            return 290.0
        if reciprocal_exit >= 260.0:
            return 30.0
    # Some authored player passages are one-way. Still enter at a room edge,
    # opposite the doorway just crossed; never materialize in the room centre.
    var source_exit := _mascot_exit_x(from_room, into_room)
    if source_exit < 0.0:
        return 30.0
    return 290.0 if source_exit < 160.0 else 30.0

func _mascot_unlock_night(index: int) -> int:
    # First night is deliberately silent. Each mascot joins on its own story beat.
    return [2, 3, 5, 4, 6][clampi(index, 0, 4)]

func _reset_mascot_ai() -> void:
    enemy_state = [MASCOT_PATROL, MASCOT_PATROL, MASCOT_PATROL, MASCOT_PATROL, MASCOT_PATROL]
    enemy_waypoint_index = [0, 0, 0, 0, 0]
    enemy_next_room = [-1, -1, -1, -1, -1]
    enemy_goal_room = [-1, -1, -1, -1, -1]
    enemy_transition_timer = [0.0, 0.0, 0.0, 0.0, 0.0]
    enemy_suspicion = [0.0, 0.0, 0.0, 0.0, 0.0]
    enemy_last_known_room = [-1, -1, -1, -1, -1]
    enemy_last_known_x = [160.0, 160.0, 160.0, 160.0, 160.0]
    enemy_last_known_y = [130.0, 130.0, 130.0, 130.0, 130.0]
    enemy_lost_sight = [0.0, 0.0, 0.0, 0.0, 0.0]
    enemy_search_timer = [0.0, 0.0, 0.0, 0.0, 0.0]
    enemy_search_clock = [0.0, 0.0, 0.0, 0.0, 0.0]
    enemy_locker_search = [0.0, 0.0, 0.0, 0.0, 0.0]
    enemy_stun_timer = [0.0, 0.0, 0.0, 0.0, 0.0]
    enemy_seen_this_tick = [false, false, false, false, false]
    enemy_heard_this_tick = [false, false, false, false, false]
    enemy_walking = [false, false, false, false, false]
    player_noise_timer = 0.0
    player_noise_strength = 0.0

func _update_mascot_perception(index: int, delta: float) -> void:
    enemy_seen_this_tick[index] = false
    enemy_heard_this_tick[index] = false
    if enemy_stun_timer[index] > 0.0:
        enemy_stun_timer[index] = maxf(0.0, enemy_stun_timer[index] - delta)
        return

    var same_room := enemy_room[index] == room
    var distance := Vector2(enemy_x[index] - player_x, (enemy_y[index] - player_y) * 1.15).length()
    var sees_player := false
    var hears_player := false
    if same_room and not in_locker:
        var dx := enemy_x[index] - player_x
        var player_faces_mascot := (dx >= 0.0 and facing > 0) or (dx <= 0.0 and facing < 0)
        var vision_radii := [66.0, 58.0, 62.0, 68.0, 102.0]
        var vision_radius: float = vision_radii[index]
        sees_player = distance < vision_radius and (player_faces_mascot or flashlight)
        if index == 1 and flashlight and distance < 62.0:
            enemy_stun_timer[index] = 2.2
            enemy_suspicion[index] = 0.0
            enemy_state[index] = MASCOT_PATROL
            enemy_goal_room[index] = -1
            _play_sound("flashlight_click.wav")
            _say("МИСС МУРР ОТСТУПИЛА ОТ СВЕТА. НЕ ТЕРЯЙТЕ ВРЕМЯ.", 2.5)
            return
        var hearing_radii := [122.0, 88.0, 138.0, 108.0, 116.0]
        var is_moving := absf(player_move_axis) > 0.01 or absf(player_depth_axis) > 0.01
        hears_player = (is_moving or player_noise_timer > 0.0) and distance < float(hearing_radii[index])
        if sees_player:
            enemy_last_known_room[index] = room
            enemy_last_known_x[index] = player_x
            enemy_last_known_y[index] = player_y
        elif hears_player:
            # Hearing gives a rough direction, not a perfect live GPS position.
            enemy_last_known_room[index] = room
            enemy_last_known_x[index] = clampf(player_x + sin(ambience_clock * 2.1 + float(index)) * 18.0, 20.0, 300.0)
            enemy_last_known_y[index] = clampf(player_y + cos(ambience_clock * 1.6 + float(index)) * 8.0, 104.0, 148.0)
    elif not in_locker and player_noise_timer > 0.25 and player_noise_strength > 0.72 and _room_neighbors(enemy_room[index]).has(room):
        # A loud sound reveals the room, not Ivan's exact position.
        hears_player = true
        enemy_last_known_room[index] = room
        enemy_last_known_x[index] = _mascot_entry_x(room, enemy_room[index])
        enemy_last_known_y[index] = 132.0

    enemy_seen_this_tick[index] = sees_player
    enemy_heard_this_tick[index] = hears_player
    if sees_player:
        enemy_suspicion[index] = minf(1.0, enemy_suspicion[index] + delta * (1.15 if index != 4 else 1.35))
        enemy_lost_sight[index] = 0.0
    elif hears_player:
        var hearing_gain: float = [0.48, 0.35, 0.58, 0.62, 0.42][index]
        enemy_suspicion[index] = minf(1.0, enemy_suspicion[index] + delta * hearing_gain)
    else:
        enemy_suspicion[index] = maxf(0.0, enemy_suspicion[index] - delta * 0.12)
        if enemy_state[index] == MASCOT_CHASE:
            enemy_lost_sight[index] += delta

func _update_mascot_state(index: int, delta: float) -> void:
    if enemy_seen_this_tick[index]:
        if enemy_suspicion[index] >= 0.48:
            enemy_state[index] = MASCOT_CHASE
        else:
            enemy_state[index] = MASCOT_INVESTIGATE
    elif enemy_heard_this_tick[index]:
        if enemy_state[index] != MASCOT_CHASE:
            enemy_state[index] = MASCOT_INVESTIGATE

    if enemy_state[index] == MASCOT_CHASE and enemy_lost_sight[index] >= 1.35:
        # First travel to the last known room; only begin the search timer on arrival.
        enemy_state[index] = MASCOT_INVESTIGATE
        enemy_search_timer[index] = 0.0
        enemy_search_clock[index] = 0.0
    elif enemy_state[index] == MASCOT_INVESTIGATE and enemy_room[index] == enemy_last_known_room[index]:
        var near_last_position := Vector2(enemy_x[index] - enemy_last_known_x[index], enemy_y[index] - enemy_last_known_y[index]).length()
        if near_last_position < 9.0:
            enemy_state[index] = MASCOT_SEARCH
            enemy_search_timer[index] = [4.8, 5.2, 4.4, 5.0, 6.0][index]
            enemy_search_clock[index] = 0.0
    elif enemy_state[index] == MASCOT_SEARCH:
        enemy_search_timer[index] = maxf(0.0, enemy_search_timer[index] - delta)
        if enemy_search_timer[index] <= 0.0:
            enemy_state[index] = MASCOT_RETURN
            enemy_goal_room[index] = -1
    elif enemy_state[index] == MASCOT_RETURN:
        var route := _mascot_route_waypoints(index)
        var route_goal := route[enemy_waypoint_index[index] % route.size()]
        if enemy_room[index] == route_goal:
            enemy_state[index] = MASCOT_PATROL
            enemy_suspicion[index] = 0.0
            enemy_lost_sight[index] = 0.0
            enemy_goal_room[index] = -1

func _advance_mascot_room(index: int, delta: float) -> void:
    if enemy_transition_timer[index] > 0.0:
        enemy_transition_timer[index] = maxf(0.0, enemy_transition_timer[index] - delta)
        if enemy_transition_timer[index] <= 0.0:
            _play_positioned_sound("door_latch_lock.wav", Vector2(enemy_x[index], enemy_y[index]), mascot_door_players[index])
        return

    var route := _mascot_route_waypoints(index)
    var target_room := route[enemy_waypoint_index[index] % route.size()]
    if enemy_state[index] == MASCOT_INVESTIGATE or enemy_state[index] == MASCOT_SEARCH or enemy_state[index] == MASCOT_CHASE:
        target_room = enemy_last_known_room[index]
    elif enemy_state[index] == MASCOT_RETURN:
        target_room = route[enemy_waypoint_index[index] % route.size()]

    if target_room < 0:
        enemy_state[index] = MASCOT_RETURN
        target_room = route[enemy_waypoint_index[index] % route.size()]

    if enemy_room[index] == target_room:
        if enemy_state[index] == MASCOT_INVESTIGATE:
            enemy_walking[index] = true
            enemy_x[index] = move_toward(enemy_x[index], enemy_last_known_x[index], (22.0 + float(index) * 1.5) * delta)
            enemy_y[index] = move_toward(enemy_y[index], enemy_last_known_y[index], 13.0 * delta)
            var found_distance := Vector2(enemy_x[index] - enemy_last_known_x[index], enemy_y[index] - enemy_last_known_y[index]).length()
            if found_distance < 9.0:
                enemy_state[index] = MASCOT_SEARCH
                enemy_search_timer[index] = [4.8, 5.2, 4.4, 5.0, 6.0][index]
                enemy_search_clock[index] = 0.0
            return
        if enemy_state[index] == MASCOT_SEARCH:
            enemy_walking[index] = true
            enemy_search_clock[index] += delta
            var sweep_offsets := [-32.0, 32.0, -48.0, 48.0]
            var sweep_index := int(floor(enemy_search_clock[index] * 1.3)) % sweep_offsets.size()
            var sweep_target := clampf(enemy_last_known_x[index] + sweep_offsets[sweep_index], 24.0, 296.0)
            enemy_x[index] = move_toward(enemy_x[index], sweep_target, 16.0 * delta)
            return
        if enemy_state[index] == MASCOT_CHASE:
            enemy_state[index] = MASCOT_SEARCH
            enemy_search_timer[index] = 4.8
            return
        if enemy_state[index] == MASCOT_RETURN:
            enemy_state[index] = MASCOT_PATROL
            enemy_suspicion[index] = 0.0
            enemy_goal_room[index] = -1
            return
        enemy_waypoint_index[index] = (enemy_waypoint_index[index] + 1) % route.size()
        enemy_cooldown[index] = [2.4, 3.1, 2.8, 2.2, 3.8][index]
        enemy_goal_room[index] = -1
        enemy_next_room[index] = -1
        return

    if enemy_state[index] == MASCOT_PATROL and enemy_cooldown[index] > 0.0:
        enemy_cooldown[index] = maxf(0.0, enemy_cooldown[index] - delta)
        return

    var next_room := enemy_next_room[index]
    if enemy_goal_room[index] != target_room or next_room < 0 or not _room_neighbors(enemy_room[index]).has(next_room):
        next_room = _mascot_next_hop(index, enemy_room[index], target_room)
        enemy_goal_room[index] = target_room
        enemy_next_room[index] = next_room
    if next_room < 0 or not _room_neighbors(enemy_room[index]).has(next_room):
        enemy_state[index] = MASCOT_RETURN
        enemy_next_room[index] = -1
        enemy_goal_room[index] = -1
        return
    var exit_x := _mascot_exit_x(enemy_room[index], next_room)
    if exit_x < 0.0:
        enemy_state[index] = MASCOT_RETURN
        return
    var patrol_speeds := [22.0, 18.0, 17.0, 20.0, 16.0]
    var speed: float = patrol_speeds[index] + float(night) * 0.65
    enemy_walking[index] = absf(enemy_x[index] - exit_x) > 2.0
    enemy_x[index] = move_toward(enemy_x[index], exit_x, speed * delta)
    enemy_y[index] = move_toward(enemy_y[index], [126.0, 118.0, 132.0, 124.0, 128.0][index], speed * 0.12 * delta)
    enemy_facing[index] = -1 if exit_x < enemy_x[index] else 1

    # Crossing a real doorway is the only place a mascot's room can change.
    if absf(enemy_x[index] - exit_x) <= 3.0:
        var previous_room := enemy_room[index]
        enemy_room[index] = next_room
        enemy_x[index] = _mascot_entry_x(next_room, previous_room)
        enemy_y[index] = [126.0, 118.0, 132.0, 124.0, 128.0][index]
        enemy_next_room[index] = -1
        enemy_goal_room[index] = -1
        enemy_transition_timer[index] = 0.52
        _play_sound("door_handle_turn.wav")
        _play_sound("metal_body_shift.wav")
        _play_positioned_sound("door_hinge_creak.wav", Vector2(enemy_x[index], enemy_y[index]), mascot_door_players[index])
        enemy_cooldown[index] = 0.85 + float(index) * 0.16
        if index == 3 and next_room == 5 and generator_on:
            fuel = maxf(0.0, fuel - 18.0)
            if fuel <= 0.0:
                generator_on = false
                _play_sound("power.wav")
                _say("ПИНГ ДОБРАЛСЯ ДО ГЕНЕРАТОРНОЙ И ОСТАНОВИЛ ГЕНЕРАТОР.", 4.0)
            else:
                _say("ПИНГ ДОБРАЛСЯ ДО ГЕНЕРАТОРНОЙ. ТОПЛИВО УБЫВАЕТ.", 3.0)

func _update_enemies(delta: float) -> void:
    var chase_nearby := false
    for i in range(5):
        enemy_walking[i] = false
        if night < _mascot_unlock_night(i):
            continue
        if i == 4 and _hopper_is_observed():
            if not hopper_was_watched:
                _say("ХОППЕР ЗАМЕР. НЕ ОТВОДИТЕ ВЗГЛЯД.", 2.8)
            hopper_was_watched = true
            continue
        if i == 4:
            hopper_was_watched = false

        _update_mascot_perception(i, delta)
        _update_mascot_state(i, delta)
        if enemy_stun_timer[i] > 0.0:
            enemy_walking[i] = false
            continue

        if in_locker and room == 10 and enemy_room[i] == 10:
            enemy_walking[i] = absf(enemy_x[i] - 229.0) > 2.0
            enemy_x[i] = move_toward(enemy_x[i], 229.0, (25.0 + float(i) * 2.0) * delta)
            enemy_y[i] = move_toward(enemy_y[i], 130.0, 16.0 * delta)
            if absf(enemy_x[i] - 229.0) < 14.0 and absf(enemy_y[i] - 130.0) < 12.0:
                enemy_locker_search[i] += delta
                var locker_thresholds := [5.2, 3.7, 4.6, 6.8, 3.0]
                if enemy_locker_search[i] >= locker_thresholds[i]:
                    _exit_locker()
                    _die(i)
            else:
                enemy_locker_search[i] = 0.0
            continue
        else:
            enemy_locker_search[i] = 0.0

        if enemy_state[i] == MASCOT_CHASE and enemy_room[i] == room and not in_locker:
            enemy_walking[i] = true
            var chase_speeds := [39.0, 35.0, 32.0, 37.0, 46.0]
            var chase_speed: float = chase_speeds[i] + float(night) * 1.4
            enemy_x[i] = move_toward(enemy_x[i], enemy_last_known_x[i], chase_speed * delta)
            enemy_y[i] = move_toward(enemy_y[i], enemy_last_known_y[i], chase_speed * 0.42 * delta)
            if absf(player_x - enemy_x[i]) > 1.0:
                enemy_facing[i] = -1 if player_x < enemy_x[i] else 1
            var distance := Vector2(enemy_x[i] - player_x, (enemy_y[i] - player_y) * 1.15).length()
            if distance < 11.0:
                _die(i)
            if distance < 112.0:
                chase_nearby = true
        else:
            _advance_mascot_room(i, delta)

        if enemy_room[i] == room and Vector2(enemy_x[i] - player_x, (enemy_y[i] - player_y) * 1.15).length() < 145.0:
            mascot_step_clocks[i] += delta
            var mascot_intervals := [0.52, 0.68, 0.76, 0.61, 0.48]
            var mascot_sounds := ["mascot_step_bublik.wav", "mascot_step_miss_murr.wav", "mascot_step_madam_saldo.wav", "mascot_step_ping.wav", "mascot_step_hopper.wav"]
            if mascot_step_clocks[i] >= mascot_intervals[i]:
                mascot_step_clocks[i] = 0.0
                _play_positioned_sound(mascot_sounds[i], Vector2(enemy_x[i], enemy_y[i]), mascot_step_players[i])
        else:
            mascot_step_clocks[i] = 0.0

    if chase_nearby and not dead and not won:
        _set_music("chase_theme")
    elif current_music == "chase_theme" and not dead and not won and not finale_active:
        _set_music("night_theme")

func _schedule_office_cleanup() -> void:
    # Not every shift has this chore. When it happens, the timing is unpredictable.
    cleanup_active = false
    cleanup_event_checked = false
    cleanup_deadline = 0.0
    cleanup_spots = [false, false, false]
    cleanup_spots_total = 0
    cleanup_event_due = randf_range(48.0, 118.0) if randf() < 0.72 else -1.0

func _tick_office_cleanup(delta: float) -> void:
    if not cleanup_event_checked and cleanup_event_due >= 0.0 and night_clock >= cleanup_event_due:
        cleanup_event_checked = true
        cleanup_active = true
        cleanup_spots_total = 2 if randf() < 0.62 else 3
        cleanup_spots = [false, false, false]
        cleanup_deadline = 78.0
        _play_sound("door_rattle.wav")
        _say("ВНУТРЕННЯЯ СВЯЗЬ: ИВАН, ПРИВЕДИТЕ ОФИС В ПОРЯДОК. УБЕРИТЕ МУСОР С ПОЛА.", 5.0)
        _save_progress()
    elif cleanup_active:
        cleanup_deadline = maxf(0.0, cleanup_deadline - delta)
        if cleanup_deadline <= 0.0:
            cleanup_active = false
            power = maxf(0.0, power - 8.0)
            _play_sound("task_fail.wav")
            _say("ЗАМЕЧАНИЕ ОТ АДМИНИСТРАЦИИ: ОФИС НЕ УБРАН. -8% ПИТАНИЯ.", 4.0)
            _save_progress()

func _cleanup_remaining() -> int:
    var remaining := 0
    for i in range(cleanup_spots_total):
        if not cleanup_spots[i]:
            remaining += 1
    return remaining

func _clean_nearest_office_spot() -> bool:
    var nearest := -1
    var nearest_distance := 999.0
    for i in range(cleanup_spots_total):
        if cleanup_spots[i]:
            continue
        var distance := absf(player_x - cleanup_spot_x[i])
        if distance < nearest_distance:
            nearest_distance = distance
            nearest = i
    if nearest < 0 or nearest_distance > 25.0:
        return false
    cleanup_spots[nearest] = true
    _play_sound("pickup.wav")
    if _cleanup_remaining() == 0:
        cleanup_active = false
        cleanup_deadline = 0.0
        tasks_done += 1
        power = minf(100.0, power + 2.0)
        _play_sound("task_success.wav")
        _save_progress()
        _say("ОФИС УБРАН. ЗАДАНИЕ ВЫПОЛНЕНО. +2% ПИТАНИЯ.", 3.5)
    else:
        _say("МУСОР УБРАН. ОСТАЛОСЬ МЕСТ: %d." % _cleanup_remaining(), 2.0)
    return true

func _draw_office_cleanup() -> void:
    if not cleanup_active:
        return
    for i in range(cleanup_spots_total):
        if cleanup_spots[i]:
            continue
        var x: float = float(cleanup_spot_x[i])
        # Small paper scraps and a crumpled cup are drawn as crisp 2D props.
        draw_polygon(PackedVector2Array([Vector2(x - 7, 139), Vector2(x - 2, 136), Vector2(x + 5, 138), Vector2(x + 3, 142), Vector2(x - 5, 143)]), PackedColorArray([Color("#c8bea5"), Color("#e0d5bd"), Color("#9c927d"), Color("#b5aa91"), Color("#d0c4aa")]))
        draw_line(Vector2(x - 4, 139), Vector2(x + 1, 140), Color("#706d62"), 1)
        draw_rect(Rect2(x + 5, 135, 4, 6), Color("#9a7652"))
        draw_rect(Rect2(x + 6, 134, 3, 1), Color("#c1a17a"))
    var urgency := 1.0 - clampf(cleanup_deadline / 78.0, 0.0, 1.0)
    if cleanup_deadline < 20.0:
        draw_rect(Rect2(7, 49, 3, 12), Color("#b84b3e", 0.45 + 0.35 * absf(sin(ambience_clock * 5.0))))

func _location_task_step(location_id: int) -> void:
    var idx := location_id - 6
    if idx < 0 or idx >= objective_stage.size() or location_objectives[idx]:
        return
    var first_actions := [
        "ТЕРМИНАЛ РЕСЕПШЕНА: ПИТАНИЕ ЕСТЬ, НО ЖУРНАЛ ДОСТУПА ЗАБЛОКИРОВАН.",
        "АРХИВ: НАЙДЕНА ПАПКА ХОППЕРА. ФОТОГРАФИЯ СНЯТА С КАРТОЧКИ.",
        "ОХРАНА: ВОССТАНОВЛЕНА ЗАПИСЬ КАМЕРЫ. В КАДРЕ КТО-ТО ОТКРЫВАЕТ ДВЕРЬ ИЗНУТРИ.",
        "СТОЛОВАЯ: ПОДНОС СДВИНУТ. ПОД НИМ СПРЯТАНА ЗАПИСКА.",
        "РАЗДЕВАЛКА: ШКАФЧИК С ЧУЖИМ НОМЕРОМ ЗАПЕРТ.",
        "МЕДПУНКТ: КАРТА ОСМОТРА НЕ СОВПАДАЕТ С ДАТОЙ В ЖУРНАЛЕ.",
        "ПОГРУЗОЧНАЯ: НАКЛАДНАЯ УКАЗЫВАЕТ НА НЕЗАРЕГИСТРИРОВАННЫЙ ГРУЗ.",
        "СКЛАД: НАЙДЕНА ДЕТАЛЬ КОСТЮМА С МАРКИРОВКОЙ H-01.",
        "ТУННЕЛЬ: ЩИТОК ОБЕСТОЧЕН. НУЖНО ПЕРЕКЛЮЧИТЬ АВАРИЙНУЮ ЛИНИЮ.",
        "КРЫША: РАЦИЯ ПОВРЕЖДЕНА, НО В ПАМЯТИ ОСТАЛСЯ ФРАГМЕНТ."
    ]
    var second_actions := [
        "ЖУРНАЛ СКАЧАН. В СПИСКЕ ПОСЕТИТЕЛЕЙ ЕСТЬ А. ХОППЕР, КОТОРОГО НЕ ПРОПУСКАЛИ.",
        "ФОТО СОВПАЛО С КАДРОМ ИЗ ОХРАНЫ. КТО-ТО ПОДМЕНИЛ ЛИЧНОЕ ДЕЛО.",
        "ЗАПИСЬ СОХРАНЕНА: ДВЕРЬ ОТКРЫЛ СОТРУДНИК, КОТОРОГО НЕ БЫЛО В СПИСКАХ.",
        "ЗАПИСКА ПРОЧИТАНА: «НЕ ВЫХОДИТЕ НА ТРЕТИЙ ЗВОНОК».",
        "ЗАМОК СЛОМАН. ВНУТРИ — ИМЕННАЯ МЕТКА С ЧУЖИМ НОМЕРОМ.",
        "ОТЧЁТ СОХРАНЁН. ПАЦИЕНТ БЫЛ ОФИЦИАЛЬНО СПИСАН ДО ДАТЫ ОСМОТРА.",
        "ГРУЗ ПОДТВЕРЖДЁН: ПРУЖИННЫЕ МЕХАНИЗМЫ ДОСТАВЛЯЛИ В НОЧНУЮ СМЕНУ.",
        "МАРКИРОВКА СОВПАЛА С ВНУТРЕННИМ НОМЕРОМ КОСТЮМА ХОППЕРА.",
        "АВАРИЙНАЯ ЛИНИЯ ВКЛЮЧЕНА. В ЖУРНАЛЕ ЕСТЬ ЗАПИСЬ О НЕСАНКЦИОНИРОВАННОМ СПУСКЕ.",
        "СООБЩЕНИЕ АСИ ВОССТАНОВЛЕНО: «ИВАН, НЕ ВЕРЬ ТОМУ, КТО ВСТРЕТИЛ ТЕБЯ У ВХОДА»."
    ]
    if objective_stage[idx] == 0:
        objective_stage[idx] = 1
        var first_titles := ["ЖУРНАЛ РЕСЕПШЕНА", "ПАПКА ИЗ АРХИВА", "ФРАГМЕНТ ВИДЕО", "ЗАПИСКА ПОД ПОДНОСОМ", "ЗАПЕРТЫЙ ШКАФЧИК", "КАРТА ОСМОТРА", "ГРУЗОВАЯ НАКЛАДНАЯ", "ДЕТАЛЬ КОСТЮМА", "АВАРИЙНЫЙ ЩИТОК", "ЗАПИСЬ С РАЦИИ"]
        var first_bodies := [
            "В журнале пропусков есть вход Аркадия Хоппера после закрытия. Подпись охраны отсутствует. Рядом приписка: «Он снова слушал детскую запись в мастерской». Доступ к старому магазину оформлен на него лично.",
            "В папке вырваны листы за неделю до исчезновения Бориса. Чернила на фото ещё свежие.",
            "На записи дверь открывается сама. Часы камеры отстают ровно на одиннадцать минут.",
            "На салфетке: «Если услышишь третий звонок — не отвечай. Это не телефон».",
            "На дверце изнутри царапины. Номер H-04 не числится среди шкафчиков сотрудников.",
            "В карте пациент отмечен как выписанный, хотя внизу стоит подпись ночного врача.",
            "В накладной указан груз без получателя. Доставка оформлена на территорию парка.",
            "Внутри детали — волоски ткани и свежая смазка. Костюм недавно разбирали. На внутренней стороне выгравировано: «СОХРАНИТЬ ГОЛОС. НЕ ДОПУСКАТЬ ОСТАНОВКИ».",
            "На щитке две линии подписаны одинаково. Одна из них уходит вниз, под фундамент.",
            "Сквозь помехи слышно имя Ася и предупреждение о закрытом служебном входе."
        ]
        _add_readable_note("room_%d_stage1" % location_id, first_titles[idx], first_bodies[idx])
        _play_sound("metal_clank.wav" if location_id in [8, 10, 14] else "paper_rustle.wav")
        _save_progress()
        _say(first_actions[idx], 4.0)
        return
    objective_stage[idx] = 2
    location_objectives[idx] = true
    tasks_done += 1
    clues += 1
    var second_titles := ["СПИСОК ПОСЕТИТЕЛЕЙ", "ПОДМЕНА ЛИЧНОГО ДЕЛА", "НЕВОЗМОЖНЫЙ КАДР", "ПРАВИЛО ТРЁХ ЗВОНКОВ", "МЕТКА H-04", "СПИСАННЫЙ ПАЦИЕНТ", "НОЧНАЯ ПОСТАВКА", "МАРКИРОВКА H-01", "НЕСАНКЦИОНИРОВАННЫЙ СПУСК", "СООБЩЕНИЕ АСИ"]
    var second_bodies := [
        "Хоппер вошёл без пропуска. Камера видит его, но датчик двери не сработал. В звуковом канале слышно, как он просит устройство повторить детскую фразу. Ответ приходит голосом, которого нет в списке сотрудников.",
        "На фотографии Бориса другое лицо. Подмена сделана уже после закрытия личного дела.",
        "В кадре сотрудник выходит из запертой комнаты. На следующем кадре он всё ещё внутри.",
        "Записка подтверждает: третий звонок звучит даже при отключённой линии. Не открывать дверь.",
        "Метка принадлежала человеку, которого официально никогда не нанимали. Подпись — А. Хоппер.",
        "Пациента списали за сутки до осмотра. Врач оставил пометку: «Он продолжает отвечать».",
        "Пружинные узлы доставляли по ночам. В графе получателя стоит код H-01, не имя.",
        "H-01 — не номер детали. Это первый костюм-медведь, созданный в старой лавке. В его корпус встроили экспериментальный модуль памяти: он записывал голоса и повторял поведенческие реакции. После аварии костюм официально списали, но Аркадий продолжал тайно обслуживать его.",
        "В журнале есть спуск в тоннель в ту же минуту, когда камеры потеряли изображение.",
        "Ася шепчет: «Иван, тебя встретил не тот человек. Найди старую диспетчерскую»."
    ]
    _add_readable_note("room_%d_stage2" % location_id, second_titles[idx], second_bodies[idx])
    _play_sound("task_success.wav")
    _save_progress()
    _say(second_actions[idx], 4.5)

func _complete_location_objective(location_id: int) -> void:
    var objective_index := location_id - 6
    if objective_index < 0 or objective_index >= location_objectives.size() or location_objectives[objective_index]:
        return
    var discoveries := [
        "НАЙДЕН ЖУРНАЛ РЕСЕПШЕНА: ПОСЕТИТЕЛЬ А. ХОППЕР ПРОШЁЛ БЕЗ РЕГИСТРАЦИИ.",
        "В АРХИВЕ НАЙДЕНА КАРТОЧКА СОТРУДНИКА С ЗАМАЗАННОЙ ФОТОГРАФИЕЙ.",
        "НА ПОСТУ ОХРАНЫ СОХРАНЁН ФРАГМЕНТ ЗАПИСИ: КТО-ТО ОТКРЫВАЛ ДВЕРИ ИЗНУТРИ.",
        "В СТОЛОВОЙ НАЙДЕНА ЗАПИСКА: «НЕ ВЫХОДИТЕ НА ТРЕТИЙ ЗВОНОК».",
        "В ШКАФЧИКЕ НАЙДЕНА ИМЕННАЯ МЕТКА С ЧУЖИМ НОМЕРОМ СОТРУДНИКА.",
        "В МЕДПУНКТЕ НАЙДЕНА КАРТА ОСМОТРА С НЕСОВПАДАЮЩЕЙ ДАТОЙ.",
        "В ПОГРУЗОЧНОЙ НАЙДЕНА НАКЛАДНАЯ НА ДОСТАВКУ ПРУЖИННЫХ МЕХАНИЗМОВ.",
        "НА СКЛАДЕ НАЙДЕНА ПОВРЕЖДЁННАЯ ДЕТАЛЬ КОСТЮМА С МАРКИРОВКОЙ H-01.",
        "В ТУННЕЛЕ НАЙДЕНА ЗАПИСЬ ТЕХНИКА О НЕСАНКЦИОНИРОВАННОМ СПУСКЕ.",
        "НА КРЫШЕ НАЙДЕНА СЛОМАННАЯ РАЦИЯ С ПОСЛЕДНИМ СООБЩЕНИЕМ АСИ."
    ]
    location_objectives[objective_index] = true
    tasks_done += 1
    clues += 1
    _play_sound("paper_rustle.wav")
    _save_progress()
    _say(discoveries[objective_index], 4.0)

func _collect_office_equipment() -> void:
    if flashlight_owned and tablet_owned:
        _say("ШКАФЧИК ИВАНА. СНАРЯЖЕНИЕ УЖЕ ПРИ ВАС.", 2.5)
        return
    flashlight_owned = true
    tablet_owned = true
    flashlight = false
    _play_sound("pickup.wav")
    _save_progress()
    _say("СНАРЯЖЕНИЕ ПОЛУЧЕНО: ФОНАРИК И СЛУЖЕБНЫЙ ПЛАНШЕТ. F — СВЕТ, M — КАРТА, C — КАМЕРЫ.", 5.0)

func _toggle_flashlight() -> void:
    if not flashlight_owned:
        _say("ФОНАРЯ НЕТ. ЗАБЕРИТЕ ЕГО ИЗ СВОЕГО ШКАФЧИКА В ОФИСЕ.", 3.0)
        return
    flashlight = not flashlight
    _play_sound("flashlight_click.wav")

func _toggle_tablet_camera() -> void:
    if not tablet_owned:
        _say("НУЖЕН СЛУЖЕБНЫЙ ПЛАНШЕТ ИЗ ШКАФЧИКА В ОФИСЕ.", 3.0)
        return
    camera_mode = not camera_mode
    if camera_mode:
        map_open = false
        inventory_open = false
        _play_sound("tablet_open.wav")
        _play_sound("camera_switch.wav")
    else:
        _play_sound("tablet_close.wav")

func _toggle_tablet_map() -> void:
    if not tablet_owned:
        _say("КАРТА ДОСТУПНА НА ПЛАНШЕТЕ. ЗАБЕРИТЕ ЕГО В ОФИСЕ.", 3.0)
        return
    map_open = not map_open
    if map_open:
        camera_mode = false
        inventory_open = false
        _play_sound("tablet_open.wav")
    else:
        _play_sound("tablet_close.wav")

func _can_hide_at_current_position() -> bool:
    # The only hiding place is the marked H-04 locker in the staff changing room.
    return room == 10 and player_x >= 214.0 and player_x <= 244.0 and player_y >= 110.0 and player_y <= 143.0

func _enter_locker() -> void:
    if in_locker:
        return
    if not _can_hide_at_current_position():
        _say("ЗДЕСЬ НЕТ ПОДХОДЯЩЕГО МЕСТА, ЧТОБЫ СПРЯТАТЬСЯ.", 2.2)
        return
    in_locker = true
    _play_sound("door_close.wav")
    _set_room_ambience()
    _say("ВЫ ВНУТРИ ШКАФЧИКА H-04. НЕ ШЕВЕЛИТЕСЬ.", 2.5)

func _exit_locker() -> void:
    if not in_locker:
        return
    in_locker = false
    _play_sound("door_open.wav")
    _set_room_ambience()
    _say("ВЫ ВЫШЛИ ИЗ ШКАФЧИКА.", 2.0)

func _interact() -> void:
    if boris_call_stage == 1:
        _toggle_wristwatch()
        return
    if newspaper_ending_active:
        return
    if boris_call_stage == 2 or intro_active or story_active or finale_active:
        return
    if dead or won:
        _restart_or_next()
        return
    if paused:
        paused = false
        return
    if camera_mode:
        camera_mode = false
        _play_sound("tablet_close.wav")
        return
    if in_locker:
        _exit_locker()
        return
    _set_player_action("interact", 0.48)
    _play_sound("character_cloth_rustle.wav")
    if _can_hide_at_current_position():
        _enter_locker()
        return
    # Recovery stations: the cafeteria restores stamina; the infirmary steadies Ivan's nerves.
    if room == 9 and player_x >= 225.0 and player_x <= 250.0:
        if meal_used_this_night:
            _say("ПОДНОС ПУСТ. ДО СЛЕДУЮЩЕЙ СМЕНЫ ЗАПАСОВ НЕ БУДЕТ.", 2.5)
        else:
            meal_used_this_night = true
            fatigue = maxf(0.0, fatigue - 42.0)
            _play_sound("pickup.wav")
            _say("ИВАН ПЕРЕКУСИЛ. УСТАЛОСТЬ -42%.", 3.0)
        return
    if room == 11 and player_x >= 200.0 and player_x <= 250.0:
        if medicine_used_this_night:
            _say("АПТЕЧКА ПУСТА. ЛЕКАРСТВ БОЛЬШЕ НЕТ.", 2.5)
        else:
            medicine_used_this_night = true
            psyche = minf(100.0, psyche + 38.0)
            _play_sound("pickup.wav")
            _say("ИВАН НАШЁЛ УСПОКОИТЕЛЬНОЕ. ПСИХИКА +38%.", 3.0)
        return
    # Office cleanup and investigation use dedicated physical hotspots.
    # Hotspots are deliberately kept away from door anchors so evidence cannot
    # swallow the E interaction used to move between rooms.
    if room == 0 and cleanup_active:
        if _clean_nearest_office_spot():
            return
    if room >= 6 and room <= 15:
        var objective_index := room - 6
        var hotspot_x := _investigation_hotspot_x(room, objective_stage[objective_index])
        if not location_objectives[objective_index] and hotspot_x >= 0.0 and absf(player_x - hotspot_x) <= 8.0:
            if not _quest_room_unlocked(room):
                _say("ЭТА ЧАСТЬ РАССЛЕДОВАНИЯ ПОКА ЗАКРЫТА. ПРОВЕРЬТЕ ДОСЬЕ ПОСЛЕ СЛЕДУЮЩЕЙ СМЕНЫ.", 3.0)
                return
            _location_task_step(room)
            return
    match room:
        0:
            if player_x >= 202.0 and player_x <= 246.0:
                _collect_office_equipment()
            elif player_x < 66.0:
                left_shutter = not left_shutter
                _play_sound("shutter_move.wav")
                _say("ЛЕВАЯ ДВЕРЬ: " + ("ЗАКРЫТА" if left_shutter else "ОТКРЫТА"), 2.0)
            elif player_x > 250.0:
                right_shutter = not right_shutter
                _play_sound("shutter_move.wav")
                _say("ПРАВАЯ ДВЕРЬ: " + ("ЗАКРЫТА" if right_shutter else "ОТКРЫТА"), 2.0)
            elif player_x > 125.0 and player_x < 194.0:
                if tablet_owned:
                    camera_mode = true
                    _play_sound("tablet_open.wav")
                    _play_sound("camera_switch.wav")
                else:
                    _say("СИСТЕМА НАБЛЮДЕНИЯ НЕДОСТУПНА. ЗАБЕРИТЕ ПЛАНШЕТ ИЗ ШКАФЧИКА.", 3.0)
            elif player_x >= 66.0 and player_x < 90.0:
                _change_room(19)
            elif player_x >= 90.0 and player_x < 116.0:
                _change_room(1)
            else:
                _say("В ОФИСЕ НЕТ УКРЫТИЯ. ШКАФЧИКИ ДЛЯ УКРЫТИЯ НАХОДЯТСЯ В РАЗДЕВАЛКЕ.", 2.8)
        1:
            if player_x < 55.0:
                _change_room(0)
            elif player_x < 95.0:
                _change_room(6)
            elif player_x < 125.0:
                _change_room(7)
            elif player_x < 190.0:
                _change_room(3)
            elif player_x < 205.0:
                _change_room(9)
            elif player_x < 265.0:
                _change_room(4)
            else:
                _change_room(2)
        2:
            if player_x < 38.0:
                _change_room(1)
            elif player_x > 250.0:
                _change_room(5)
            else:
                var pickup_index := 0 if player_x < 160.0 else 1
                if not canister_pickups[pickup_index]:
                    canister_pickups[pickup_index] = true
                    canisters = mini(canisters + 1, 2)
                    tasks_done += 1
                    _play_sound("pickup.wav")
                    _save_progress()
                    _say("НАЙДЕНА КАНИСТРА. (%d/2)" % canisters, 2.5)
                else:
                    _say("ЭТА КАНИСТРА УЖЕ ЗАБРАНА. ПРОВЕРЬТЕ ДРУГОЙ СТЕЛЛАЖ.", 2.5)
        3:
            if player_x < 45.0:
                _change_room(1)
            elif player_x > 270.0:
                _change_room(11)
            elif night >= 3 and player_x >= 112.0 and player_x <= 194.0 and not bathroom_body_found:
                bathroom_body_found = true
                clues += 1
                tasks_done += 1
                _add_readable_note("body_badge", "ПРОПУСК НЕИЗВЕСТНОГО", "На обороте пропуска выцарапано: «БОРИС НЕ ДОЛЖЕН БЫЛ ВОЗВРАЩАТЬСЯ». Дата увольнения стоит раньше даты последней смены. Фотография на пропуске кем-то содрана.")
                _save_progress()
                _play_sound("pickup.wav")
                _say("НАЙДЕНО ТЕЛО НЕИЗВЕСТНОГО СОТРУДНИКА. ПРОПУСК СОРВАН. НА ОБРАТНОЙ СТОРОНЕ: «БОРИС НЕ ДОЛЖЕН БЫЛ ВОЗВРАЩАТЬСЯ».", 5.0)
            elif not evidence_collected:
                clues += 1
                tasks_done += 1
                evidence_collected = true
                _add_readable_note("restroom_mirror", "НАДПИСЬ НА ЗЕРКАЛЕ", "Запотевшее зеркало проступает буквами: «ОН ВСЁ ЕЩЁ ЗДЕСЬ». Под надписью — следы пальцев и стёртая фраза: «ОН ИЩЕТ НЕ ТЕЛО. ОН ИЩЕТ ГОЛОС». На краю зеркала процарапано H-01. Кто-то пытался предупредить ночную смену.")
                _save_progress()
                _say("ЗАПИСЬ НА ЗЕРКАЛЕ: «ОН ВСЁ ЕЩЁ ЗДЕСЬ». ДОБАВЛЕНО В БЛОКНОТ.", 3.0)
            else:
                _say("НА ЗЕРКАЛЕ БОЛЬШЕ НИЧЕГО НЕТ.", 2.0)
        4:
            if player_x < 45.0:
                if day_mode:
                    _change_room(16)
                elif night >= 5:
                    _change_room(21)
                else:
                    _change_room(1)
            elif day_mode and _day_quest_target_room() == 4 and not day_quest_done:
                _complete_day_quest()
            elif not park_clue_collected:
                park_clue_collected = true
                clues += 1
                tasks_done += 1
                _add_readable_note("park_tracks", "СЛЕДЫ У ЗАКРЫТОГО ВХОДА", "Следы в песке идут от служебного входа к воротам парка. Обратных следов почти нет. На ржавой табличке написано: «ПАРК НЕ ЯВЛЯЕТСЯ ЧАСТЬЮ HOPPER INC.». Значит, компания не могла законно закрыть эту территорию.")
                _save_progress()
                _play_sound("pickup.wav")
                _say("НАЙДЕНА УЛИКА: СЛЕДЫ В ПЕСКЕ ВЕДУТ К ЗАКРЫТОМУ ВХОДУ.", 3.0)
            else:
                _say("СЛЕДЫ УЖЕ ЗАНЕСЕНЫ В ДОСЬЕ. ДАЛЬШЕ ИДТИ ОПАСНО.", 2.5)
        6:
            if player_x < 55.0: _change_room(1)
            elif player_x < 125.0: _change_room(7)
            elif player_x > 245.0: _change_room(8)
            else: _change_room(9)
        7:
            if player_x < 55.0: _change_room(6)
            elif player_x > 250.0: _change_room(10)
            else: _change_room(12)
        8:
            if player_x < 55.0: _change_room(6)
            elif player_x > 250.0: _change_room(9)
            else: _change_room(13)
        9:
            if player_x < 55.0: _change_room(6)
            elif player_x < 125.0: _change_room(10)
            elif player_x > 250.0: _change_room(11)
            else: _say("В СТОЛОВОЙ ОСТАЛИСЬ ХОЛОДНЫЕ ПОДНОСЫ.", 2.0)
        10:
            if player_x < 55.0: _change_room(7)
            elif player_x < 125.0: _change_room(9)
            elif player_x > 250.0: _change_room(12)
            elif player_x >= 214.0 and player_x <= 244.0:
                _say("ПОДОЙДИТЕ К ШКАФЧИКУ H-04 И НАЖМИТЕ E.", 2.0)
            else: _change_room(11)
        11:
            if player_x < 55.0: _change_room(3)
            elif player_x < 125.0: _change_room(9)
            elif player_x < 250.0: _change_room(10)
            else: _change_room(13)
        12:
            if player_x < 55.0: _change_room(7)
            elif player_x < 125.0: _change_room(10)
            elif player_x < 250.0: _change_room(13)
            else: _change_room(14)
        13:
            if player_x < 55.0: _change_room(8)
            elif player_x < 125.0: _change_room(11)
            elif player_x < 250.0: _change_room(12)
            else: _change_room(14)
        14:
            if player_x < 55.0: _change_room(5)
            elif player_x < 125.0: _change_room(12)
            elif player_x < 250.0: _change_room(13)
            else: _change_room(15)
        15:
            if player_x < 55.0 or player_x > 250.0:
                _change_room(14)
            else:
                _say("ВЕТЕР ГУЛЯЕТ МЕЖДУ АНТЕННАМИ. ЛЕСТНИЦА ВЕДЁТ В СЛУЖЕБНЫЙ ТУННЕЛЬ.", 2.0)
        16:
            if player_x < 52.0:
                _change_room(4)
            elif player_x < 125.0:
                _change_room(17)
            elif player_x < 220.0:
                _change_room(18)
            elif day_mode:
                if not day_quest_done:
                    _say("СНАЧАЛА ВЫПОЛНИТЕ ДНЕВНОЕ ДЕЛО. ВЕЧЕРОМ ИВАН ДОЛЖЕН ВЕРНУТЬСЯ ДОМОЙ.", 3.5)
                else:
                    _say("ПОЗДНО. ПОРА ДОМОЙ, ПЕРЕОДЕТЬСЯ И ЛЕЧЬ СПАТЬ.", 3.0)
            else:
                _say("ДО КОМПАНИИ ОСТАЛОСЬ НЕМНОГО. НЕ ОГЛЯДЫВАЙТЕСЬ.", 2.5)
        17:
            if player_x < 55.0:
                _change_room(16)
            elif not home_letter_read:
                home_letter_read = true
                _add_readable_note("ivan_home_letter", "ПИСЬМО ИЗ ДОМА", "Иван, я нашла старую фотографию у папы. На обороте написано: «Медведь не должен был покидать склад». Не отдавай компании семейные документы. — Мама.")
                _say("ПОД СЕМЕЙНОЙ ФОТОГРАФИЕЙ ЛЕЖАЛО ПИСЬМО. ДОБАВЛЕНО В ЗАПИСКИ.", 3.0)
                _save_progress()
            elif day_mode and day_quest_done and player_x >= 90.0 and player_x <= 245.0:
                _say("ИВАН ЗАПИРАЕТ ДВЕРЬ, ОТКЛАДЫВАЕТ ЗАПИСКИ И ЛОЖИТСЯ СПАТЬ. ЧЕРЕЗ НЕСКОЛЬКО ЧАСОВ — НОВАЯ СМЕНА.", 4.0)
                _set_music("dawn_theme")
                sleep_transition_timer = 2.2
                _save_progress()
            elif day_mode and not day_quest_done:
                _say("ДЕЛО НА СЕГОДНЯ ЕЩЁ НЕ ЗАКОНЧЕНО. " + _day_quest_prompt(), 3.5)
            else:
                _say("ТИХИЙ ДОМ. НА СТЕНЕ — ФОТО ИВАНА ДО УСТРОЙСТВА В HOPPER INC.", 2.5)
        18:
            if player_x < 55.0:
                _change_room(16)
            elif day_mode and _day_quest_target_room() == 18 and not day_quest_done:
                _complete_day_quest()
            elif not cafe_clue_heard:
                cafe_clue_heard = true
                _add_readable_note("cafe_owner", "РАССКАЗ ХОЗЯЙКИ КАФЕ", "Хозяйка узнала старую форму компании. «Аркадий Хоппер раньше держал семейную лавку игрушек. После гибели дочери он неделями не выходил из мастерской и всё записывал её голос. Потом появился медведь H-01. Борис спрашивал, почему в его механизме стоит устройство записи, а парк при этом числится отдельно от компании».")
                clues += 1
                _say("ХОЗЯЙКА ВСПОМНИЛА СТАРУЮ ПОСТАВКУ. ЗАПИСЬ ДОБАВЛЕНА В БЛОКНОТ.", 3.0)
            else:
                _say("ХОЗЯЙКА ЗАКРЫВАЕТ КАФЕ. «НЕ ХОДИ К СТАРОМУ СКЛАДУ ПОСЛЕ ЗАКАТА».", 2.5)
        19:
            if player_x < 55.0:
                _change_room(0)
            elif player_x > 250.0:
                _change_room(20)
            elif not spare_parts_taken:
                spare_parts_taken = true
                _add_readable_note("parts_inventory", "ИНВЕНТАРИЗАЦИЯ ЗАПЧАСТЕЙ", "Эндоскелеты E-02 и E-04 разобраны на узлы. Старый костюм медведя — SPRINGLOCK / H-01 — числится утилизированным, но замки недавно смазывали. Ответственный: А. Хоппер.")
                _say("ВЫ ИЗУЧИЛИ СТЕЛЛАЖИ. В ЖУРНАЛЕ ЕСТЬ СТРАННАЯ ЗАПИСЬ.", 3.0)
            else:
                _say("ЗАПЧАСТИ РАЗЛОЖЕНЫ ПО КАТЕГОРИЯМ. НЕ ТРОГАЙТЕ КОСТЮМ В СОСЕДНЕЙ КОМНАТЕ.", 2.5)
        20:
            if player_x < 55.0:
                _change_room(19)
            elif player_x > 245.0 and springlock_stage >= 3:
                _change_room(19)
            elif not springlock_inside and springlock_stage == 0:
                springlock_inside = true
                springlock_stage = 0
                springlock_timer = 0.0
                springlock_death_armed = true
                _play_sound("door_close.wav")
                _say("ВЫ ВНУТРИ КОСТЮМА. ОБЗОР — ТОЛЬКО ЧЕРЕЗ ГЛАЗНЫЕ ПРОРЕЗИ. СЛУШАЙТЕ ЩЕЛЧКИ И ЗАКРЕПИТЕ ТРИ ФИКСАТОРА.", 4.0)
            elif springlock_stage < 3 and springlock_safe_window:
                springlock_stage += 1
                springlock_timer = 0.0
                springlock_safe_window = false
                _play_sound("pickup.wav")
                _say("ФИКСАТОР %d/3 ЗАКРЕПЛЁН." % springlock_stage, 2.0)
            elif springlock_stage < 3:
                _say("СЛИШКОМ РАНО! ДОЖДИТЕСЬ ПРАВИЛЬНОГО ЩЕЛЧКА.", 2.0)
            else:
                springlock_death_armed = false
                springlock_inside = false
                _play_sound("door_open.wav")
                _add_readable_note("springlock_manual", "ПРЕДУПРЕЖДЕНИЕ SPRINGLOCK", "Каждый фиксатор переводить только после двойного щелчка. Резкие движения повышают натяжение. При нарушении фиксации немедленно покинуть костюм.")
                _say("ВСЕ ФИКСАТОРЫ ЗАКРЕПЛЕНЫ. ВЫ УСПЕЛИ ОТСТУПИТЬ.", 3.0)
        21:
            if player_x < 55.0 or player_x > 265.0:
                _change_room(4)
            elif player_x >= 126.0 and player_x <= 194.0:
                if night < 5:
                    _say("ЗАМОК ЗАЕЛ. ВЫ ПОКА НЕ ГОТОВЫ ВОЗВРАЩАТЬСЯ СЮДА.", 2.5)
                elif not old_store_searched:
                    old_store_searched = true
                    clues += 1
                    tasks_done += 1
                    _add_readable_note("hopper_first_store", "ПЕРВЫЙ МАГАЗИН ХОППЕРА", "Под игрушками лежит семейная фотография: Аркадий Хоппер, его маленькая дочь и первый плюшевый медведь. Лицо ребёнка аккуратно вырезано. В книге мастерской сказано, что дочь погибла во время испытания раннего пружинного механизма; расследование закрыли как несчастный случай. После этого Аркадий перестал делать игрушки для детей и начал создавать модуль памяти H-01, который должен был сохранить её голос и реакции. Первые записи H-01 были безобидными, но позже Хоппер стал подменять ими настоящие ответы и требовать от работников участвовать в испытаниях. Детский рисунок подписан Асей: «Медведь должен был остаться добрым». На полях Борис написал: «Он уже не пытается вернуть дочь. Он хочет, чтобы все слушались её копии». В регистрационной книге есть ещё одна запись: «ХОППЕР — НЕ ВОЗВРАЩЁН». К ней прикреплён обрывок схемы с адресом неизвестного узла за пределами города.")
                    _play_sound("paper_rustle.wav")
                    _say("ВЫ НАШЛИ ПЕРВЫЕ ДОКУМЕНТЫ HOPPER INC. И ДЕТСКИЙ РИСУНОК. ДОБАВЛЕНО В БЛОКНОТ.", 4.5)
                    _save_progress()
                else:
                    _say("ВСЕ ЧИТАЕМЫЕ ДОКУМЕНТЫ УЖЕ СОБРАНЫ. ИГРУШКИ СЛИШКОМ СТАРЫ, ЧТОБЫ ИХ ТРОГАТЬ.", 3.0)
            else:
                _say("СРЕДИ ИГРУШЕК ВИДНЫ ОБРЫВКИ БУМАГ. ПОДОЙДИТЕ К СТОЛУ В ЦЕНТРЕ.", 2.5)
        5:
            if player_x < 40.0:
                _change_room(2)
            elif player_x > 260.0:
                _change_room(14)
            elif canisters > 0 and not generator_on:
                canisters -= 1
                fuel += 150.0
                generator_on = true
                _play_sound("generator_start.wav")
                _say("ГЕНЕРАТОР ЗАПУЩЕН. ТОПЛИВО: 150 СЕК.", 3.0)
            else:
                _say("ГЕНЕРАТОРУ НУЖНА КАНИСТРА.", 2.5)

func _change_room(next_room: int) -> void:
    var previous_room := room
    if day_mode and next_room not in [4, 16, 17, 18]:
        _say("ДНЁМ ДОСТУПНЫ ТОЛЬКО ГОРОД, ДОМ, КАФЕ И ПАРК.", 3.0)
        return
    if not day_mode and next_room in [16, 17, 18] and not (commute_active and next_room == 16):
        _say("ГОРОДСКИЕ МЕСТА ДОСТУПНЫ ТОЛЬКО УТРОМ.", 2.5)
        return
    var destination := clampi(next_room, 0, ROOM_NAMES.size() - 1)
    if destination == previous_room:
        return
    # Carry Ivan through the actual doorway instead of respawning him in the room centre.
    # The same authored doorway graph is shared with mascot navigation.
    var target_door_x := _mascot_exit_x(destination, previous_room)
    room = destination
    if target_door_x >= 0.0:
        player_x = clampf(target_door_x, 28.0, 292.0)
    else:
        player_x = _mascot_entry_x(destination, previous_room)
    player_y = clampf(player_y, 112.0, 143.0)
    _set_player_action("door_open", 0.38, "door_close")
    _play_sound("door_handle_turn.wav")
    _play_sound("door_hinge_creak.wav")
    _play_sound("door_open.wav")
    player_noise_timer = 1.25
    player_noise_strength = 1.0
    _set_room_ambience()
    depth_facing = 0
    player_depth_axis = 0.0
    flashlight = false
    camera_mode = false
    if map_destination_room == room:
        map_destination_room = -1
        _say("ВЫ ДОШЛИ ДО МАРШРУТА: " + ROOM_NAMES[room] + ".", 3.0)
    elif map_destination_room >= 0:
        var route := _find_room_path(room, map_destination_room)
        if route.size() > 1:
            _say("СЛЕДУЮЩАЯ ДВЕРЬ: " + ROOM_NAMES[route[1]] + ".", 2.5)
        else:
            map_destination_room = -1
            _say(ROOM_NAMES[room] + " — " + ROOM_HINTS[room], 3.0)
    else:
        _say(ROOM_NAMES[room] + " — " + ROOM_HINTS[room], 3.0)
    if day_mode:
        _save_progress()

func _finish_night() -> void:
    night_clock = 0.0
    var completed_night := night
    night += 1
    day_quest_done = false
    day_intro_pending = night <= 6
    commute_active = false
    sleep_transition_timer = 0.0
    commute_scare_stage = 0
    commute_scare_flash = 0.0
    commute_pause_timer = 0.0
    power = 100.0
    psyche = minf(100.0, psyche + 22.0)
    fatigue = maxf(0.0, fatigue - 28.0)
    meal_used_this_night = false
    medicine_used_this_night = false
    left_shutter = false
    right_shutter = false
    generator_on = false
    fuel = 0.0
    _save_progress()
    if night > 6:
        night = 7
        _start_hopper_finale()
    else:
        _set_music("dawn_theme")
        _say("РАССВЕТ. СМЕНА %d ПЕРЕЖИТА." % completed_night, 5.0)
        room = 0
        _begin_story("day_%d" % completed_night)
        var route_starts := [1, 2, 4, 5, 1]
        _schedule_office_cleanup()
        for i in range(5):
            enemy_room[i] = route_starts[i]
            enemy_cooldown[i] = 12.0 + float(i) * 3.0
        _reset_mascot_ai()

func _start_hopper_finale() -> void:
    _set_music("finale_theme")
    finale_active = true
    finale_clock = 0.0
    story_panel.position = Vector2(18, 129)
    story_panel.size = Vector2(284, 47)
    story_speaker.size = Vector2(270, 11)
    story_text.size = Vector2(270, 28)
    story_chapter = "hopper_finale"
    story_lines = [
        {"speaker":"АРКАДИЙ ХОППЕР","text":"Шесть ночей. И ты всё ещё думаешь, что выбрался из моей компании?"},
        {"speaker":"ИВАН","text":"Сними костюм, Аркадий. Он разваливается."},
        {"speaker":"АРКАДИЙ ХОППЕР","text":"Ты ничего не понимаешь. Он всегда меня защищал."},
        {"speaker":"БОРИС","text":"Иван! Отойди от него! Сейчас же!"},
        {"speaker":"АРКАДИЙ ХОППЕР","text":"Ты должен был остаться в архиве, Борис."},
        {"speaker":"БОРИС","text":"Я больше не буду молчать. Иван, беги!"},
        {"speaker":"ИВАН","text":"БОРИС, НЕТ!"},
        {"speaker":"СИСТЕМА","text":"КАМЕРА ЗАФИКСИРОВАЛА НАПАДЕНИЕ. СОТРУДНИК БОРИС НЕ ПОДАЁТ ПРИЗНАКОВ ДВИЖЕНИЯ."},
        {"speaker":"АРКАДИЙ ХОППЕР","text":"Теперь никто не помешает мне закончить начатое."},
        {"speaker":"СИСТЕМА","text":"ВНИМАНИЕ: НАРУШЕНА ФИКСАЦИЯ SPRINGLOCK. НЕМЕДЛЕННО ПОКИНЬТЕ КОСТЮМ."},
        {"speaker":"АРКАДИЙ ХОППЕР","text":"Нет... нет, только не сейчас. Держись... держись!"},
        {"speaker":"СИСТЕМА","text":"КРИТИЧЕСКИЙ ОТКАЗ МЕХАНИЗМА. АВАРИЙНАЯ ПРОЦЕДУРА НЕВОЗМОЖНА."},
        {"speaker":"ИВАН","text":"Аркадий?.."},
        {"speaker":"СИСТЕМА","text":"СОТРУДНИК АРКАДИЙ ХОППЕР НЕ ОБНАРУЖЕН. СМЕНА ЗАВЕРШЕНА."}
    ]
    if evidence_collected and bathroom_body_found and park_clue_collected and old_store_searched and home_letter_read and cafe_clue_heard and spare_parts_taken and location_objectives.count(false) == 0 and tasks_done >= task_total:
        ending_kind = "secret"
        story_lines.append_array([
            {"speaker":"АСЯ","text":"Иван, посмотри на архивную запись. Ты не новый сотрудник. Ты — андроид, созданный Аркадием Хоппером в рамках секретного проекта."},
            {"speaker":"ИВАН","text":"Значит, Аркадий создал меня... и всё это время скрывал правду?"},
            {"speaker":"ТЕРМИНАЛ","text":"NPC UNIT 13F. СЦЕНАРИЙ ЗАВЕРШЁН. ПЕРЕЗАПУСТИТЬ?"},
            {"speaker":"АСЯ","text":"Теперь ты знаешь правду. Не дай им запустить это снова."}
        ])
    elif evidence_collected:
        ending_kind = "standard"
        story_lines.append_array([
            {"speaker":"ИВАН","text":"Протокол сохранён. Я больше не позволю компании скрывать то, что здесь произошло."},
            {"speaker":"СИСТЕМА","text":"АВАРИЙНЫЙ ЛИФТ РАЗБЛОКИРОВАН."},
            {"speaker":"ИВАН","text":"Пора уходить. Если снаружи ещё остался хоть кто-то."}
        ])
    else:
        ending_kind = "bad"
        story_lines.append_array([
            {"speaker":"СИСТЕМА","text":"ПРОТОКОЛ НЕ НАЙДЕН. ДОКАЗАТЕЛЬСТВА НЕ ПОДТВЕРЖДЕНЫ."},
            {"speaker":"СИСТЕМА","text":"ЭВАКУАЦИЯ ОТМЕНЕНА. СОТРУДНИКУ НАЗНАЕТСЯ СЛЕДУЮЩАЯ СМЕНА."},
            {"speaker":"ИВАН","text":"Нет... дверь не открывается."}
        ])
    # A final signal is present in every ending. Its sender remains unknown.
    story_lines.append_array([
        {"speaker":"ТЕРМИНАЛ","text":"ВНЕШНИЙ УЗЕЛ H-01: ПОЛУЧЕН ПАКЕТ, ОТПРАВЛЕННЫЙ ПОСЛЕ ПОЖАРА."},
        {"speaker":"НЕИЗВЕСТНЫЙ ГОЛОС","text":"АРКАДИЙ НЕ ВЕРНУЛСЯ В МАГАЗИН. НО ОН НЕ БЫЛ ПОСЛЕДНИМ, КТО ЗНАЛ КОД."},
        {"speaker":"ТЕРМИНАЛ","text":"ИСТОЧНИК СИГНАЛА НЕ ОПРЕДЕЛЁН. КООРДИНАТЫ УДАЛЕНЫ."}
    ])
    story_index = 0
    story_active = true
    story_panel.visible = true
    _advance_story()
    _play_sound("alarm.wav")

func _die(index: int) -> void:
    last_death_index = clampi(index, 0, 4)
    dead = true
    jumpscare_time = 1.15
    jumpscare_variant = randf()
    _set_music("chase_theme")
    _play_positioned_sound("mascot_" + ["bublik", "miss_murr", "madam_saldo", "ping", "hopper"][index] + "_jumpscare.wav",
        Vector2(enemy_x[index], enemy_y[index]), mascot_voice_players[index])
    _play_sound("jumpscare_sting.wav")
    _say("%s НАШЁЛ ВАС." % MASCOTS[index], 999.0)

func _save_progress() -> void:
    if incompatible_save_detected:
        return
    var data := {
        "save_version": 4,
        "night": night,
        "clues": clues,
        "tasks_done": tasks_done,
        "canisters": canisters,
        "canister_pickups": canister_pickups,
        "evidence_collected": evidence_collected,
        "bathroom_body_found": bathroom_body_found,
        "park_clue_collected": park_clue_collected,
        "location_objectives": location_objectives,
        "objective_stage": objective_stage,
        "cleanup_event_checked": cleanup_event_checked,
        "cleanup_active": cleanup_active,
        "cleanup_deadline": cleanup_deadline,
        "cleanup_spots": cleanup_spots,
        "cleanup_spots_total": cleanup_spots_total,
        "cleanup_event_due": cleanup_event_due,
        "power": power,
        "psyche": psyche,
        "fatigue": fatigue,
        "meal_used_this_night": meal_used_this_night,
        "medicine_used_this_night": medicine_used_this_night,
        "flashlight_owned": flashlight_owned,
        "tablet_owned": tablet_owned,
        "readable_notes": readable_notes,
        "selected_note_index": selected_note_index,
        "home_letter_read": home_letter_read,
        "cafe_clue_heard": cafe_clue_heard,
        "spare_parts_taken": spare_parts_taken,
        "old_store_searched": old_store_searched,
        "day_quest_done": day_quest_done,
        "day_mode": day_mode,
        "day_intro_pending": day_intro_pending,
        "commute_active": commute_active,
        "day_room": room if day_mode else 16,
        "day_player_x": player_x if day_mode or commute_active else 160.0,
        "day_player_y": player_y if day_mode or commute_active else 143.0
    }
    var file := FileAccess.open("user://pererabotka_save.json", FileAccess.WRITE)
    if file != null:
        file.store_string(JSON.stringify(data))

func _load_progress() -> void:
    if not FileAccess.file_exists("user://pererabotka_save.json"):
        _schedule_office_cleanup()
        return
    var file := FileAccess.open("user://pererabotka_save.json", FileAccess.READ)
    if file == null:
        return
    var parser := JSON.new()
    if parser.parse(file.get_as_text()) != OK or not (parser.data is Dictionary):
        return
    var data: Dictionary = parser.data
    var save_version := int(data.get("save_version", 1))
    if save_version > 4:
        incompatible_save_detected = true
        return
    home_letter_read = bool(data.get("home_letter_read", false))
    cafe_clue_heard = bool(data.get("cafe_clue_heard", false))
    spare_parts_taken = bool(data.get("spare_parts_taken", false))
    old_store_searched = bool(data.get("old_store_searched", false))
    day_quest_done = bool(data.get("day_quest_done", false))
    day_mode = bool(data.get("day_mode", false))
    day_intro_pending = bool(data.get("day_intro_pending", false))
    commute_active = bool(data.get("commute_active", false))
    if day_mode or commute_active:
        var restored_day_room := int(data.get("day_room", 16))
        room = restored_day_room if day_mode and restored_day_room in [4, 16, 17, 18] else 16
        player_x = clampf(float(data.get("day_player_x", 160.0 if day_mode else 18.0)), 13.0, 307.0)
        player_y = clampf(float(data.get("day_player_y", 143.0)), 105.0, 143.0)
    night = clampi(int(data.get("night", 1)), 1, 7)
    clues = maxi(0, int(data.get("clues", 0)))
    tasks_done = maxi(0, int(data.get("tasks_done", 0)))
    canisters = clampi(int(data.get("canisters", 0)), 0, 2)
    var saved_pickups: Array = data.get("canister_pickups", [false, false]) if data.get("canister_pickups", [false, false]) is Array else [false, false]
    canister_pickups = [bool(saved_pickups[0]) if saved_pickups.size() > 0 else false, bool(saved_pickups[1]) if saved_pickups.size() > 1 else false]
    evidence_collected = bool(data.get("evidence_collected", false))
    bathroom_body_found = bool(data.get("bathroom_body_found", false))
    park_clue_collected = bool(data.get("park_clue_collected", false))
    var saved_objectives: Array = data.get("location_objectives", []) if data.get("location_objectives", []) is Array else []
    location_objectives = []
    for objective_index in range(10):
        location_objectives.append(bool(saved_objectives[objective_index]) if objective_index < saved_objectives.size() else false)
    var saved_stages: Array = data.get("objective_stage", []) if data.get("objective_stage", []) is Array else []
    objective_stage = []
    for stage_index in range(10):
        objective_stage.append(clampi(int(saved_stages[stage_index]), 0, 2) if stage_index < saved_stages.size() else (2 if location_objectives[stage_index] else 0))
    cleanup_event_checked = bool(data.get("cleanup_event_checked", false))
    cleanup_active = bool(data.get("cleanup_active", false))
    cleanup_deadline = maxf(0.0, float(data.get("cleanup_deadline", 0.0)))
    cleanup_event_due = float(data.get("cleanup_event_due", -1.0))
    cleanup_spots = []
    var saved_cleanup: Array = data.get("cleanup_spots", [false, false, false]) if data.get("cleanup_spots", [false, false, false]) is Array else [false, false, false]
    for spot_index in range(3):
        cleanup_spots.append(bool(saved_cleanup[spot_index]) if spot_index < saved_cleanup.size() else false)
    cleanup_spots_total = clampi(int(data.get("cleanup_spots_total", 0)), 0, 3)
    power = clampf(float(data.get("power", 100.0)), 0.0, 100.0)
    psyche = clampf(float(data.get("psyche", 100.0)), 0.0, 100.0)
    fatigue = clampf(float(data.get("fatigue", 0.0)), 0.0, 100.0)
    meal_used_this_night = bool(data.get("meal_used_this_night", false))
    medicine_used_this_night = bool(data.get("medicine_used_this_night", false))
    flashlight_owned = bool(data.get("flashlight_owned", false))
    tablet_owned = bool(data.get("tablet_owned", false))
    readable_notes.clear()
    var saved_notes: Array = data.get("readable_notes", []) if data.get("readable_notes", []) is Array else []
    for saved_note in saved_notes:
        if saved_note is Dictionary and not str(saved_note.get("id", "")).is_empty():
            readable_notes.append({"id": str(saved_note.get("id", "")), "title": str(saved_note.get("title", "ЗАПИСЬ")), "body": str(saved_note.get("body", ""))})
    selected_note_index = clampi(int(data.get("selected_note_index", maxi(0, readable_notes.size() - 1))), 0, maxi(0, readable_notes.size() - 1))
    if not data.has("cleanup_event_due"):
        _schedule_office_cleanup()

func _restart_or_next() -> void:
    if won:
        night = 1
        clues = 0
        tasks_done = 0
        canisters = 0
        canister_pickups = [false, false]
        evidence_collected = false
        bathroom_body_found = false
        park_clue_collected = false
        location_objectives = [false, false, false, false, false, false, false, false, false, false]
        objective_stage = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        flashlight_owned = false
        tablet_owned = false
        flashlight = false
        _save_progress()
    dead = false
    won = false
    finale_active = false
    story_panel.position = Vector2(30, 101)
    story_panel.size = Vector2(260, 48)
    story_speaker.size = Vector2(245, 11)
    story_text.size = Vector2(245, 28)
    night_clock = 0.0
    power = 100.0
    psyche = 100.0
    fatigue = 0.0
    meal_used_this_night = false
    medicine_used_this_night = false
    fuel = 0.0
    generator_on = false
    left_shutter = false
    right_shutter = false
    threat = 0.0
    flashlight = false
    camera_mode = false
    map_open = false
    inventory_open = false
    watch_open = false
    in_locker = false
    paused = false
    room = 0
    player_x = 160.0
    player_y = 143.0
    var route_starts := [1, 2, 4, 5, 1]
    for i in range(5):
        enemy_room[i] = route_starts[i]
        enemy_x[i] = [25.0, 280.0, 145.0, 70.0, 250.0][i]
        enemy_y[i] = [125.0, 117.0, 133.0, 121.0, 128.0][i]
        enemy_facing[i] = [1, -1, 1, -1, 1][i]
        enemy_cooldown[i] = 12.0 + float(i) * 3.0
    _reset_mascot_ai()
    _set_room_ambience()
    _save_progress()
    _say("СМЕНА %d. ДЕРЖИТЕСЬ." % night, 4.0)

func _meter_text(value: float) -> String:
    var filled := clampi(int(round(value / 10.0)), 0, 10)
    return "[" + "|".repeat(filled) + "·".repeat(10 - filled) + "]"

func _say(text: String, duration: float) -> void:
    message = text
    message_time = duration
    if message_label:
        message_label.text = text

func _room_route_hint(room_id: int) -> String:
    var hints := {
        0: "КОРИДОР — СЛЕВА; ШКАФЧИК — СПРАВА",
        1: "E У КРАЯ: ОФИС / РЕСЕПШЕН / АРХИВ / ТУАЛЕТ / СТОЛОВАЯ / ПАРК / ЦЕХ",
        2: "ЦЕХ: СЛЕВА — КОРИДОР; СПРАВА — ГЕНЕРАТОРНАЯ; ЦЕНТР — КАНИСТРЫ",
        3: "ТУАЛЕТ: СЛЕВА — КОРИДОР; СПРАВА — МЕДПУНКТ",
        4: "ПАРК: СЛЕВА — КОРИДОР; ОСМОТРИТЕ СЛЕДЫ",
        5: "ГЕНЕРАТОРНАЯ: СЛЕВА — ЦЕХ; СПРАВА — ТУННЕЛЬ; E — ЗАПУСК",
        6: "РЕСЕПШЕН: СЛЕВА — КОРИДОР/АРХИВ; СПРАВА — ОХРАНА; ЦЕНТР — СТОЛОВАЯ",
        7: "АРХИВ: СЛЕВА — РЕСЕПШЕН; СПРАВА — РАЗДЕВАЛКА; ЦЕНТР — ПОГРУЗКА",
        8: "ОХРАНА: СЛЕВА — РЕСЕПШЕН; СПРАВА — СТОЛОВАЯ; ЦЕНТР — СКЛАД",
        9: "СТОЛОВАЯ: СЛЕВА — РЕСЕПШЕН/РАЗДЕВАЛКА; СПРАВА — МЕДПУНКТ",
        10: "РАЗДЕВАЛКА: СЛЕВА — АРХИВ/СТОЛОВАЯ; СПРАВА — ПОГРУЗКА/МЕДПУНКТ",
        11: "МЕДПУНКТ: СЛЕВА — ТУАЛЕТ/СТОЛОВАЯ; СПРАВА — РАЗДЕВАЛКА/СКЛАД",
        12: "ПОГРУЗКА: СЛЕВА — АРХИВ/РАЗДЕВАЛКА; СПРАВА — СКЛАД/ТУННЕЛЬ",
        13: "СКЛАД: СЛЕВА — ОХРАНА/МЕДПУНКТ; СПРАВА — ПОГРУЗКА/ТУННЕЛЬ",
        14: "ТУННЕЛЬ: СЛЕВА — ГЕНЕРАТОРНАЯ; СПРАВА — КРЫША",
        15: "КРЫША: СЛЕВА И СПРАВА — ВОЗВРАТ В ТУННЕЛЬ"
    }
    return str(hints.get(room_id, "A/D — ДВИЖЕНИЕ; E — ДЕЙСТВИЕ"))

func _update_labels() -> void:
    if status_label == null:
        return
    status_label.text = ("CCTV CAM %02d  %s\nПСИХИКА %s %02d%%  УСТАЛОСТЬ %s %02d%%" % [camera_channel, ROOM_NAMES[_camera_room_for_channel(camera_channel)], _meter_text(psyche), int(psyche), _meter_text(fatigue), int(fatigue)]) if camera_mode else "СМЕНА %d/6  ЭНЕРГИЯ %02d%%  %s\nПСИХИКА %s %02d%%   УСТАЛОСТЬ %s %02d%%" % [mini(night, 6), int(power), ROOM_NAMES[room], _meter_text(psyche), int(psyche), _meter_text(fatigue), int(fatigue)]
    status_label.visible = not intro_active
    message_label.visible = not intro_active
    prompt_label.visible = true
    if intro_active:
        prompt_label.text = "ЭКСКУРСИЯ ПРОДОЛЖАЕТСЯ... ВНИМАТЕЛЬНО СМОТРИТЕ ПО СТОРОНАМ"
    elif not started:
        prompt_label.text = "НАЖМИТЕ НАЧАТЬ СМЕНУ"
    elif story_active:
        prompt_label.text = "ЗАПИСЬ ВОСПРОИЗВОДИТСЯ..."
    elif dead:
        prompt_label.text = "НАЖМИТЕ E ДЛЯ ПОВТОРА"
    elif newspaper_ending_active:
        prompt_label.text = "КОНЕЦ ПЕРВОЙ ЧАСТИ  /  СИГНАЛ НЕ ОТСЛЕЖЕН"
    elif won:
        prompt_label.text = "ИСТОРИЯ ПРОДОЛЖАЕТСЯ... НАЖМИТЕ E"
    elif boris_call_stage == 1:
        prompt_label.text = "ВХОДЯЩИЙ ЗВОНОК: Q / E — ОТВЕТИТЬ"
    elif boris_call_stage == 2:
        prompt_label.text = "СЛУЖЕБНЫЙ ЗВОНОК: ЗАПИСЬ ВОСПРОИЗВОДИТСЯ..."
    elif paused:
        prompt_label.text = "ПАУЗА — E: ПРОДОЛЖИТЬ"
    elif map_open:
        prompt_label.text = "ПЛАНШЕТ: ВЫБЕРИТЕ ЦЕЛЬ. ПЕРЕХОДЫ ТОЛЬКО ЧЕРЕЗ ДВЕРИ; КАСАНИЕ ТЕКУЩЕЙ — СБРОС МАРШРУТА"
    elif camera_mode:
        prompt_label.text = "КАМЕРЫ: ВЕРХНИЕ НОМЕРА — ВЫБОР / ◀ ▶ — ПЕРЕКЛЮЧИТЬ / C — ВЫЙТИ"
    elif room == 0 and not (flashlight_owned and tablet_owned):
        prompt_label.text = "НАЙДИТЕ СВОЙ ШКАФЧИК СПРАВА И ЗАБЕРИТЕ СНАРЯЖЕНИЕ"
    elif room == 0 and cleanup_active:
        prompt_label.text = "УБОРКА: НАЖМИТЕ E У МУСОРА  (%d/%d)  %02dС" % [cleanup_spots_total - _cleanup_remaining(), cleanup_spots_total, ceili(cleanup_deadline)]
    elif room == 0:
        prompt_label.text = "A/D — ХОДЬБА  SHIFT/БЕГ — УСКОРИТЬСЯ  E — ДЕЙСТВИЕ  F — ФОНАРЬ  Q — ЧАСЫ"
    elif room == 10 and _can_hide_at_current_position():
        prompt_label.text = "E — СПРЯТАТЬСЯ В ШКАФЧИКЕ H-04"
    elif room >= 6 and room <= 15 and not location_objectives[room - 6]:
        var task_idx := room - 6
        var task_names := ["РЕСЕПШЕН: ТЕРМИНАЛ", "АРХИВ: ЛИЧНОЕ ДЕЛО", "ОХРАНА: ЗАПИСЬ КАМЕРЫ", "СТОЛОВАЯ: ЗАПИСКА", "РАЗДЕВАЛКА: ШКАФЧИК", "МЕДПУНКТ: КАРТА ОСМОТРА", "ПОГРУЗОЧНАЯ: НАКЛАДНАЯ", "СКЛАД: ДЕТАЛЬ H-01", "ТУННЕЛЬ: АВАРИЙНЫЙ ЩИТОК", "КРЫША: РАЦИЯ"]
        var stage_hint := "ПОДОЙДИТЕ К ЛЕВОМУ КРАЮ" if objective_stage[task_idx] == 0 else "ПЕРЕЙДИТЕ К ПРАВОМУ КРАЮ"
        prompt_label.text = "%s / %s — E" % [task_names[task_idx], stage_hint]
    elif room == 3:
        prompt_label.text = "E — ОСМОТРЕТЬ ЗЕРКАЛО / УЛИКУ  |  " + _room_route_hint(room)
    elif room == 9:
        prompt_label.text = "E У СТОЙКИ — ПЕРЕКУСИТЬ  |  " + _room_route_hint(room)
    elif room == 11:
        prompt_label.text = "E У ШКАФЧИКА — ВОССТАНОВИТЬ ПСИХИКУ  |  " + _room_route_hint(room)
    else:
        prompt_label.text = _room_route_hint(room) + "  |  A/D ИЛИ ◀ ▶ — ИДТИ  SHIFT/БЕГ — БЫСТРЕЕ  E — ДЕЙСТВИЕ  M — КАРТА"

func _draw() -> void:
    if not started:
        _draw_menu_backdrop()
        if gallery_open:
            _draw_character_gallery_art()
        return
    if newspaper_ending_active:
        _draw_newspaper_ending()
    elif finale_active:
        _draw_finale_scene()
    else:
        _draw_room()
    if commute_active:
        _draw_commute_scare()
    if intro_active:
        _draw_intro_sequence()
        return
    if story_active:
        _draw_dialogue_portrait(story_speaker.text, 2, 102)
    if camera_mode:
        _draw_camera_feed()
    if map_open:
        _draw_map()
    if inventory_open:
        _draw_inventory()
    if watch_open and started and not intro_active and not story_active and not dead and not won:
        _draw_wristwatch()
    if boris_call_stage > 0 and started and not intro_active and not dead and not won:
        _draw_boris_call_overlay()
    if paused:
        draw_rect(Rect2(0, 0, W, H), Color("#030608e8"))
        _pixel_text("ПАУЗА", 140, 78, Color("#e1d5bd"))
        _pixel_text("E — ПРОДОЛЖИТЬ", 112, 98, Color("#92978f"))
    if dead:
        draw_rect(Rect2(0, 0, W, H), Color("#120707e8"))
        _draw_jumpscare()
        _pixel_text("СМЕНА ПРЕРВАНА", 105, 18, Color("#e5c4ad"))
    if won and not newspaper_ending_active:
        draw_rect(Rect2(0, 0, W, H), Color("#071014e8"))
        _pixel_text("КОНЦОВКА: " + ("СЕКРЕТНАЯ" if ending_kind == "secret" else "СТАНДАРТНАЯ" if ending_kind == "standard" else "ПЛОХАЯ"), 78, 83, Color("#d2c4aa"))

func _draw_wristwatch() -> void:
    # Time is deliberately hidden everywhere else: Ivan must raise his wrist to check it.
    var remaining := maxf(0.0, NIGHT_LENGTH - night_clock)
    var total_seconds := ceili(remaining)
    var minutes := int(total_seconds / 60)
    var seconds := total_seconds % 60
    var urgency := clampf(1.0 - remaining / NIGHT_LENGTH, 0.0, 1.0)
    var glow := 0.10 + 0.06 * absf(sin(ambience_clock * 2.2))
    draw_rect(Rect2(0, 0, W, H), Color("#030609", 0.68))
    # Forearm enters from the lower edge; watch face is the only readable clock.
    draw_polygon(PackedVector2Array([Vector2(70, 180), Vector2(105, 180), Vector2(184, 70), Vector2(164, 54)]), PackedColorArray([Color("#272a28"), Color("#37342e"), Color("#a1876c"), Color("#806953")]))
    draw_polygon(PackedVector2Array([Vector2(79, 180), Vector2(101, 180), Vector2(177, 72), Vector2(163, 63)]), PackedColorArray([Color("#4a4036"), Color("#554638"), Color("#b09072"), Color("#94785f")]))
    # Dark worn strap and metal case.
    draw_polygon(PackedVector2Array([Vector2(130, 111), Vector2(165, 133), Vector2(193, 91), Vector2(162, 68)]), PackedColorArray([Color("#171d1d"), Color("#252b29"), Color("#171d1d"), Color("#111719")]))
    draw_polygon(PackedVector2Array([Vector2(136, 99), Vector2(165, 119), Vector2(187, 87), Vector2(159, 68)]), PackedColorArray([Color("#6b604e"), Color("#85765e"), Color("#5b5143"), Color("#75664f")]))
    draw_rect(Rect2(148, 77, 34, 29), Color("#090f11"))
    draw_rect(Rect2(148, 77, 34, 29), Color("#b2a17e"), false, 2.0)
    draw_rect(Rect2(152, 81, 26, 21), Color("#172a2b"))
    draw_rect(Rect2(155, 84, 20, 15), Color("#071315"))
    draw_rect(Rect2(157, 86, 16, 2), Color("#668d7e", 0.55))
    var digits := "%02d:%02d" % [minutes, seconds]
    _pixel_text(digits, 155, 96, Color("#d7e4c9") if urgency < 0.82 else Color("#e08a70"))
    if boris_call_stage == 1:
        _pixel_text("ЗВОНОК", 153, 73, Color("#e6ad76"))
    elif boris_call_stage == 2:
        _pixel_text("СВЯЗЬ", 155, 73, Color("#a8d2a8"))
    draw_circle(Vector2(179, 91), 1.5, Color("#a9c8a4", 0.65 + glow))
    draw_line(Vector2(140, 111), Vector2(190, 75), Color("#c2a77e", 0.28), 1)
    _pixel_text("ОСТАЛОСЬ ДО 06:00", 106, 34, Color("#b8b6a8"))
    _pixel_text("Q / ⌚ — ОПУСТИТЬ РУКУ", 91, 151, Color("#a7aaa0"))
    if remaining <= 60.0:
        draw_rect(Rect2(104, 41, 112, 2), Color("#8f332d", 0.45 + glow))

func _draw_finale_scene() -> void:
    # A dedicated pixel-art service-bay sequence for Arkady Hopper's springlock failure.
    var stage := clampi(story_index - 1, 0, 13)
    var pulse := 0.5 + 0.5 * sin(finale_clock * 5.2)
    draw_rect(Rect2(0, 0, W, H), Color("#101619"))
    draw_rect(Rect2(0, 0, W, 18), Color("#080d10"))
    draw_rect(Rect2(0, 136, W, 44), Color("#252522"))
    for x in range(0, W, 20):
        draw_line(Vector2(x, 137), Vector2(x + 12, 180), Color("#35352e"), 1)
    for x in [22, 58, 264, 298]:
        draw_rect(Rect2(x, 20, 5, 116), Color("#343a38"))
        draw_rect(Rect2(x + 1, 20, 2, 116), Color("#59615b"))
    draw_rect(Rect2(20, 31, 76, 91), Color("#171f20"))
    draw_rect(Rect2(24, 35, 68, 83), Color("#242d2b"))
    draw_rect(Rect2(29, 40, 58, 73), Color("#111719"))
    _pixel_text("SERVICE BAY", 32, 52, Color("#9b9d8e"))
    _pixel_text("EXIT LOCKED", 31, 105, Color("#9c4a40"))
    draw_rect(Rect2(240, 42, 68, 82), Color("#202827"))
    draw_rect(Rect2(245, 48, 58, 48), Color("#071313"))
    draw_rect(Rect2(249, 52, 50, 39), Color("#243b37"))
    draw_rect(Rect2(249, 52, 50, 2), Color("#7d9a85"))
    if stage >= 6:
        _pixel_text("EMPLOYEE", 253, 65, Color("#c4d2bd"))
        _pixel_text("NOT FOUND", 251, 77, Color("#e17c69"))
        _pixel_text("SHIFT CLOSED", 251, 88, Color("#c4d2bd"))
    else:
        _pixel_text("SPRINGLOCK", 251, 67, Color("#d0bd91"))
        _pixel_text("FAULT 07", 256, 80, Color("#df6658"))
    draw_rect(Rect2(149, 24, 22, 5), Color("#6a6250"))
    draw_rect(Rect2(156, 29, 8, 8), Color("#b38d59"))
    draw_colored_polygon(PackedVector2Array([Vector2(130, 35), Vector2(190, 35), Vector2(225, 133), Vector2(95, 133)]), Color(0.86, 0.68, 0.42, 0.055))
    # Red emergency beacon and its slow pulse.
    draw_rect(Rect2(108, 27, 14, 8), Color("#4b2824"))
    draw_circle(Vector2(115, 25), 5, Color("#e45d4d", 0.55 + pulse * 0.4))
    if stage >= 3 and stage <= 5 and int(finale_clock * 9.0) % 3 == 0:
        draw_rect(Rect2(0, 18, W, 118), Color(0.42, 0.025, 0.02, 0.12 + pulse * 0.12))
    var shake := sin(finale_clock * 31.0) * (1.8 if stage >= 3 and stage <= 5 else 0.35)
    var hx := 164.0 + shake
    if stage < 11:
        var head_y := 61.0 if stage < 10 else 83.0
        var torso_y := 83.0 if stage < 4 else 105.0
        draw_rect(Rect2(hx - 13, torso_y, 26, 34), Color("#514943"))
        draw_rect(Rect2(hx - 17, torso_y + 4, 8, 25), Color("#332e2b"))
        draw_rect(Rect2(hx + 9, torso_y + 4, 8, 25), Color("#332e2b"))
        draw_rect(Rect2(hx - 11, torso_y + 31, 9, 25), Color("#292725"))
        draw_rect(Rect2(hx + 2, torso_y + 31, 9, 25), Color("#292725"))
        draw_rect(Rect2(hx - 15, head_y, 30, 27), Color("#3d3833"))
        draw_rect(Rect2(hx - 12, head_y + 3, 24, 21), Color("#62564c"))
        draw_rect(Rect2(hx - 10, head_y + 8, 7, 8), Color("#080a0b"))
        draw_rect(Rect2(hx + 3, head_y + 8, 7, 8), Color("#080a0b"))
        draw_rect(Rect2(hx - 8, head_y + 10, 2, 2), Color("#e5dfcc"))
        draw_rect(Rect2(hx + 5, head_y + 10, 2, 2), Color("#e5dfcc"))
        draw_rect(Rect2(hx - 12, head_y - 19, 8, 22), Color("#37312e"))
        draw_rect(Rect2(hx + 4, head_y - 24, 8, 27), Color("#37312e"))
        draw_rect(Rect2(hx - 10, head_y - 17, 4, 17), Color("#79675a"))
        draw_rect(Rect2(hx + 6, head_y - 21, 4, 20), Color("#79675a"))
        draw_rect(Rect2(hx - 5, torso_y + 3, 10, 5), Color("#8f2829"))
        draw_rect(Rect2(hx - 2, torso_y + 3, 4, 5), Color("#d6aa8c"))
        draw_rect(Rect2(hx + 7, torso_y + 14, 8, 10), Color("#a89b7b"))
        draw_rect(Rect2(hx + 8, torso_y + 15, 6, 8), Color("#34302a"))
        draw_line(Vector2(hx - 10, torso_y + 12), Vector2(hx - 4, torso_y + 27), Color("#a49b85"), 2)
        draw_line(Vector2(hx + 10, torso_y + 12), Vector2(hx + 5, torso_y + 27), Color("#a49b85"), 2)
        if stage >= 3:
            for spark in range(5):
                var sx := hx - 17.0 + float((spark * 13 + int(finale_clock * 17.0)) % 35)
                var sy := torso_y + 12.0 + float((spark * 7) % 19)
                draw_line(Vector2(sx, sy), Vector2(sx + sin(finale_clock * 18.0 + spark) * 5.0, sy - 5.0), Color("#e7ad62"), 1)
            draw_rect(Rect2(hx - 5, torso_y + 13, 10, 4), Color("#b5a68b"))
            draw_rect(Rect2(hx - 2, torso_y + 11, 4, 8), Color("#292a27"))
    else:
        # The suit collapses onto the floor; no gore, only the empty costume and broken hardware.
        draw_set_transform(Vector2(hx, 130), -0.12, Vector2(1.0, 0.72))
        draw_rect(Rect2(-31, -13, 57, 25), Color("#4a4039"))
        draw_rect(Rect2(17, -25, 28, 27), Color("#51483f"))
        draw_rect(Rect2(21, -19, 18, 14), Color("#171a1a"))
        draw_rect(Rect2(-26, -8, 12, 8), Color("#2a2825"))
        draw_rect(Rect2(-7, -17, 10, 5), Color("#8f2829"))
        draw_rect(Rect2(-34, -26, 9, 28), Color("#36312e"))
        draw_rect(Rect2(-39, -25, 5, 18), Color("#77665a"))
        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
        draw_line(Vector2(hx - 8, 116), Vector2(hx - 20, 107), Color("#a79c83"), 2)
        draw_line(Vector2(hx + 1, 117), Vector2(hx + 15, 108), Color("#a79c83"), 2)
        draw_rect(Rect2(hx + 8, 111, 8, 5), Color("#b7a987"))
        if stage >= 6:
            draw_rect(Rect2(hx + 16, 105, 8, 4), Color("#111617"))
            _pixel_text("ARKADY HOPPER", 130, 151, Color("#b8aa8e"))
    if stage >= 9 and stage <= 10:
        _pixel_text("SPRINGLOCK FAILURE", 105, 42, Color("#e27b68"))
        _pixel_text("LEAVE THE SUIT", 118, 54, Color("#c6b99f"))
    elif stage >= 11:
        _pixel_text("SUIT EMPTY", 135, 42, Color("#d1c4a8"))
    else:
        _pixel_text("ARKADY HOPPER", 126, 42, Color("#c4b79e"))
    _pixel_text("HOPPER INC. / SERVICE LEVEL", 8, 12, Color("#9c9b8b"))
    if stage >= 10:
        _pixel_text("MECHANICAL FAILURE", 111, 93, Color("#d86a5b"))
    # Boris steps into frame, then is struck down in front of Ivan; the depiction stays non-graphic.
    if stage >= 3 and stage <= 6:
        _draw_boris_finale_figure(103.0, 132.0, false)
        if stage >= 5:
            draw_line(Vector2(142, 78), Vector2(119, 103), Color("#8f2829"), 5)
    elif stage == 7 or stage == 8:
        _draw_boris_finale_figure(112.0, 139.0, true)
        draw_rect(Rect2(93, 140, 38, 3), Color("#211c1a", 0.75))
    if stage >= 6 and stage <= 8:
        draw_rect(Rect2(0, 18, W, 118), Color("#120809", 0.28 + pulse * 0.12))
    if stage == 7:
        _pixel_text("БОРИС НЕ ДВИГАЕТСЯ", 99, 22, Color("#e0c2ae"))

func _draw_boris_finale_figure(x: float, y: float, fallen: bool) -> void:
    if fallen:
        draw_rect(Rect2(x - 15, y - 10, 32, 9), Color("#303b3b"))
        draw_rect(Rect2(x + 11, y - 13, 13, 13), Color("#b49a7e"))
        draw_rect(Rect2(x - 29, y - 8, 17, 5), Color("#303b3b"))
        draw_rect(Rect2(x + 21, y - 7, 18, 5), Color("#303b3b"))
        draw_rect(Rect2(x - 3, y - 13, 9, 3), Color("#8b2828"))
    else:
        draw_rect(Rect2(x - 10, y - 34, 20, 25), Color("#384448"))
        draw_rect(Rect2(x - 8, y - 48, 16, 15), Color("#b49a7e"))
        draw_rect(Rect2(x - 8, y - 25, 6, 17), Color("#252c2e"))
        draw_rect(Rect2(x + 2, y - 25, 6, 17), Color("#252c2e"))
        draw_rect(Rect2(x - 15, y - 31, 5, 16), Color("#b49a7e"))
        draw_rect(Rect2(x + 10, y - 31, 5, 16), Color("#b49a7e"))

func _draw_newspaper_ending() -> void:
    # Fire aftermath in the background; the final newspaper report is the last thing shown.
    draw_rect(Rect2(0, 0, W, H), Color("#15191a"))
    for i in range(13):
        var fx := float((i * 43 + 17) % W)
        var fy := 30.0 + float((i * 29) % 120)
        draw_colored_polygon(PackedVector2Array([Vector2(fx, fy + 22), Vector2(fx + 7, fy), Vector2(fx + 12, fy + 22)]), Color("#a34d2d", 0.18 + 0.12 * absf(sin(ambience_clock + i))))
    draw_rect(Rect2(14, 8, 292, 164), Color("#c9c1a9"))
    draw_rect(Rect2(18, 12, 284, 156), Color("#e0d8c2"))
    draw_rect(Rect2(18, 12, 284, 156), Color("#4b463d"), false, 2)
    _pixel_text("ГОРОДСКИЕ НОВОСТИ", 88, 23, Color("#27251f"))
    draw_line(Vector2(27, 29), Vector2(293, 29), Color("#49443a"), 1)
    _pixel_text("ПОЖАР В HOPPER INC.", 43, 45, Color("#24221d"))
    _pixel_text("ЗДАНИЕ ЗАКРЫТО ПОСЛЕ НОЧНОГО ПОЖАРА", 31, 58, Color("#3d392f"))
    draw_rect(Rect2(29, 66, 75, 43), Color("#353a37"))
    draw_rect(Rect2(34, 75, 12, 29), Color("#b15a34"))
    draw_rect(Rect2(52, 70, 13, 34), Color("#d18a43"))
    draw_rect(Rect2(72, 79, 10, 25), Color("#8e3f2d"))
    var report_top := "ПРОВЕРКА ПОМЕЩЕНИЙ ЗАВЕРШЕНА:"
    var report_middle := "ВСЕ АНИМАТРОНИКИ НАЙДЕНЫ"
    var report_lower := "МАСКОТ ХОППЕР НЕ ОБНАРУЖЕН."
    var report_footer := "ПРИЧИНА ПОЖАРА УСТАНАВЛИВАЕТСЯ."
    var report_final := "СВИДЕТЕЛЕЙ НЕТ. ДЕЛО ОСТАЁТСЯ ОТКРЫТЫМ."
    match ending_kind:
        "secret":
            report_top = "АРХИВНЫЙ ПРОТОКОЛ ОБНАРУЖЕН:"
            report_middle = "ПРОФИЛЬ ИВАНА НЕ НАЙДЕН"
            report_lower = "ВНЕШНИЙ УЗЕЛ H-01 ОТВЕТИЛ."
            report_footer = "ИСТОЧНИК СИГНАЛА НЕИЗВЕСТЕН."
            report_final = "АРХИВ ЗАПЕЧАТАН. ДЕЛО ОСТАЁТСЯ ОТКРЫТЫМ."
        "standard":
            report_top = "ДОКАЗАТЕЛЬСТВА ПЕРЕДАНЫ КОМИССИИ:"
            report_middle = "ОБЪЕКТ ЗАКРЫТ ДО РАССЛЕДОВАНИЯ"
            report_lower = "МАСКОТ ХОППЕР НЕ ОБНАРУЖЕН."
            report_footer = "ПРОВЕРКА ПРИЧИН ПОЖАРА ПРОДОЛЖАЕТСЯ."
            report_final = "СВИДЕТЕЛИ ДАЮТ ПОКАЗАНИЯ. ДЕЛО ОТКРЫТО."
        "bad":
            report_top = "ЭВАКУАЦИЯ НЕ ПОДТВЕРЖДЕНА:"
            report_middle = "ПРОТОКОЛ НЕ НАЙДЕН"
            report_lower = "СОТРУДНИКИ НЕ ВЫШЛИ НА СВЯЗЬ."
            report_footer = "ПРИЧИНА ПОЖАРА НЕ УСТАНОВЛЕНА."
            report_final = "СВИДЕТЕЛЕЙ НЕТ. ДЕЛО ОСТАЁТСЯ ОТКРЫТЫМ."
    _pixel_text(report_top, 113, 72, Color("#2d2b24"), 178, 2)
    _pixel_text(report_middle, 113, 89, Color("#2d2b24"), 178, 2)
    _pixel_text(report_lower, 31, 121, Color("#6c2d25"), 260, 2)
    draw_line(Vector2(28, 128), Vector2(291, 128), Color("#746b59"), 1)
    _pixel_text(report_footer, 37, 140, Color("#37342c"), 260, 2)
    _pixel_text(report_final, 30, 153, Color("#37342c"), 260, 2)

func _draw_intro_sequence() -> void:
    var fade := clampf(intro_fade, 0.0, 1.0)
    match intro_phase:
        0:
            _draw_intro_phone()
        1:
            _draw_intro_drive()
        2:
            _draw_intro_exterior()
        3:
            _draw_intro_lobby()
        4:
            _draw_intro_night()
    if fade > 0.0:
        draw_rect(Rect2(0, 0, W, H), Color(0.0, 0.0, 0.0, fade * 0.92))
    draw_rect(Rect2(0, 0, W, 17), Color(0.015, 0.025, 0.027, 0.76))
    draw_rect(Rect2(0, H-23, W, 23), Color(0.015, 0.025, 0.027, 0.86))
    var captions := [
        ["ПРЕДЫСТОРИЯ / 18:42", "ИВАН: «Здравствуйте. Я звоню по поводу вакансии ночного техника.»"],
        ["ГОРОД / 19:16", "После короткого разговора Иван направляется к зданию HOPPER INC."],
        ["HOPPER INC. / 19:38", "На фасаде горит только часть окон. Вход уже открыт."],
        ["ПЕРВЫЙ ЭТАЖ / 19:41", "БОРИС: «Иван? Отлично. Я Борис. Пойдёмте, покажу ваше рабочее место.»"],
        ["13-Й ЭТАЖ / 23:59", "Борис заканчивает инструктаж. За дверью остаётся только гул вентиляции."]
    ]
    var cap: Array = captions[clampi(intro_phase, 0, captions.size()-1)]
    _pixel_text(str(cap[0]), 10, 12, Color("#c4ad87"))
    _pixel_text(str(cap[1]), 10, 169, Color("#e0d6c3"))
    _pixel_text("СЦЕНА ПРОДОЛЖАЕТСЯ...", 222, 153, Color("#8f9b91"))

func _draw_intro_phone() -> void:
    # Opening call: a cramped apartment at dusk, framed as a quiet 2D cinematic.
    draw_rect(Rect2(0, 0, W, H), Color("#11191b"))
    draw_rect(Rect2(0, 0, W, 126), Color("#202a2b"))
    draw_rect(Rect2(0, 124, W, 56), Color("#292923"))
    # Old wallpaper seams and water marks.
    for x in range(12, W, 32):
        draw_line(Vector2(x, 20), Vector2(x, 119), Color("#11191a", 0.42), 1)
    for i in range(17):
        var stain_x := float((i * 47 + 13) % W)
        var stain_y := float(26 + (i * 29) % 247)
        draw_rect(Rect2(stain_x, stain_y, 2 + i % 3, 1), Color("#879087", 0.10))

    # Rain-dark window and distant apartment blocks.
    draw_rect(Rect2(17, 26, 105, 78), Color("#080f15"))
    draw_rect(Rect2(17, 26, 105, 78), Color("#080d0e"), false, 3)
    draw_rect(Rect2(22, 31, 95, 68), Color("#172b35"))
    for i in range(7):
        var bx := 24.0 + float(i * 15)
        var bh := 18.0 + float((i * 13) % 28)
        draw_rect(Rect2(bx, 97.0 - bh, 10, bh), Color("#101d24"))
        for wy in range(int(99.0 - bh + 5.0), 96, 9):
            draw_rect(Rect2(bx + 3, float(wy), 2, 2), Color("#b18a58", 0.38 if i % 2 == 0 else 0.16))
    draw_line(Vector2(69, 31), Vector2(69, 99), Color("#39494a"), 2)
    draw_line(Vector2(22, 66), Vector2(117, 66), Color("#39494a"), 2)
    for i in range(13):
        var rx := float((i * 31 + int(intro_clock * 8.0)) % 98) + 22.0
        var ry := float((i * 19 + int(intro_clock * 17.0)) % 65) + 32.0
        draw_line(Vector2(rx, ry), Vector2(rx - 1.0, ry + 5.0), Color("#9cb4b8", 0.28), 1)

    # Narrow bookcase and scattered personal objects establish a lived-in room.
    draw_rect(Rect2(139, 34, 48, 84), Color("#171d1c"))
    draw_rect(Rect2(139, 34, 48, 84), Color("#090e0f"), false, 2)
    for sy in [56.0, 80.0, 104.0]:
        draw_rect(Rect2(143, sy, 40, 2), Color("#6a5842"))
    for i in range(9):
        var book_x := 145.0 + float((i * 13) % 34)
        var book_y := 42.0 + float((i % 3) * 24)
        draw_rect(Rect2(book_x, book_y, 4 + i % 3, 12), [Color("#59645b"), Color("#705044"), Color("#9a805c")][i % 3])
        draw_line(Vector2(book_x + 1, book_y + 2), Vector2(book_x + 1, book_y + 9), Color("#c1ae88", 0.28), 1)

    # A tired wall clock, still ticking before the first shift.
    draw_circle(Vector2(222, 42), 13, Color("#0b1112"))
    draw_circle(Vector2(222, 42), 10, Color("#b9ad91"))
    draw_circle(Vector2(222, 42), 8, Color("#303735"))
    for i in range(12):
        var angle := float(i) * TAU / 12.0
        draw_line(Vector2(222, 42) + Vector2(cos(angle), sin(angle)) * 6.0, Vector2(222, 42) + Vector2(cos(angle), sin(angle)) * 8.0, Color("#d0c3a6"), 1)
    draw_line(Vector2(222, 42), Vector2(218, 37), Color("#d7c6a5"), 1)
    draw_line(Vector2(222, 42), Vector2(228, 44), Color("#d7c6a5"), 1)

    # Desk, paperwork and a small pool of warm lamp light.
    draw_polygon(PackedVector2Array([Vector2(0, 128), Vector2(320, 128), Vector2(320, 180), Vector2(0, 180)]), PackedColorArray([Color("#302b24"), Color("#302b24"), Color("#171a18"), Color("#171a18")]))
    draw_rect(Rect2(12, 129, 296, 5), Color("#66513b"))
    draw_line(Vector2(15, 135), Vector2(304, 135), Color("#a18a67", 0.45), 1)
    draw_rect(Rect2(34, 117, 72, 10), Color("#b6a98d"))
    draw_line(Vector2(40, 120), Vector2(95, 120), Color("#625a4c"), 1)
    draw_line(Vector2(40, 123), Vector2(84, 123), Color("#625a4c"), 1)
    draw_rect(Rect2(220, 91, 8, 39), Color("#242a27"))
    draw_rect(Rect2(207, 87, 34, 6), Color("#4c5148"))
    draw_rect(Rect2(213, 81, 22, 6), Color("#9b835f"))
    draw_circle(Vector2(224, 90), 23, Color("#c49b62", 0.08 + 0.025 * absf(sin(intro_clock * 1.4))))

    # Ivan is seated in profile, phone held to his ear; restrained breathing motion.
    var breath := sin(intro_clock * 1.7) * 1.0
    draw_rect(Rect2(143, 133, 57, 6), Color("#111719"))
    draw_rect(Rect2(151, 100 + breath, 31, 34), Color("#202a2c"))
    draw_rect(Rect2(155, 103 + breath, 23, 25), Color("#344044"))
    draw_rect(Rect2(160, 83 + breath, 17, 20), Color("#9b8067"))
    draw_rect(Rect2(157, 80 + breath, 20, 7), Color("#202526"))
    draw_rect(Rect2(160, 90 + breath, 2, 2), Color("#171b1b"))
    draw_rect(Rect2(171, 90 + breath, 2, 2), Color("#171b1b"))
    draw_rect(Rect2(174, 88 + breath, 5, 11), Color("#987b63"))
    draw_rect(Rect2(145, 105 + breath, 8, 22), Color("#1c2528"))
    draw_rect(Rect2(180, 105 + breath, 8, 22), Color("#1c2528"))
    draw_line(Vector2(181, 91 + breath), Vector2(188, 83 + breath), Color("#987b63"), 3)
    draw_rect(Rect2(184, 74 + breath, 5, 13), Color("#252b2a"))
    draw_rect(Rect2(185, 75 + breath, 3, 8), Color("#c5b18a", 0.75))
    draw_rect(Rect2(155, 115 + breath, 4, 6), Color("#c0ad89", 0.48))

    # Desk phone, curled cable and a dim incoming-call indicator.
    draw_rect(Rect2(196, 128, 38, 12), Color("#111719"))
    draw_rect(Rect2(196, 128, 38, 12), Color("#070b0d"), false, 2)
    draw_rect(Rect2(201, 130, 28, 6), Color("#333b39"))
    draw_rect(Rect2(211, 131, 7, 3), Color("#8d7450"))
    draw_circle(Vector2(229, 132), 1.5, Color("#bd5145", 0.75 + 0.2 * absf(sin(intro_clock * 4.0))))
    for i in range(5):
        var cable_x := 190.0 + float(i * 2)
        draw_line(Vector2(cable_x, 137), Vector2(cable_x + 2.0, 141 + float(i % 2) * 2.0), Color("#69706a", 0.48), 1)

    # Soft foreground shadows and cinematic grain.
    draw_rect(Rect2(0, 0, W, 8), Color("#05090b", 0.34))
    draw_rect(Rect2(0, 174, W, 6), Color("#05090b", 0.48))
    for i in range(22):
        var gx := float((i * 59 + 7) % W)
        var gy := float((i * 37 + 11) % H)
        draw_rect(Rect2(gx, gy, 1, 1), Color("#d8cdb5", 0.07))

func _draw_intro_drive() -> void:
    draw_rect(Rect2(0,0,W,H),Color("#080f15"))
    for i in range(13):
        var x := float((i*53+int(intro_clock*9.0))%360)-20.0
        var h := float(18+(i*17)%47)
        draw_rect(Rect2(x,90.0-h,18.0,h),Color("#17242b"))
        draw_rect(Rect2(x+4,96.0-h,3,4),Color("#b18a58") if i%3==0 else Color("#34464a"))
    draw_rect(Rect2(0,111,W,69),Color("#11191c"))
    draw_polygon(PackedVector2Array([Vector2(0,180),Vector2(104,116),Vector2(216,116),Vector2(320,180)]),PackedColorArray([Color("#242b2c"),Color("#242b2c"),Color("#242b2c"),Color("#242b2c")]))
    draw_line(Vector2(160,123),Vector2(160,180),Color("#b69b6b",0.7),2)
    draw_line(Vector2(72,139),Vector2(0,180),Color("#59605a"),2)
    draw_line(Vector2(248,139),Vector2(320,180),Color("#59605a"),2)
    draw_rect(Rect2(94,103,132,5),Color("#5d625b"))
    draw_rect(Rect2(101,108,118,3),Color("#a48a61"))
    draw_rect(Rect2(12,21,296,88),Color("#0b1115",0.72),false,2)
    draw_rect(Rect2(19,28,282,74),Color("#172328",0.25),false,1)
    # Road markings stream toward the windshield to sell forward motion.
    for i in range(5):
        var lane_phase := fposmod(intro_clock * 34.0 + float(i) * 39.0, 68.0)
        var lane_y := 118.0 + lane_phase
        var lane_width := 1.0 + lane_phase * 0.035
        draw_rect(Rect2(160.0 - lane_width * 0.5, lane_y, lane_width, 3.0 + lane_phase * 0.045), Color("#c2a77a", 0.16 + lane_phase * 0.002))
    # Passing street lamps create brief moving reflections on the road.
    for i in range(4):
        var lamp_phase := fposmod(intro_clock * 23.0 + float(i) * 83.0, 332.0)
        var side := -1.0 if i % 2 == 0 else 1.0
        var lamp_x := 160.0 + side * (55.0 + lamp_phase * 0.36)
        var lamp_y := 105.0 + lamp_phase * 0.19
        draw_line(Vector2(lamp_x, lamp_y - 22.0 - lamp_phase * 0.12), Vector2(lamp_x, lamp_y), Color("#8f866d", 0.28), 1)
        draw_circle(Vector2(lamp_x, lamp_y - 22.0 - lamp_phase * 0.12), 2.0, Color("#d6b77f", 0.24))
        draw_line(Vector2(lamp_x, lamp_y + 2.0), Vector2(160.0 + side * 4.0, 180.0), Color("#b39a70", 0.035), 2)
    # Dashboard silhouette and windshield edge anchor the camera inside Ivan's car.
    draw_polygon(PackedVector2Array([Vector2(0, 180), Vector2(0, 165), Vector2(52, 151), Vector2(268, 151), Vector2(320, 165), Vector2(320, 180)]), PackedColorArray([Color("#090e11"), Color("#111719"), Color("#1a2020"), Color("#1a2020"), Color("#111719"), Color("#090e11")]))
    draw_line(Vector2(0, 164), Vector2(52, 151), Color("#48504a", 0.35), 1)
    draw_line(Vector2(268, 151), Vector2(320, 164), Color("#48504a", 0.35), 1)
    var dash_glow := 0.08 + 0.04 * absf(sin(intro_clock * 1.7))
    draw_rect(Rect2(143, 157, 34, 2), Color("#a47c51", dash_glow))
    draw_rect(Rect2(154, 162, 12, 1), Color("#8b9b91", dash_glow * 0.7))
    var passing_glare := pow(maxf(0.0, sin(intro_clock * 0.73)), 10.0)
    draw_rect(Rect2(0, 20, W, 2), Color("#d2b37d", passing_glare * 0.08))
    draw_circle(Vector2(160, 91), 2, Color("#e2c18a"))

func _draw_intro_exterior() -> void:
    # Night arrival at the company: layered facade, wet pavement and restrained rain.
    var sign_pulse := 0.72 + 0.18 * absf(sin(intro_clock * 1.15))
    var distant_haze := 0.035 + 0.025 * absf(sin(intro_clock * 0.42))
    draw_rect(Rect2(0,0,W,H),Color("#080f14"))
    # Distant skyline silhouettes establish scale beyond the property.
    for i in range(8):
        var bx := float(i * 47 - 12)
        var bh := float(23 + (i * 19) % 38)
        draw_rect(Rect2(bx, 105.0 - bh, 31.0, bh), Color("#111b20"))
        for wy in range(2):
            var window_y := 76.0 - float(wy * 13) - float((i * 7) % 17)
            draw_rect(Rect2(bx + 7.0 + float(wy * 8), window_y, 2, 3), Color("#8f8061", 0.22))
    # Clouded sky and a low fog band behind the building.
    draw_rect(Rect2(0,82,W,58),Color("#172126",distant_haze))
    for i in range(22):
        var star_x := float((i*61)%W)
        draw_rect(Rect2(star_x, float((i*29)%80), 1, 1),Color("#a9a58e",0.35))
    draw_rect(Rect2(0,137,W,43),Color("#171c1b"))
    # Building silhouette with recessed facade layers and structural seams.
    draw_rect(Rect2(65,30,190,110),Color("#171e1e"))
    draw_rect(Rect2(69,33,182,104),Color("#252b2a"))
    draw_rect(Rect2(75,39,170,95),Color("#343a36"))
    draw_rect(Rect2(82,47,156,84),Color("#171f20"))
    draw_rect(Rect2(78,42,5,92),Color("#59605a",0.28))
    draw_rect(Rect2(237,42,5,92),Color("#59605a",0.22))
    for row in range(3):
        for col in range(6):
            var wx := 91+col*23
            var wy := 53+row*23
            var lit := (row*7+col*3+2)%5 != 0
            var window_glow := 0.58 + 0.17 * absf(sin(intro_clock * 0.7 + float(row * 4 + col)))
            draw_rect(Rect2(wx-2,wy-2,17,17),Color("#0c1416"))
            draw_rect(Rect2(wx,wy,13,13),Color("#a38c64",window_glow) if lit else Color("#10191b"))
            if lit:
                draw_rect(Rect2(wx+2,wy+2,2,9),Color("#e0c99a",0.12))
    # Main entrance and its lit canopy.
    draw_rect(Rect2(132,88,56,52),Color("#080e10"))
    draw_rect(Rect2(137,94,46,46),Color("#4b5048"))
    draw_rect(Rect2(143,99,34,41),Color("#171d1d"))
    draw_rect(Rect2(145,101,14,39),Color("#303a38"))
    draw_rect(Rect2(161,101,14,39),Color("#11191a"))
    draw_line(Vector2(160,101),Vector2(160,139),Color("#8d907e",0.42),1)
    draw_circle(Vector2(171,119),1.5,Color("#d6b77f",0.7))
    draw_rect(Rect2(130,87,60,3),Color("#b18d5c",0.55))
    draw_rect(Rect2(139,17,42,12),Color("#171d1c"))
    draw_rect(Rect2(143,19,34,7),Color("#b18d5c",sign_pulse))
    _pixel_text("HOPPER", 146, 25, Color("#171b1a"))
    # Rain streaks pass in front of the facade; each follows a different loop.
    for i in range(24):
        var rain_x := fposmod(float(i * 47) + intro_clock * (18.0 + float(i % 5) * 3.0), 336.0) - 8.0
        var rain_y := fposmod(float(i * 31) + intro_clock * (37.0 + float(i % 4) * 5.0), 150.0)
        draw_line(Vector2(rain_x, rain_y), Vector2(rain_x - 2.0, rain_y + 5.0), Color("#9baeb0",0.10 + float(i % 3) * 0.025), 1)
    # Wet ground catches broken vertical reflections from the sign and entrance.
    draw_rect(Rect2(0,140,W,40),Color("#0c1113",0.48))
    for i in range(7):
        var reflection_x := 112.0 + float(i) * 16.0 + sin(intro_clock * 0.8 + float(i)) * 2.0
        var reflection_alpha := 0.045 + 0.025 * absf(sin(intro_clock * 1.4 + float(i)))
        draw_rect(Rect2(reflection_x,143.0 + float(i % 3) * 5.0,2.0 + float(i % 2),18.0 - float(i % 3) * 3.0),Color("#b69a6b",reflection_alpha))
    draw_line(Vector2(0,139),Vector2(W,139),Color("#5c665e",0.22),1)
    # A passing headlight briefly washes the lower edge of the scene.
    var headlight := pow(maxf(0.0, sin(intro_clock * 0.55 + 0.8)), 14.0)
    draw_rect(Rect2(0,132,W,8),Color("#d4c39a",headlight * 0.10))
    draw_rect(Rect2(0,0,W,H),Color(0.01,0.02,0.03,0.12))

func _draw_intro_boris_sprite(x: float, y: float, pose: int = 0, scale: float = 1.0) -> void:
    if human_sprite_textures.size() < 6:
        return
    var safe_pose := clampi(pose, 0, 2)
    var texture_index := 3 + safe_pose
    var texture = human_side_textures[texture_index] if pose > 0 and human_side_textures.size() > texture_index and human_side_textures[texture_index] is Texture2D else human_sprite_textures[texture_index]
    if texture is Texture2D:
        draw_set_transform(Vector2(x, y), 0.0, Vector2(scale, scale))
        draw_texture_rect(texture, Rect2(-13.0, -39.0, 26.0, 39.0), false)
        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

func _draw_intro_lobby() -> void:
    if intro_clock >= 14.0:
        _draw_intro_office_tour()
        return
    if intro_clock >= 7.0:
        _draw_intro_corridor_tour()
        return
    draw_rect(Rect2(0,0,W,H),Color("#1b2222"))
    draw_rect(Rect2(0,121,W,59),Color("#33352f"))
    draw_rect(Rect2(12,34,296,88),Color("#242d2d"))
    draw_rect(Rect2(18,40,284,76),Color("#303936"))
    draw_rect(Rect2(26,48,74,59),Color("#11191a"))
    draw_rect(Rect2(31,53,64,49),Color("#3f4943"))
    draw_rect(Rect2(221,45,68,67),Color("#111819"))
    draw_rect(Rect2(226,50,58,57),Color("#48514a"))
    draw_rect(Rect2(133,60,54,62),Color("#111718"))
    draw_rect(Rect2(139,66,42,56),Color("#424943"))
    draw_rect(Rect2(151,69,18,53),Color("#171e1e"))
    # Boris greets Ivan using his finished character sprite.
    _draw_intro_boris_sprite(120.0, 132.0, 0, 1.35)
    draw_rect(Rect2(134,93,6,3),Color("#b6a17b"))
    draw_rect(Rect2(179,93,6,3),Color("#b6a17b"))
    draw_rect(Rect2(0,0,W,H),Color(0.01,0.02,0.025,0.15))

func _draw_intro_corridor_tour() -> void:
    draw_rect(Rect2(0,0,W,H),Color("#171e20"))
    draw_rect(Rect2(0,0,W,132),Color("#303936"))
    draw_rect(Rect2(0,132,W,48),Color("#282b27"))
    for x in range(-20,360,40):
        draw_line(Vector2(x,0),Vector2(x+34,132),Color("#202827"),2)
    draw_rect(Rect2(18,43,44,82),Color("#111819"))
    draw_rect(Rect2(22,47,36,74),Color("#495149"))
    draw_rect(Rect2(258,43,44,82),Color("#111819"))
    draw_rect(Rect2(262,47,36,74),Color("#495149"))
    draw_rect(Rect2(118,37,84,86),Color("#0d1416"))
    draw_rect(Rect2(124,43,72,80),Color("#39433e"))
    draw_rect(Rect2(144,51,32,72),Color("#171f20"))
    draw_rect(Rect2(0,26,W,3),Color("#8b8068"))
    draw_rect(Rect2(150,28,20,3),Color("#d0b181"))
    # Boris leads the way down the corridor.
    var bx := 145.0 + minf(intro_clock-7.0,6.0)*3.0
    var walk_pose := 1 if int(intro_clock * 5.0) % 2 == 0 else 2
    _draw_intro_boris_sprite(bx, 132.0, walk_pose, 1.35)
    _pixel_text("СЛУЖЕБНЫЙ КОРИДОР",104,22,Color("#b7aa8c"))

func _draw_intro_office_tour() -> void:
    draw_rect(Rect2(0,0,W,H),Color("#202829"))
    draw_rect(Rect2(0,0,W,130),Color("#303936"))
    draw_rect(Rect2(0,130,W,50),Color("#34352f"))
    draw_rect(Rect2(18,43,84,52),Color("#0c1416"))
    draw_rect(Rect2(22,47,76,44),Color("#536058"))
    draw_rect(Rect2(28,52,64,32),Color("#182223"))
    draw_rect(Rect2(117,84,92,42),Color("#282722"))
    draw_rect(Rect2(121,79,84,9),Color("#70604a"))
    draw_rect(Rect2(130,53,60,26),Color("#11191b"))
    for n in range(3):
        draw_rect(Rect2(134+n*17,57,13,17),Color("#334b4b"))
        draw_rect(Rect2(136+n*17,59,9,12),Color("#8b927e") if n==0 else Color("#40504a"))
    draw_rect(Rect2(231,46,68,76),Color("#151c1d"))
    draw_rect(Rect2(237,52,56,64),Color("#404943"))
    draw_rect(Rect2(243,59,44,3),Color("#9a8b6c"))
    draw_rect(Rect2(243,70,44,3),Color("#9a8b6c"))
    draw_rect(Rect2(243,81,44,3),Color("#9a8b6c"))
    # Boris points toward the CCTV desk while explaining the night shift.
    var bx := 92.0 + sin(intro_clock*1.1)*2.0
    _draw_intro_boris_sprite(bx, 132.0, 0, 1.35)
    draw_line(Vector2(bx + 7.0, 105.0), Vector2(130, 78), Color("#a98d72"), 2)
    _pixel_text("ПОСТ ОХРАНЫ / КАМЕРЫ",91,22,Color("#b7aa8c"))

func _draw_intro_night() -> void:
    draw_rect(Rect2(0,0,W,H),Color("#030609"))
    draw_rect(Rect2(0,0,W,132),Color("#101719"))
    draw_rect(Rect2(14,32,292,96),Color("#202827"))
    draw_rect(Rect2(22,40,276,88),Color("#111819"))
    draw_rect(Rect2(40,55,70,54),Color("#05090b"))
    draw_rect(Rect2(210,50,74,60),Color("#05090b"))
    draw_rect(Rect2(130,61,60,67),Color("#0a1012"))
    draw_rect(Rect2(137,68,46,60),Color("#313a35"))
    draw_rect(Rect2(0,130,W,50),Color("#101313"))
    var pulse := 0.10 + 0.08 * absf(sin(intro_clock*2.2))
    draw_rect(Rect2(0,0,W,H),Color(0.0,0.0,0.0,0.42+pulse))
    if intro_clock > 5.2:
        draw_rect(Rect2(0,0,W,H),Color(0.0,0.0,0.0,clampf((intro_clock-5.2)/2.0,0.0,0.88)))
    _pixel_text("HOPPER INC.", 119, 88, Color("#8f988c"))
    _pixel_text("00:00", 146, 104, Color("#b78b66"))

func _draw_menu_backdrop() -> void:
    if release_menu_background is Texture2D:
        draw_texture_rect(release_menu_background, Rect2(0, 0, W, H), false)
        var menu_pulse := 0.035 + 0.025 * absf(sin(ambience_clock * 1.2))
        draw_rect(Rect2(0, 0, W, H), Color("#030608", 0.16 + menu_pulse))
        for grain_index in range(24):
            var grain_x := float((grain_index * 47 + 13) % W)
            var grain_y := float((grain_index * 29 + 17) % H)
            draw_rect(Rect2(grain_x, grain_y, 1, 1), Color(0.82, 0.78, 0.68, 0.10))
        return
    # Main menu: after-hours HOPPER Inc. reception, with a looming springlock suit.
    var breath := sin(ambience_clock * 1.35)
    var sway := sin(ambience_clock * 0.62)
    var pulse := 0.5 + 0.5 * sin(ambience_clock * 2.4)
    draw_rect(Rect2(0, 0, W, H), Color("#080a0c"))
    draw_rect(Rect2(0, 0, W, 118), Color("#111719"))
    for y in range(8, 118, 12):
        draw_line(Vector2(0, y), Vector2(W, y), Color("#1b2425"), 1)
    draw_rect(Rect2(116, 22, 190, 98), Color("#202725"))
    draw_rect(Rect2(122, 28, 178, 86), Color("#151c1c"))
    draw_rect(Rect2(130, 36, 70, 65), Color("#0a1012"))
    draw_rect(Rect2(205, 35, 83, 66), Color("#0b1113"))
    for i in range(3):
        var wx := 137 + i * 19
        draw_rect(Rect2(wx, 43, 10, 19), Color("#343d3a"))
        draw_rect(Rect2(wx, 66, 10, 28), Color("#202a29"))
    draw_rect(Rect2(174, 13, 30, 5), Color("#a49a80", 0.8))
    draw_rect(Rect2(179, 18, 20, 2), Color("#d6c9a7", 0.42))
    # Reception wall and Hopper Inc. sign.
    draw_rect(Rect2(105, 48, 107, 67), Color("#4a4b40"))
    draw_rect(Rect2(110, 53, 97, 57), Color("#777568"))
    draw_rect(Rect2(114, 57, 89, 49), Color("#5d5e53"))
    draw_circle(Vector2(158, 70), 8, Color("#171b1b"))
    draw_circle(Vector2(154, 68), 2, Color("#e3d8bf"))
    draw_circle(Vector2(162, 68), 2, Color("#e3d8bf"))
    draw_rect(Rect2(152, 74, 12, 3), Color("#9d3a32"))
    _pixel_text("HOPPER INC.", 125, 92, Color("#171a19"))
    # Reception desk, monitor and mug.
    draw_rect(Rect2(0, 128, W, 52), Color("#101313"))
    draw_rect(Rect2(82, 119, 165, 34), Color("#211d1c"))
    draw_rect(Rect2(87, 123, 155, 27), Color("#342c28"))
    draw_rect(Rect2(122, 100, 54, 25), Color("#090d0e"))
    draw_rect(Rect2(126, 104, 46, 17), Color("#20292a"))
    draw_rect(Rect2(144, 122, 10, 4), Color("#111516"))
    draw_rect(Rect2(27, 140, 27, 23), Color("#343c40"))
    draw_rect(Rect2(31, 136, 19, 5), Color("#687078"))
    draw_rect(Rect2(53, 145, 7, 11), Color("#55504a"), false, 1)
    draw_line(Vector2(58, 148), Vector2(64, 151), Color("#6a5a4d"), 2)
    draw_rect(Rect2(189, 145, 38, 2), Color("#8d8170"))
    draw_rect(Rect2(195, 149, 30, 1), Color("#b1a28a"))
    # Hopper: a human inside the old rabbit springlock suit.
    var hx := 249.0 + sway * 1.3
    var torso_y := 75.0 + breath * 1.2
    var head_y := 39.0 + breath * 0.7
    draw_rect(Rect2(216, torso_y + 7, 63, 74), Color("#090b0c"))
    draw_rect(Rect2(hx - 24, torso_y + 12, 52, 65), Color("#292523"))
    draw_rect(Rect2(hx - 21, torso_y + 15, 46, 57), Color("#51443d"))
    draw_rect(Rect2(hx - 17, torso_y + 17, 38, 49), Color("#68574e"))
    draw_rect(Rect2(hx - 29, torso_y + 13, 13, 54), Color("#292321"))
    draw_rect(Rect2(hx + 16, torso_y + 13, 13, 54), Color("#302724"))
    draw_polygon(PackedVector2Array([Vector2(hx-9, torso_y+23),Vector2(hx-2, torso_y+20),Vector2(hx-3, torso_y+29)]), PackedColorArray([Color("#7e201d"),Color("#7e201d"),Color("#7e201d")]))
    draw_polygon(PackedVector2Array([Vector2(hx+9, torso_y+23),Vector2(hx+2, torso_y+20),Vector2(hx+3, torso_y+29)]), PackedColorArray([Color("#7e201d"),Color("#7e201d"),Color("#7e201d")]))
    draw_rect(Rect2(hx+8, torso_y+39, 18, 10), Color("#9a8664"))
    draw_rect(Rect2(hx+10, torso_y+41, 14, 6), Color("#c1b18d"))
    # Head, muzzle and ears move independently with the breathing cycle.
    var head_x := hx - 3.0 + sway * 0.7
    draw_rect(Rect2(head_x-21, head_y+12, 43, 37), Color("#211d1c"))
    draw_rect(Rect2(head_x-18, head_y+15, 37, 30), Color("#66554c"))
    draw_rect(Rect2(head_x-15, head_y+18, 31, 23), Color("#75635a"))
    draw_polygon(PackedVector2Array([Vector2(head_x-18,head_y+18),Vector2(head_x-24,head_y-21+breath),Vector2(head_x-8,head_y+9)]),PackedColorArray([Color("#3a302d"),Color("#5b4941"),Color("#51413a")]))
    draw_polygon(PackedVector2Array([Vector2(head_x+3,head_y+9),Vector2(head_x+15,head_y-24-breath),Vector2(head_x+20,head_y+17)]),PackedColorArray([Color("#302725"),Color("#5a4941"),Color("#4a3a34")]))
    draw_rect(Rect2(head_x-18, head_y+22, 10, 12), Color("#08090b"))
    draw_rect(Rect2(head_x+7, head_y+21, 10, 12), Color("#08090b"))
    draw_circle(Vector2(head_x-13, head_y+27), 2.2, Color("#f2eee5"))
    draw_circle(Vector2(head_x+12, head_y+26), 2.2, Color("#f2eee5"))
    draw_rect(Rect2(head_x-8, head_y+34, 18, 9), Color("#b5a393"))
    draw_rect(Rect2(head_x-1, head_y+32, 5, 3), Color("#171415"))
    draw_line(Vector2(head_x-6,head_y+42),Vector2(head_x+8,head_y+42),Color("#171415"),2)
    # Arm reaches toward the camera; hand subtly rises and falls.
    draw_polygon(PackedVector2Array([Vector2(hx+12,torso_y+47),Vector2(316,139+breath*1.6),Vector2(307,177),Vector2(hx+2,torso_y+70)]),PackedColorArray([Color("#332a27"),Color("#1a1717"),Color("#29211f"),Color("#594940")]))
    draw_circle(Vector2(298, 161+breath*1.6), 13, Color("#514139"))
    for i in range(4):
        draw_line(Vector2(286+i*7,158+breath*1.5),Vector2(292+i*6,174+breath*1.4),Color("#746055"),2)
    # Camera LED and distant emergency glow.
    draw_rect(Rect2(289, 37, 23, 12), Color("#24282a"))
    draw_rect(Rect2(293, 34, 19, 5), Color("#3d4242"))
    draw_circle(Vector2(300, 43), 2, Color("#ff342a", 0.7 + pulse*0.3))
    draw_rect(Rect2(0, 105, 76, 65), Color("#130b0c"))
    draw_rect(Rect2(9, 112, 52, 54), Color("#260d0f"))
    draw_rect(Rect2(14, 118, 42, 44), Color("#090d0e"))
    draw_rect(Rect2(19, 122, 32, 36), Color("#4a1718", 0.25 + pulse*0.12))
    draw_rect(Rect2(0,0,W,H), Color(0,0,0,0.27))
    for i in range(36):
        var sx := float((i*47+13)%W)
        var sy := float((i*29+17)%H)
        draw_rect(Rect2(sx,sy,1,1),Color(0.82,0.78,0.68,0.11))
    draw_rect(Rect2(0,0,W,4),Color("#030405",0.6))
    draw_rect(Rect2(0,H-4,W,4),Color("#030405",0.7))

func _draw_room() -> void:
    _draw_room_plate(room)
    _draw_room_foreground()
    _draw_world_props()
    if room == 0:
        _draw_office()
        _draw_office_cleanup()
    elif room == 5:
        _draw_generator()
    elif room == 2:
        _draw_canister_props()
    if room >= 6 and room <= 15:
        _draw_location_task_props()
    if room >= 16 and room <= 21 and (room >= full_release_room_background_textures.size() or not (full_release_room_background_textures[room] is Texture2D)) and (room >= room_background_textures.size() or room_background_textures[room] == null):
        _draw_new_location_art()
    if room == 10:
        _draw_hide_locker()
    for i in range(5):
        if night >= _mascot_unlock_night(i) and enemy_room[i] == room and not dead and not camera_mode:
            _draw_mascot(i, enemy_x[i], enemy_y[i])
    if not in_locker and not camera_mode:
        _draw_player()
        _draw_held_item()
    # Foreground art sits above the player, matching the release pack's layer contract.
    _draw_release_room_front()
    _draw_room_lighting()
    _draw_vignette()
    _draw_navigation_guidance()
    _draw_interaction_hint()
    if in_locker:
        _draw_locker_first_person()
    elif springlock_inside:
        _draw_springlock_first_person()

func _draw_locker_first_person() -> void:
    # First-person view from inside H-04: only the thin ventilation gaps remain visible.
    draw_rect(Rect2(0, 0, W, 48), Color("#080d0e"))
    draw_rect(Rect2(0, 132, W, 48), Color("#080d0e"))
    draw_rect(Rect2(0, 48, 96, 84), Color("#080d0e"))
    draw_rect(Rect2(224, 48, 96, 84), Color("#080d0e"))
    draw_rect(Rect2(96, 48, 128, 5), Color("#111817"))
    draw_rect(Rect2(96, 127, 128, 5), Color("#111817"))
    for x in range(0, W, 8):
        draw_line(Vector2(x, 48), Vector2(x + 5, 132), Color("#7d8170", 0.10), 1)
    var breath := 0.025 + absf(sin(ambience_clock * 1.25)) * 0.035
    draw_rect(Rect2(96, 49, 128, 2), Color("#b5a47d", breath))
    draw_rect(Rect2(0, 0, W, H), Color(0.01, 0.025, 0.025, 0.12))
    _pixel_text("H-04 / НЕ ДВИГАТЬСЯ", 103, 169, Color("#c1b18d", 0.72))

func _draw_springlock_first_person() -> void:
    # The bear's inner shell surrounds a pair of narrow eye openings.
    draw_rect(Rect2(0, 0, W, 46), Color("#171311"))
    draw_rect(Rect2(0, 134, W, 46), Color("#171311"))
    draw_rect(Rect2(0, 42, 84, 98), Color("#241d18"))
    draw_rect(Rect2(236, 42, 84, 98), Color("#241d18"))
    draw_rect(Rect2(78, 40, 164, 12), Color("#493a2d"))
    draw_rect(Rect2(78, 128, 164, 12), Color("#493a2d"))
    draw_rect(Rect2(84, 52, 152, 76), Color("#080b0b", 0.88))
    draw_rect(Rect2(91, 63, 138, 54), Color("#0c1716", 0.30))
    draw_line(Vector2(84, 52), Vector2(236, 52), Color("#c19a5e", 0.72), 2)
    draw_line(Vector2(84, 128), Vector2(236, 128), Color("#c19a5e", 0.55), 2)
    for x in [72, 244]:
        draw_circle(Vector2(x, 88), 5, Color("#9b805b"))
        draw_circle(Vector2(x, 88), 2, Color("#1b1713"))
    var tension := 0.25 + 0.25 * absf(sin(springlock_timer * 4.2))
    draw_rect(Rect2(0, 44, 7, 92), Color("#a65d42", tension))
    draw_rect(Rect2(313, 44, 7, 92), Color("#a65d42", tension))
    _pixel_text("H-01  ФИКСАТОРЫ %d/3" % springlock_stage, 103, 169, Color("#d0b58a"))
    if springlock_safe_window:
        _pixel_text("ЩЕЛЧОК — СЕЙЧАС!", 119, 22, Color("#d4c28e"))
    else:
        _pixel_text("СЛУШАЙТЕ МЕХАНИЗМ", 111, 22, Color("#a18a69"))
func _draw_hide_locker() -> void:
    # A separate, clearly marked H-04 locker is the sole hide interaction.
    var pulse := 0.5 + 0.5 * sin(ambience_clock * 2.6)
    draw_rect(Rect2(210, 123, 32, 4), Color("#05090a", 0.55))
    draw_rect(Rect2(211, 51, 30, 73), Color("#303a38"))
    draw_rect(Rect2(214, 54, 24, 67), Color("#59615a"))
    draw_rect(Rect2(216, 57, 20, 61), Color("#242d2b"))
    for slat in range(7):
        draw_line(Vector2(218, 61 + slat * 7), Vector2(234, 61 + slat * 7), Color("#68736b", 0.48), 1)
    draw_rect(Rect2(231, 84, 2, 12), Color("#b39a69", 0.8))
    draw_rect(Rect2(212, 45, 28, 5), Color("#927b55"))
    _pixel_text("H-04", 217, 42, Color("#e0c99b"))
    draw_rect(Rect2(211, 51, 30, 73), Color("#d0b17a", 0.18 + pulse * 0.15), false, 1)

func _draw_location_task_props() -> void:
    # Hand-authored interactive set pieces mark the actual investigation target in each room.
    var pulse := 0.5 + 0.5 * sin(ambience_clock * 2.0)
    var complete := location_objectives[room - 6]
    var stage := objective_stage[room - 6]
    var base := Color("#6c806f") if complete else Color("#b18a59") if stage == 1 else Color("#687b79")
    match room:
        6: # Reception terminal and access log.
            draw_rect(Rect2(132, 83, 54, 29), Color("#252e2d"))
            draw_rect(Rect2(137, 87, 44, 18), Color("#101a1b"))
            draw_rect(Rect2(140, 90, 38, 2), Color("#6c9b82", 0.65 + pulse * 0.25))
            draw_rect(Rect2(140, 95, 29, 1), Color("#8e9b86", 0.45))
            draw_rect(Rect2(145, 109, 28, 3), Color("#4b5048"))
        7: # Archive file drawer and photograph.
            draw_rect(Rect2(128, 92, 63, 23), Color("#35352e"))
            draw_rect(Rect2(132, 96, 55, 5), Color("#74634b"))
            draw_rect(Rect2(132, 104, 55, 7), Color("#4b5148"))
            draw_rect(Rect2(151, 94, 12, 8), Color("#c0b69a") if stage > 0 else Color("#807d6e"))
        8: # CCTV console.
            draw_rect(Rect2(129, 79, 62, 33), Color("#202928"))
            for screen_i in range(3):
                draw_rect(Rect2(133 + screen_i * 18, 83, 15, 12), Color("#0a1718"))
                draw_line(Vector2(134 + screen_i * 18, 89), Vector2(146 + screen_i * 18, 87 + sin(ambience_clock * 5.0 + screen_i) * 2.0), Color("#6e9a80", 0.5 + pulse * 0.3), 1)
            draw_rect(Rect2(145, 114, 30, 2), Color("#9b805d"))
        9: # Cafeteria tray with folded note.
            draw_rect(Rect2(132, 103, 56, 7), Color("#8a8b7c"))
            draw_rect(Rect2(140, 98, 18, 5), Color("#b8aa8a"))
            draw_rect(Rect2(163, 99, 11, 4), Color("#d0c4a4") if stage > 0 else Color("#81765e"))
        10: # Numbered locker.
            draw_rect(Rect2(139, 57, 42, 63), Color("#3d4541"))
            draw_rect(Rect2(143, 61, 34, 55), Color("#252e2c"))
            draw_rect(Rect2(148, 66, 24, 3), Color("#a18c6c"))
            draw_rect(Rect2(169, 88, 3, 10), Color("#b4a17c", 0.7 + pulse * 0.2))
        11: # Infirmary chart and examination lamp.
            draw_rect(Rect2(134, 72, 48, 34), Color("#d0c9b2"))
            draw_rect(Rect2(138, 76, 40, 26), Color("#7d887d"))
            for line_i in range(4):
                draw_line(Vector2(141, 81 + line_i * 5), Vector2(173 - line_i * 2, 81 + line_i * 5), Color("#303e3b", 0.65), 1)
            draw_circle(Vector2(181, 68), 4, Color("#d6c18c", 0.22 + pulse * 0.12))
        12: # Loading manifest clipped to a pallet.
            draw_rect(Rect2(132, 100, 54, 13), Color("#6e5740"))
            draw_rect(Rect2(140, 82, 35, 18), Color("#d1c6a9"))
            draw_rect(Rect2(144, 86, 27, 1), Color("#4a4c42"))
            draw_rect(Rect2(144, 90, 22, 1), Color("#4a4c42"))
            draw_rect(Rect2(144, 94, 25, 1), Color("#4a4c42"))
        13: # Storage rack and exposed spring assembly.
            draw_rect(Rect2(130, 68, 4, 53), Color("#777363"))
            draw_rect(Rect2(184, 68, 4, 53), Color("#777363"))
            draw_rect(Rect2(130, 82, 58, 3), Color("#8b8068"))
            draw_rect(Rect2(130, 105, 58, 3), Color("#8b8068"))
            draw_rect(Rect2(151, 87, 18, 13), Color("#4c4a42"))
            draw_circle(Vector2(160, 93), 5, Color("#9b8a6b"))
            draw_circle(Vector2(160, 93), 2, Color("#252c29"))
        14: # Emergency electrical panel.
            draw_rect(Rect2(137, 61, 46, 61), Color("#3b4039"))
            draw_rect(Rect2(141, 65, 38, 53), Color("#171e1d"))
            draw_rect(Rect2(146, 70, 28, 10), Color("#4b5147"))
            draw_circle(Vector2(151, 91), 3, Color("#b64b3c", 0.45 + pulse * 0.4) if stage == 0 else Color("#76a17b"))
            draw_line(Vector2(151, 98), Vector2(169, 98), Color("#9a9a7a"), 2)
        15: # Rooftop radio set.
            draw_rect(Rect2(143, 88, 35, 25), Color("#303936"))
            draw_rect(Rect2(147, 92, 27, 14), Color("#10191a"))
            draw_line(Vector2(168, 91), Vector2(177, 64), Color("#a7a18d"), 1)
            draw_circle(Vector2(151, 99), 2, Color("#a6a17f", 0.35 + pulse * 0.5))
    if not complete:
        # The glowing marker shifts to the side required for the next physical action.
        var marker_x := 145.0 if stage == 0 else 175.0
        draw_rect(Rect2(marker_x - 2.0, 70, 5, 5), Color(base, 0.72 + pulse * 0.25))
        draw_rect(Rect2(marker_x - 1.0, 71, 3, 3), Color("#18201c"))
        draw_line(Vector2(marker_x, 76), Vector2(marker_x, 82), Color(base, 0.45 + pulse * 0.3), 1)
        if stage == 1:
            draw_rect(Rect2(168, 119, 12, 1), Color("#d5b77e", 0.55 + pulse * 0.3))

func _draw_room_foreground() -> void:
    # Fine foreground layers add depth without heavy shaders or 3D rendering.
    var floor_y := 132.0
    for i in range(7):
        var drift := fposmod(ambience_clock * (3.0 + float(i % 3)) + float(i * 43), 340.0) - 10.0
        var mote_y := 56.0 + float((i * 29) % 66) + sin(ambience_clock * 0.8 + i) * 2.0
        draw_rect(Rect2(drift, mote_y, 1.0, 1.0), Color(0.78, 0.75, 0.64, 0.12 + 0.08 * absf(sin(ambience_clock + i))))
    # Legacy floor scratches belong only to fallback plates. Imported 320x180
    # room backgrounds already contain their own floor perspective and wear.
    var has_full_release_background := room >= 0 and room < full_release_room_background_textures.size() and full_release_room_background_textures[room] is Texture2D
    if not has_full_release_background and room in [0, 1, 2, 5, 8, 12, 14]:
        draw_rect(Rect2(18, floor_y + 4, 42, 1), Color("#a5a18a", 0.10))
        draw_rect(Rect2(204, floor_y + 11, 58, 1), Color("#a5a18a", 0.08))
        draw_line(Vector2(82, 149), Vector2(91, 147), Color("#121817", 0.65), 1)
        draw_line(Vector2(244, 164), Vector2(255, 162), Color("#111716", 0.6), 1)
    if room == 0:
        # Monitor phosphor and radio pilot lamps pulse independently in the office.
        for monitor_index in range(5):
            var monitor_pulse := 0.18 + 0.18 * absf(sin(ambience_clock * (1.1 + monitor_index * 0.19) + monitor_index))
            draw_rect(Rect2(106 + monitor_index * 22, 75, 15, 2), Color("#8ab6a1", monitor_pulse))
        var radio_pulse := 0.18 + 0.48 * absf(sin(ambience_clock * 1.7))
        draw_circle(Vector2(276, 111), 2.0, Color("#b34b3f", radio_pulse))
        draw_line(Vector2(274, 113), Vector2(280, 116), Color("#9b8b6a", 0.28), 1)
    elif room == 2:
        for i in range(3):
            var blink := 0.35 + 0.65 * absf(sin(ambience_clock * 2.1 + i * 1.7))
            draw_circle(Vector2(112.0 + i * 14.0, 71.0), 1.5, Color(0.82, 0.48, 0.22, blink))
        draw_rect(Rect2(30, 126, 14, 2), Color("#a38a65", 0.22))
    elif room == 8:
        for i in range(5):
            var glow := 0.45 + 0.55 * absf(sin(ambience_clock * (1.3 + i * 0.15) + i))
            draw_rect(Rect2(26 + i * 58, 92, 3, 2), Color(0.40, 0.82, 0.64, glow))
    elif room == 3:
        var drip := fposmod(ambience_clock * 13.0, 18.0)
        draw_line(Vector2(247, 110 + drip), Vector2(247, 113 + drip), Color("#a8b8b2", 0.42), 1)
        if night >= 3:
            draw_rect(Rect2(119, 151, 28, 2), Color("#4b201f", 0.88))
            draw_rect(Rect2(132, 154, 12, 2), Color("#6a2c28", 0.68))
            draw_circle(Vector2(151, 150), 2, Color("#542421", 0.82))
            _draw_bathroom_body()
    elif room == 4:
        # Outdoor park: wind-blown leaves and firefly-like distant lights.
        for i in range(4):
            var leaf_x := fposmod(ambience_clock * (10.0 + i * 2.0) + i * 83.0, 340.0) - 10.0
            var leaf_y := 84.0 + float(i * 11) + sin(ambience_clock * 1.4 + i) * 5.0
            draw_rect(Rect2(leaf_x, leaf_y, 3, 1), Color("#78805b", 0.48))
            draw_circle(Vector2(28.0 + i * 79.0, 74.0 + (i % 2) * 12.0), 1.0, Color(0.75, 0.82, 0.54, 0.18))
    elif room == 15:
        for i in range(5):
            var wind := sin(ambience_clock * 2.0 + i) * 5.0
            draw_line(Vector2(20 + i * 64, 48 + i * 8), Vector2(35 + i * 64 + wind, 48 + i * 8), Color("#9aa9a5", 0.18), 1)

    elif room == 21:
        var paper_shift := sin(ambience_clock * 0.7) * 2.0
        draw_rect(Rect2(238 + paper_shift, 105, 30, 18), Color("#e0d3b4", 0.28))
        draw_line(Vector2(244 + paper_shift, 110), Vector2(261 + paper_shift, 110), Color("#8d826c", 0.42), 1)
        if int(ambience_clock * 1.4) % 13 == 0:
            draw_rect(Rect2(184, 116, 1, 1), Color("#c6b28a", 0.5))
    elif room == 1:
        # Corridor fluorescents stutter independently; the far door indicator breathes.
        var corridor_flicker := absf(sin(ambience_clock * 7.3)) * absf(sin(ambience_clock * 1.17))
        draw_rect(Rect2(15, 31, 40, 2), Color("#c7b58b", 0.08 + corridor_flicker * 0.16))
        draw_rect(Rect2(267, 31, 38, 2), Color("#c7b58b", 0.06 + (1.0 - corridor_flicker) * 0.12))
        draw_rect(Rect2(157, 68, 6, 2), Color("#a23c32", 0.18 + 0.22 * absf(sin(ambience_clock * 2.8))))
    elif room == 5:
        # Generator rotor and exhaust shimmer; kept to a handful of crisp primitives.
        var rotor_angle := ambience_clock * 2.2
        for blade in range(4):
            var a := rotor_angle + float(blade) * 1.5708
            var end := Vector2(160.0 + cos(a) * 12.0, 100.0 + sin(a) * 12.0)
            draw_line(Vector2(160, 100), end, Color("#b18a58", 0.56), 2)
        draw_circle(Vector2(160, 100), 3.0, Color("#1b2422"))
        var exhaust := fposmod(ambience_clock * 8.0, 20.0)
        draw_rect(Rect2(84, 55.0 - exhaust * 0.25, 2, 4), Color("#b8aa8a", 0.10))
        draw_rect(Rect2(236, 58.0 - exhaust * 0.2, 2, 3), Color("#b8aa8a", 0.08))
    elif room == 6:
        # Reception clock hands move slowly above the abandoned desk.
        var clock_angle := ambience_clock * 0.08
        draw_line(Vector2(58, 76), Vector2(58 + cos(clock_angle) * 7.0, 76 + sin(clock_angle) * 7.0), Color("#c7b48b", 0.55), 1)
        draw_line(Vector2(58, 76), Vector2(58 + cos(clock_angle * 12.0) * 4.0, 76 + sin(clock_angle * 12.0) * 4.0), Color("#b45b49", 0.62), 1)
        draw_circle(Vector2(58, 76), 1.5, Color("#c9b991", 0.75))
    elif room == 7:
        # A loose archive sheet shifts in the ventilation draft.
        var paper_sway := sin(ambience_clock * 1.4) * 2.0
        draw_line(Vector2(150, 89), Vector2(153 + paper_sway, 99), Color("#c4b99e", 0.48), 2)
        draw_line(Vector2(153 + paper_sway, 99), Vector2(164 + paper_sway, 98), Color("#c4b99e", 0.35), 1)
        for mote in range(3):
            var paper_dust_y := fposmod(ambience_clock * (2.0 + float(mote)) + float(mote * 17), 28.0)
            draw_rect(Rect2(108 + mote * 47, 64 + paper_dust_y, 1, 1), Color("#d0c4a8", 0.18))
    elif room == 9:
        # The dead vending display occasionally tries to come back on.
        var vending_pulse := pow(maxf(0.0, sin(ambience_clock * 0.9)), 10.0)
        draw_rect(Rect2(126, 62, 67, 3), Color("#8ab1a0", 0.08 + vending_pulse * 0.25))
        draw_rect(Rect2(139, 86, 4, 2), Color("#b48b58", 0.18 + vending_pulse * 0.35))
    elif room == 10:
        # One locker door gives a barely visible metallic shiver.
        var locker_rattle := absf(sin(ambience_clock * 19.0)) if sin(ambience_clock * 0.31) > 0.94 else 0.0
        draw_line(Vector2(233, 58), Vector2(233 + locker_rattle, 115), Color("#b2b9ae", 0.18 + locker_rattle * 0.28), 1)
        draw_rect(Rect2(236, 84, 2, 3), Color("#c5a36d", 0.25 + locker_rattle * 0.5))
    elif room == 11:
        # Medical monitor heartbeat trace, with a quiet pulse in the status lamp.
        var beat := fposmod(ambience_clock * 1.15, 1.0)
        var pulse := 0.16 + 0.22 * exp(-pow((beat - 0.18) * 18.0, 2.0))
        var trace := [Vector2(218, 86), Vector2(228, 86), Vector2(233, 83), Vector2(238, 92), Vector2(243, 70), Vector2(248, 96), Vector2(253, 85), Vector2(270, 85)]
        for segment in range(trace.size() - 1):
            draw_line(trace[segment], trace[segment + 1], Color("#9fc1a6", pulse), 1)
        draw_circle(Vector2(84, 60), 2.0, Color("#b64b3c", pulse + 0.12))
    elif room == 12:
        # Loading-bay warning beacon sweeps a narrow red reflection across the floor.
        var beacon := 0.25 + 0.65 * absf(sin(ambience_clock * 2.7))
        draw_circle(Vector2(286, 53), 5.0, Color("#b94c3b", beacon * 0.22))
        draw_rect(Rect2(282, 50, 8, 2), Color("#d56a4c", beacon))
        draw_rect(Rect2(250 + sin(ambience_clock * 1.8) * 12.0, 132, 22, 1), Color("#a95a43", 0.12))
    elif room == 13:
        # Dust falls through a broken warehouse skylight.
        for dust in range(5):
            var dust_y := fposmod(ambience_clock * (3.0 + float(dust) * 0.45) + float(dust * 23), 78.0)
            var dust_x := 45.0 + float(dust * 51) + sin(ambience_clock + dust) * 2.0
            draw_rect(Rect2(dust_x, 45.0 + dust_y, 1, 1), Color("#d0bd96", 0.22))
    elif room == 14:
        # Condensation escapes from a pipe in the service tunnel.
        var steam_phase := fposmod(ambience_clock * 5.0, 24.0)
        for puff in range(3):
            var steam_y := 91.0 - steam_phase - float(puff * 7)
            var steam_alpha := maxf(0.0, 0.16 - float(puff) * 0.035 - steam_phase * 0.003)
            draw_rect(Rect2(274.0 + sin(ambience_clock * 1.7 + puff) * 2.0, steam_y, 3, 2), Color("#aab8b0", steam_alpha))

func _draw_bathroom_body() -> void:
    # Non-graphic body sprite, revealed from the third night onward.
    var light_pulse := 0.72 + 0.28 * absf(sin(ambience_clock * 1.7))
    draw_rect(Rect2(202, 121, 96, 5), Color("#080b0c", 0.72))
    if human_sprite_textures.size() > 6 and human_sprite_textures[6] is Texture2D:
        draw_texture_rect(human_sprite_textures[6], Rect2(202, 83, 96, 48), false)
    # The access badge catches the unstable ceiling light.
    draw_rect(Rect2(251, 111, 9, 6), Color("#c2b493", light_pulse * 0.88))
    draw_rect(Rect2(253, 113, 5, 1), Color("#4c5a54", light_pulse))
    if not bathroom_body_found:
        _pixel_text("E: ОСМОТРЕТЬ", 126, 91, Color("#c7b38f", light_pulse))


func _draw_room_lighting() -> void:
    # Room-specific practical lighting: every space has its own temperature and failure state.
    var base_tint := Color("#071014")
    var base_alpha := 0.19 + 0.07 * flicker
    match room:
        0:
            base_tint = Color("#071018")
            base_alpha = 0.14 + 0.05 * flicker
        2, 5, 12:
            base_tint = Color("#10100d")
            base_alpha = 0.23 + 0.10 * flicker
        4:
            base_tint = Color("#07130e")
            base_alpha = 0.42
        8, 14, 21:
            base_tint = Color("#100b0b")
            base_alpha = 0.31 + 0.12 * flicker
        15:
            base_tint = Color("#080d17")
            base_alpha = 0.28 + 0.06 * flicker
        _:
            base_tint = Color("#091114")
            base_alpha = 0.22 + 0.08 * flicker
    draw_rect(Rect2(0, 0, W, H), Color(base_tint, clampf(base_alpha, 0.0, 0.72)))
    # Ceiling fixtures cast separate pools instead of identical circles in every room.
    if room != 4:
        var fixture_xs: Array = [48, 160, 272]
        for i in range(fixture_xs.size()):
            var fx := float(fixture_xs[i])
            var phase := sin(ambience_clock * (2.1 + float(i) * 0.37) + float(room) * 0.8)
            var glow := (0.035 + 0.025 * absf(phase)) * (0.45 + flicker * 0.55)
            var lamp_color := Color("#d4bd8c")
            if room in [5, 8, 14]:
                lamp_color = Color("#d18b62")
            if power < 18.0:
                lamp_color = Color("#b84d3e")
                glow *= 0.35
            draw_circle(Vector2(fx, 30), 10.0, Color(lamp_color, glow))
            draw_rect(Rect2(fx - 5.0, 25.0, 10.0, 2.0), Color("#b9ad91", 0.10 + glow))
    else:
        # Outdoor park light comes from distant lamps and moonlight, never office fixtures.
        for lx in [34.0, 160.0, 286.0]:
            var park_glow := 0.025 + 0.018 * absf(sin(ambience_clock * 0.7 + lx))
            draw_circle(Vector2(lx, 56.0), 17.0, Color("#c6b98a", park_glow))
    if flashlight and not camera_mode and not in_locker:
        var origin := Vector2(player_x + facing * 7.0, 113.0)
        var tip := Vector2(player_x + facing * 112.0, 72.0)
        var near_a := origin + Vector2(0, -3)
        var near_b := origin + Vector2(0, 3)
        var far_a := tip + Vector2(0, -25)
        var far_b := tip + Vector2(0, 25)
        var beam := PackedVector2Array([near_a, far_a, far_b, near_b])
        draw_colored_polygon(beam, Color("#f2dba9", 0.075))
        draw_line(origin, tip, Color("#f6e2b5", 0.18), 1.5)
        for i in range(4):
            var mote_x := player_x + facing * float(28 + i * 19)
            var mote_y := 103.0 - float(i * 5) + sin(ambience_clock * 1.7 + i) * 2.0
            draw_rect(Rect2(mote_x, mote_y, 1.0, 1.0), Color("#f4dfb2", 0.32))
    if power < 18.0:
        var pulse := 0.025 + 0.035 * absf(sin(ambience_clock * 13.0))
        draw_rect(Rect2(0, 0, W, H), Color("#4b100b", pulse))
    # Restrained 2D lens falloff gives the room edges depth without shaders or blur.
    var edge_breathe := 0.012 + 0.008 * absf(sin(ambience_clock * 0.42))
    draw_rect(Rect2(0, 0, W, 5), Color("#020608", edge_breathe + 0.025))
    draw_rect(Rect2(0, H - 5, W, 5), Color("#020608", edge_breathe + 0.035))
    draw_rect(Rect2(0, 5, 4, H - 10), Color("#020608", edge_breathe))
    draw_rect(Rect2(W - 4, 5, 4, H - 10), Color("#020608", edge_breathe))
    # Occasional faint horizontal phosphor bands are strongest around powered screens.
    if room == 8 or room == 11:
        var band_y := fposmod(ambience_clock * 9.0, float(H))
        draw_rect(Rect2(0, band_y, W, 1), Color("#b6c9b8", 0.025))

func _draw_canister_props() -> void:
    for i in range(2):
        var can_x := 72.0 if i == 0 else 214.0
        if not canister_pickups[i]:
            draw_rect(Rect2(can_x - 8.0, 101, 16, 24), Color("#252b28"))
            draw_rect(Rect2(can_x - 8.0, 101, 16, 24), Color("#0b1011"), false, 1)
            draw_rect(Rect2(can_x - 6.0, 104, 12, 18), Color("#a16b3e"))
            draw_rect(Rect2(can_x - 6.0, 104, 12, 18), Color("#2a2119"), false, 1)
            draw_rect(Rect2(can_x - 3.0, 97, 6, 5), Color("#b9a783"))
            draw_rect(Rect2(can_x - 3.0, 97, 6, 5), Color("#252b28"), false, 1)
            draw_rect(Rect2(can_x - 4.0, 110, 8, 2), Color("#d0b181"))
            draw_rect(Rect2(can_x - 4.0, 110, 8, 2), Color("#493323"), false, 1)

func _draw_surface_wear() -> void:
    # Layered grime, worn paint, ceiling fixtures and floor scuffs to break the flat block look.
    for i in range(18):
        var sx := float((i * 47 + room * 19) % 310) + 5.0
        var sy := float(40 + (i * 29 + room * 11) % 244)
        var width := float(3 + (i * 7) % 13)
        draw_line(Vector2(sx, sy), Vector2(sx + width, sy + float((i % 3) - 1)), Color(0.025, 0.03, 0.028, 0.22), 1)
    for x in [42, 160, 278]:
        draw_rect(Rect2(x-8, 24, 16, 3), Color("#171d1d"))
        draw_rect(Rect2(x-5, 27, 10, 2), Color("#a18b68", 0.22 + 0.08 * flicker))
        draw_circle(Vector2(x, 30), 2.0, Color("#c7b184", 0.12 + 0.08 * flicker))
    for i in range(12):
        var fx := float((i * 31 + room * 13) % 316)
        var fy := float(138 + (i * 17) % 38)
        draw_line(Vector2(fx, fy), Vector2(fx + 4 + (i % 7), fy + 1), Color("#171a18", 0.32), 1)
    draw_rect(Rect2(0, 128, W, 4), Color("#0c1112", 0.48))
    if room != 4:
        draw_rect(Rect2(12, 39, 3, 83), Color("#0b1011", 0.38))
        draw_rect(Rect2(305, 39, 3, 83), Color("#0b1011", 0.38))

func _draw_room_details() -> void:
    draw_rect(Rect2(10, 34, 300, 3), Color("#59615b"))
    for x in [18, 74, 130, 186, 242, 298]:
        draw_rect(Rect2(x, 37, 2, 6), Color("#8d826b"))
    draw_rect(Rect2(0, 128, W, 4), Color("#151b1c"))
    draw_rect(Rect2(14, 48, 42, 34), Color("#12191c"))
    draw_rect(Rect2(16, 50, 38, 30), Color("#313a3a"))
    draw_rect(Rect2(20, 54, 30, 2), Color("#59615b"))
    draw_rect(Rect2(20, 62, 24, 2), Color("#59615b"))
    if room == 1:
        for x in [76, 158, 238]:
            draw_rect(Rect2(x, 52, 18, 76), Color("#101619"))
            draw_rect(Rect2(x+2, 54, 14, 72), Color("#3a403b"))
    elif room == 2:
        for x in [42, 112, 182, 252]:
            draw_rect(Rect2(x, 94, 44, 34), Color("#171d1e"))
            draw_rect(Rect2(x+3, 98, 38, 26), Color("#4b4438"))
    elif room == 3:
        draw_rect(Rect2(205, 48, 72, 66), Color("#0d1718"))
        draw_rect(Rect2(211, 54, 60, 54), Color("#58605a"))
        draw_rect(Rect2(218, 59, 46, 42), Color("#1b2526"))
        draw_rect(Rect2(224, 66, 34, 28), Color("#748078"))
        draw_rect(Rect2(42, 95, 30, 30), Color("#d0c7b2"))
    if room == 4:
        for x in [18, 90, 160, 240, 296]:
            draw_rect(Rect2(x, 52, 4, 80), Color("#11191a"))
            draw_circle(Vector2(x+2, 48), 12, Color("#2d4039"))
            draw_circle(Vector2(x-4, 51), 8, Color("#344b40"))
        draw_rect(Rect2(0, 125, W, 7), Color("#4a4435"))
    if room == 5:
        draw_rect(Rect2(116, 62, 88, 66), Color("#101719"))
        draw_rect(Rect2(122, 68, 76, 54), Color("#424b47"))
        draw_rect(Rect2(132, 76, 56, 22), Color("#101719"))
        draw_rect(Rect2(140, 80, 40, 4), Color("#c17c45" if generator_on else "#593c2b"))

func _draw_office() -> void:
    # Office architecture, desk and CCTV wall are baked into the detailed room plate.
    # Ivan's assigned locker visibly holds the starter field equipment until collected.
    if not (flashlight_owned and tablet_owned):
        draw_rect(Rect2(204, 65, 43, 61), Color("#252c2a"))
        draw_rect(Rect2(204, 65, 43, 61), Color("#9b896c"), false, 1)
        draw_rect(Rect2(208, 69, 35, 53), Color("#111819"))
        draw_line(Vector2(225, 70), Vector2(225, 121), Color("#59635b"), 1)
        draw_rect(Rect2(237, 91, 3, 7), Color("#b7a17b"))
        draw_rect(Rect2(211, 76, 11, 5), Color("#a8a08b"))
        draw_rect(Rect2(228, 77, 9, 3), Color("#8d9c99"))
        draw_rect(Rect2(211, 91, 14, 2), Color("#59635b"))
        _pixel_text("ИВАН / СОТРУДНИК", 207, 117, Color("#c2b79e"))
        if absf(player_x - 224.0) < 27.0:
            _pixel_text("E: СНАРЯЖЕНИЕ", 188, 58, Color("#e0c69a"))
    if left_shutter:
        draw_rect(Rect2(4, 48, 58, 76), Color("#3d4543"))
        draw_rect(Rect2(4, 48, 58, 76), Color("#12191a"), false, 1)
        for y in range(53, 121, 7):
            draw_line(Vector2(5,y), Vector2(61,y), Color("#202829"), 2)
        draw_rect(Rect2(8, 51, 50, 2), Color("#899087", 0.55))
    if right_shutter:
        draw_rect(Rect2(258, 48, 58, 76), Color("#3d4543"))
        draw_rect(Rect2(258, 48, 58, 76), Color("#12191a"), false, 1)
        for y in range(53, 121, 7):
            draw_line(Vector2(259,y), Vector2(315,y), Color("#202829"), 2)
        draw_rect(Rect2(262, 51, 50, 2), Color("#899087", 0.55))
    if left_shutter or right_shutter:
        _pixel_text("ЗАСЛОНКИ ЗАКРЫТЫ / РАСХОД ЭНЕРГИИ", 68, 72, Color("#d19b69"))

func _draw_generator() -> void:
    # Compact mechanical status panel: readable at phone scale, no heavy effects.
    var fuel_ratio := clampf(fuel / 150.0, 0.0, 1.0)
    var running_pulse := 0.5 + 0.5 * sin(ambience_clock * 8.0)
    draw_rect(Rect2(113, 51, 94, 14), Color("#101718", 0.88))
    draw_rect(Rect2(113, 51, 94, 14), Color("#68736b", 0.72), false, 1.0)
    if generator_on:
        draw_circle(Vector2(121, 58), 2.0, Color("#8fc18a", 0.65 + running_pulse * 0.3))
        _pixel_text("РАБОТАЕТ", 129, 61, Color("#a9c49b"))
    else:
        draw_circle(Vector2(121, 58), 2.0, Color("#b65d4b", 0.75))
        _pixel_text("ОСТАНОВЛЕН", 129, 61, Color("#c58b77"))
    draw_rect(Rect2(113, 68, 94, 8), Color("#080e10"))
    draw_rect(Rect2(114, 69, 92, 6), Color("#26302d"))
    if fuel_ratio > 0.0:
        var fuel_color := Color("#c18d4e") if fuel_ratio > 0.25 else Color("#d46c51")
        draw_rect(Rect2(114, 69, 92.0 * fuel_ratio, 6), fuel_color)
    if generator_on:
        var rotor_angle := ambience_clock * 7.0
        for i in range(4):
            var angle := rotor_angle + float(i) * PI * 0.5
            var end := Vector2(160, 99) + Vector2(cos(angle), sin(angle)) * 14.0
            draw_line(Vector2(160, 99), end, Color("#d89a50"), 3)
        draw_circle(Vector2(160, 99), 4, Color("#f0c47e"))
        var vibration := 0.35 + running_pulse * 0.65
        draw_line(Vector2(136, 117), Vector2(184, 117), Color("#b18a57", 0.22 + vibration * 0.18), 1)
    else:
        draw_circle(Vector2(160, 99), 5, Color("#353d38"))
        draw_circle(Vector2(160, 99), 2, Color("#69766b", 0.45))
    if generator_on and fuel <= 25.0:
        var warning := 0.45 + running_pulse * 0.45
        draw_rect(Rect2(111, 82, 98, 12), Color("#351711", 0.55 + warning * 0.2))
        _pixel_text("МАЛО ТОПЛИВА", 126, 91, Color("#e08a70", warning))
    elif not generator_on and canisters > 0:
        _pixel_text("E — УСТАНОВИТЬ КАНИСТРУ", 92, 128, Color("#d4c39f"))
    elif not generator_on:
        _pixel_text("НУЖНА КАНИСТРА", 119, 128, Color("#b98c73"))
    _pixel_text("ТОПЛИВО %03d СЕК." % int(fuel), 112, 145, Color("#d4c39f"))

func _draw_park() -> void:
    draw_rect(Rect2(0, 100, W, 80), Color("#252c27"))
    draw_rect(Rect2(0, 125, W, 55), Color("#34382f"))
    draw_rect(Rect2(25, 82, 4, 48), Color("#121a19"))
    draw_rect(Rect2(23, 70, 8, 18), Color("#b58b57"))
    draw_rect(Rect2(75, 96, 4, 32), Color("#101817"))
    draw_rect(Rect2(72, 89, 10, 10), Color("#4e5b4b"))
    draw_rect(Rect2(230, 93, 4, 35), Color("#121817"))
    draw_rect(Rect2(226, 85, 12, 10), Color("#435144"))
    draw_rect(Rect2(132, 112, 58, 12), Color("#27251f"))
    draw_rect(Rect2(137, 108, 48, 4), Color("#79654b"))
    _pixel_text("PUBLIC PARK", 116, 48, Color("#9c9b82"))

func _draw_props() -> void:
    if room == 2:
        draw_rect(Rect2(38, 62, 48, 32), Color("#4b4338"))
        draw_rect(Rect2(43, 67, 38, 22), Color("#191f20"))
        draw_rect(Rect2(100, 54, 30, 38), Color("#343b38"))
        draw_rect(Rect2(103, 58, 24, 30), Color("#75715e"))
        for i in range(2):
            var can_x := 72.0 if i == 0 else 214.0
            if not canister_pickups[i]:
                draw_rect(Rect2(can_x - 7.0, 101, 14, 24), Color("#4b5148"))
                draw_rect(Rect2(can_x - 5.0, 96, 10, 6), Color("#85816b"))
                draw_rect(Rect2(can_x - 3.0, 108, 6, 8), Color("#a16b3e"))
                draw_rect(Rect2(can_x - 2.0, 98, 4, 3), Color("#c0b38b"))
    if room == 3:
        draw_rect(Rect2(50, 105, 28, 26), Color("#b5b2a4"))
        draw_rect(Rect2(53, 101, 22, 7), Color("#d5d0bc"))
        draw_rect(Rect2(55, 112, 18, 15), Color("#3b4542"))

func _draw_expanded_room(room_id: int) -> void:
    # Each new location has its own large architectural landmarks and prop silhouettes.
    match room_id:
        6:
            draw_rect(Rect2(18, 52, 284, 76), Color("#252c29"))
            draw_rect(Rect2(32, 70, 92, 48), Color("#101718"))
            draw_rect(Rect2(36, 74, 84, 38), Color("#4b5148"))
            draw_rect(Rect2(176, 46, 112, 70), Color("#171f20"))
            draw_rect(Rect2(184, 54, 96, 54), Color("#353d38"))
            draw_rect(Rect2(100, 103, 120, 19), Color("#544638"))
            _pixel_text("HOPPER INC.", 116, 86, Color("#c1a77d"))
        7:
            for x in [28, 92, 156, 220, 284]:
                draw_rect(Rect2(x, 44, 24, 84), Color("#101719"))
                for y in range(52, 119, 13):
                    draw_rect(Rect2(x+3, y, 18, 2), Color("#88775c"))
                    draw_rect(Rect2(x+4, y+3, 14, 7), Color("#75644e") if (x+y)%3==0 else Color("#454b47"))
            draw_rect(Rect2(120, 102, 80, 18), Color("#292722"))
            _pixel_text("АРХИВ / ДЕЛА", 119, 38, Color("#b9a783"))
        8:
            draw_rect(Rect2(24, 43, 272, 78), Color("#101719"))
            for i in range(4):
                var sx := 34 + i*64
                draw_rect(Rect2(sx, 51, 56, 38), Color("#293d3b"))
                draw_rect(Rect2(sx+3, 54, 50, 30), Color("#52645b") if i%2==0 else Color("#293b3d"))
                draw_line(Vector2(sx+3, 67), Vector2(sx+53, 67), Color("#111a1b"), 1)
            draw_rect(Rect2(72, 101, 176, 22), Color("#37312a"))
            _pixel_text("SECURITY / CCTV", 112, 39, Color("#a8b7a4"))
        9:
            for tx in [32, 194]:
                draw_rect(Rect2(tx, 78, 82, 11), Color("#66513b"))
                draw_rect(Rect2(tx+6, 89, 5, 37), Color("#454b47"))
                draw_rect(Rect2(tx+72, 89, 5, 37), Color("#454b47"))
            draw_rect(Rect2(126, 54, 68, 46), Color("#101719"))
            draw_rect(Rect2(132, 60, 56, 34), Color("#45534a"))
            _pixel_text("CAFETERIA", 130, 48, Color("#c1ad8c"))
        10:
            for x in range(28, 300, 34):
                draw_rect(Rect2(x, 48, 28, 78), Color("#252e2f"))
                draw_rect(Rect2(x+3, 52, 22, 70), Color("#4b5551"))
                draw_rect(Rect2(x+7, 58, 2, 2), Color("#b69b70"))
                draw_line(Vector2(x+22, 55), Vector2(x+22, 118), Color("#222a29"), 1)
            _pixel_text("STAFF LOCKERS", 112, 38, Color("#b6a78b"))
        11:
            draw_rect(Rect2(40, 76, 110, 40), Color("#b1b2a4"))
            draw_rect(Rect2(44, 72, 102, 9), Color("#d0cdbb"))
            draw_rect(Rect2(48, 85, 94, 26), Color("#5d665f"))
            draw_rect(Rect2(207, 48, 68, 74), Color("#12191b"))
            draw_rect(Rect2(214, 55, 54, 60), Color("#47534e"))
            draw_rect(Rect2(237, 61, 8, 42), Color("#b8b8a7"))
            draw_rect(Rect2(220, 78, 42, 8), Color("#b8b8a7"))
            _pixel_text("FIRST AID", 218, 42, Color("#c2c6b7"))
        12:
            draw_rect(Rect2(22, 39, 276, 88), Color("#101719"))
            for y in range(48, 122, 12):
                draw_line(Vector2(28, y), Vector2(292, y), Color("#59615b"), 2)
            draw_rect(Rect2(42, 99, 62, 28), Color("#514638"))
            draw_rect(Rect2(49, 91, 48, 10), Color("#80694c"))
            draw_rect(Rect2(218, 90, 62, 36), Color("#3b403b"))
            _pixel_text("LOADING BAY", 116, 32, Color("#c0aa82"))
        13:
            for i in range(3):
                var sy := 54 + i*25
                draw_rect(Rect2(34, sy, 252, 5), Color("#454b47"))
                for j in range(6):
                    draw_rect(Rect2(40+j*40, sy-13, 30, 13), Color("#514638") if (i+j)%2==0 else Color("#3e4943"))
            _pixel_text("СКЛАД / СЕКТОР", 121, 39, Color("#b8a47f"))
        14:
            draw_rect(Rect2(0, 36, W, 8), Color("#535a53"))
            draw_rect(Rect2(0, 42, W, 86), Color("#101719"))
            for x in range(18, 320, 38):
                draw_rect(Rect2(x, 48, 5, 76), Color("#454b47"))
                draw_rect(Rect2(x+9, 57, 14, 3), Color("#8d826b"))
            draw_rect(Rect2(120, 70, 80, 58), Color("#252d2b"))
            _pixel_text("MAINTENANCE", 112, 33, Color("#b7a27c"))
        15:
            draw_rect(Rect2(0, 36, W, 96), Color("#11191d"))
            for x in range(0, W, 32):
                draw_line(Vector2(x, 38), Vector2(x+12, 132), Color("#303a3a"), 2)
            draw_rect(Rect2(0, 126, W, 54), Color("#343832"))
            draw_rect(Rect2(24, 63, 42, 65), Color("#222b2b"))
            draw_rect(Rect2(252, 63, 42, 65), Color("#222b2b"))
            for i in range(8):
                var wx := float((i*41+int(ambience_clock*5.0))%W)
                draw_rect(Rect2(wx, 25.0+float((i*13)%20), 2, 2), Color("#b6aa8a", 0.45))
            _pixel_text("КРЫША / СЕКТОР", 132, 33, Color("#b6a889"))

func _draw_pixel_box(rect: Rect2, fill: Color, outline: Color = Color("#080d0e"), outline_width: float = 1.0) -> void:
    draw_rect(rect, fill)
    if outline_width > 0.0:
        draw_rect(rect, outline, false, outline_width)

func _draw_player() -> void:
    var moving: bool = absf(player_move_axis) > 0.01 or absf(player_depth_axis) > 0.01
    var frame_index := 0
    if moving:
        frame_index = 1 if int(ambience_clock * 8.0) % 2 == 0 else 2
    if player_sprite_textures.size() > frame_index and player_sprite_textures[frame_index] is Texture2D:
        var sprite: Texture2D = player_side_textures[frame_index] if player_side_textures.size() > frame_index and player_side_textures[frame_index] is Texture2D else player_sprite_textures[frame_index]
        if depth_facing < 0 and player_back_textures.size() > frame_index and player_back_textures[frame_index] is Texture2D:
            sprite = player_back_textures[frame_index]
        elif depth_facing > 0 and player_front_textures.size() > frame_index and player_front_textures[frame_index] is Texture2D:
            sprite = player_front_textures[frame_index]
        var player_action := player_action_override if not player_action_override.is_empty() else ("run" if player_is_running else ("walk" if moving else "idle"))
        var player_frames: Array = player_animation_textures.get(player_action, [])
        if player_frames.size() == 24:
            var player_frame: Dictionary = player_frames[int(floor(ambience_clock * (12.0 if player_is_running else (8.5 if moving else 2.4)))) % 24]
            var animated_player = sprite
            var player_frame_path := str(player_frame.get("side_path", ""))
            if depth_facing < 0:
                player_frame_path = str(player_frame.get("back_path", player_frame_path))
            elif depth_facing > 0:
                player_frame_path = str(player_frame.get("front_path", player_frame_path))
            var player_frame_texture := _load_animation_texture(player_frame_path)
            if player_frame_texture is Texture2D:
                animated_player = player_frame_texture
            if animated_player is Texture2D:
                sprite = animated_player
        var depth_scale := lerpf(0.82, 1.0, inverse_lerp(105.0, 143.0, player_y))
        var bob := absf(sin(ambience_clock * 8.0)) * 1.0 if moving or absf(player_depth_axis) > 0.01 else sin(ambience_clock * 1.6) * 0.45
        draw_rect(Rect2(player_x - 12.0 * depth_scale, player_y, 24.0 * depth_scale, 3), Color("#05090a", 0.55))
        # Horizontal motion uses the side view; depth motion selects front or rear view.
        draw_set_transform(Vector2(player_x, player_y - 24.0 * depth_scale + bob), 0.0, Vector2(float(facing) if depth_facing == 0 else 1.0, depth_scale))
        var player_draw_rect := Rect2(-16, -24, 32, 48)
        if _uses_full_release_player():
            # Match the old SVG player's visible 24x45px silhouette using the new 112x128 canvas.
            player_draw_rect = Rect2(-31, -46, 62, 70)
        draw_texture_rect(sprite, player_draw_rect, false)
        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
        if flashlight:
            var hand_x := player_x + facing * 10.0
            var hand_y := player_y - 19.0
            draw_rect(Rect2(hand_x - 1, hand_y, 3, 5), Color("#d0b38b"))
            draw_line(Vector2(hand_x, hand_y + 1.0), Vector2(hand_x + facing * 42.0, hand_y - 12.0), Color(0.98, 0.88, 0.66, 0.12), 9)
        if moving:
            # Tiny contact scuffs and dust kicks sell the footfall without costly particles.
            var step_phase := fposmod(ambience_clock * 8.0, 1.0)
            var foot_side := -1.0 if step_phase < 0.5 else 1.0
            var foot_x := player_x + foot_side * 4.0
            var impact := pow(maxf(0.0, sin(step_phase * PI)), 3.0)
            draw_line(Vector2(foot_x - 4.0, 144.0), Vector2(foot_x + 3.0, 144.0), Color("#c1b397", 0.10 + impact * 0.16), 1)
            if impact > 0.78:
                var kick_x := player_x - float(facing) * 7.0
                draw_rect(Rect2(kick_x, 140.0, 1.0, 1.0), Color("#b7ad94", 0.20))
                draw_rect(Rect2(kick_x - 3.0, 137.0, 1.0, 1.0), Color("#b7ad94", 0.13))
        else:
            # Idle breathing catches a faint highlight on the badge and shoulder seam.
            var breath_light := 0.035 + 0.025 * absf(sin(ambience_clock * 1.6))
            draw_rect(Rect2(player_x + float(facing) * 3.0, 104.0 + bob, 1.0, 5.0), Color("#d1c2a2", breath_light))
        return
    # Fallback silhouette if SVG import is unavailable.
    var breath := sin(ambience_clock * 1.6) * 0.65
    draw_rect(Rect2(player_x - 10, player_y, 20, 3), Color("#05090a", 0.55))
    _draw_pixel_box(Rect2(player_x - 7, 133, 6, 10), Color("#151b1d"))
    _draw_pixel_box(Rect2(player_x + 2, 133, 6, 10), Color("#252d2d"))
    _draw_pixel_box(Rect2(player_x - 8, 115 + breath, 16, 20), Color("#1b2426"))
    _draw_pixel_box(Rect2(player_x - 6, 104 + breath, 12, 12), Color("#9b8067"), Color("#332820"))

func _draw_mascot_animation_overlay(index: int, x: float, y: float) -> void:
    # Small frame-by-frame details make the static portrait assets feel alive at 320x180.
    var blink_period := 5.2 + float(index) * 0.43
    var blink_phase := fposmod(ambience_clock + float(index) * 1.61, blink_period)
    var blink := blink_phase < 0.14 or (blink_phase > blink_period - 0.08 and blink_phase < blink_period)
    var eye_y := y - 60.0
    var eye_color: Color = [Color("#8c6847"), Color("#aaa59a"), Color("#3d9b78"), Color("#c2c6ba"), Color("#716054")][index]
    if blink:
        draw_rect(Rect2(x - 11.0, eye_y, 7.0, 2.0), eye_color)
        draw_rect(Rect2(x + 4.0, eye_y, 7.0, 2.0), eye_color)
    else:
        var glint := 0.22 + 0.18 * absf(sin(ambience_clock * 2.4 + float(index)))
        draw_rect(Rect2(x - 8.0, eye_y + 1.0, 2.0, 2.0), Color(0.95, 0.91, 0.79, glint))
        draw_rect(Rect2(x + 7.0, eye_y + 1.0, 2.0, 2.0), Color(0.95, 0.91, 0.79, glint))
    var breath := sin(ambience_clock * (1.25 + float(index) * 0.08) + float(index)) * 0.8
    draw_line(Vector2(x - 8.0, y - 27.0 + breath), Vector2(x + 8.0, y - 27.0 + breath), Color(0.78, 0.72, 0.62, 0.10), 1)

    # Each mascot has a tiny signature motion, visible even in a distant CCTV feed.
    match index:
        0:
            # Bublik's whiskers twitch as he sniffs the air.
            var sniff := sin(ambience_clock * 8.5) * 1.4
            draw_line(Vector2(x - 5.0, y - 54.0), Vector2(x - 12.0, y - 56.0 + sniff), Color("#b8a58b", 0.42), 1)
            draw_line(Vector2(x + 5.0, y - 54.0), Vector2(x + 12.0, y - 56.0 - sniff), Color("#b8a58b", 0.42), 1)
        1:
            # Miss Murr's ears make a restrained, asymmetric listening twitch.
            var ear_twitch := sin(ambience_clock * 2.3 + 0.7) * 1.8
            draw_line(Vector2(x - 10.0, y - 91.0), Vector2(x - 13.0 - ear_twitch, y - 101.0), Color("#b9aaa0", 0.38), 1)
            draw_line(Vector2(x + 10.0, y - 91.0), Vector2(x + 13.0 + ear_twitch * 0.35, y - 100.0), Color("#b9aaa0", 0.30), 1)
        2:
            # Madam Saldo gives a short feather-fan shiver.
            var feather := absf(sin(ambience_clock * 4.1)) * 2.0
            draw_line(Vector2(x - 15.0, y - 39.0), Vector2(x - 20.0 - feather, y - 34.0), Color("#8da88d", 0.38), 1)
            draw_line(Vector2(x + 15.0, y - 39.0), Vector2(x + 20.0 + feather, y - 34.0), Color("#8da88d", 0.38), 1)
        3:
            # Ping exhales a brief cold puff that fades before the next breath.
            var cold_pulse := pow(maxf(0.0, sin(ambience_clock * 1.1 + 1.0)), 8.0)
            draw_rect(Rect2(x - 2.0, y - 48.0, 4.0, 1.0), Color("#c4d8d8", cold_pulse * 0.24))
            draw_rect(Rect2(x + 3.0, y - 50.0, 2.0, 1.0), Color("#c4d8d8", cold_pulse * 0.14))
        4:
            # Hopper's head makes a tiny mechanical correction, never a natural sway.
            if not hopper_was_watched:
                var servo_tick := sin(ambience_clock * 0.9) * 0.6
                draw_line(Vector2(x - 4.0, y - 84.0), Vector2(x - 4.0 + servo_tick, y - 81.0), Color("#b59a72", 0.24), 1)
    if index == 4:
        # Occasional light catches exposed spring hardware; Hopper stays unnaturally still when watched.
        var metal_flash := pow(maxf(0.0, sin(ambience_clock * 0.7 + 1.2)), 18.0) * (0.25 if hopper_was_watched else 0.8)
        draw_rect(Rect2(x - 14.0, y - 35.0, 3.0, 2.0), Color(0.78, 0.68, 0.51, metal_flash))
        draw_rect(Rect2(x + 11.0, y - 42.0, 2.0, 3.0), Color(0.78, 0.68, 0.51, metal_flash))

func _draw_mascot(index: int, x: float, y: float) -> void:
    var c: Color = MASCOT_COLORS[index]
    if index < mascot_sprite_textures.size() and mascot_sprite_textures[index] is Texture2D:
        var sprite_phase: float = sin(ambience_clock * (1.7 + float(index) * 0.13) + float(index))
        var sharing_room := enemy_room[index] == room
        var closing_distance := sharing_room and not camera_mode and not in_locker and absf(player_x - x) > 2.0
        # The gait becomes more urgent as a mascot gets closer, giving a readable danger cue.
        var approach_strength: float = clampf(1.0 - absf(player_x - x) / 150.0, 0.0, 1.0) if closing_distance else 0.0
        var stride_rate: float = [9.5, 7.2, 6.4, 8.2, 5.2][index] * lerpf(0.82, 1.22, approach_strength)
        var stride := sin(ambience_clock * stride_rate + float(index) * 1.9)
        var sprite_bob: float = sprite_phase * float([1.35, 0.65, 0.8, 0.45, 1.0][index])
        var sprite_sway: float = sprite_phase * float([1.8, 0.7, 0.9, 0.35, 0.45][index])
        var sprite_rotation: float = sprite_phase * float([0.035, 0.018, 0.025, 0.012, 0.008][index])
        if closing_distance:
            # Distinct stride rhythms keep each mascot readable while it closes in.
            sprite_bob += absf(stride) * lerpf(0.65, [2.4, 1.55, 1.3, 1.9, 0.72][index], approach_strength)
            sprite_sway += stride * lerpf(0.35, [1.55, 0.7, 0.95, 1.05, 0.28][index], approach_strength)
            sprite_rotation += stride * lerpf(0.008, [0.032, 0.018, 0.024, 0.026, 0.008][index], approach_strength)
        var sprite_width := 58.0 if index != 4 else 64.0
        var sprite_height := 100.0 if index != 4 else 108.0
        # The archived release frames are authored on a 112x128 canvas. Draw them at native
        # canvas size so their visible alpha bounds match the previous 96x144/128x192 sprites.
        var render_width := 112.0 if _uses_full_release_mascot(index) else sprite_width
        var render_height := 128.0 if _uses_full_release_mascot(index) else sprite_height
        var depth_scale: float = lerpf(0.82, 1.0, inverse_lerp(105.0, 143.0, y))
        var depth_delta: float = y - player_y
        if index == 4 and hopper_was_watched:
            sprite_bob = 0.0
            sprite_sway = 0.0
            sprite_rotation = 0.0
        # Ground shadow and subtle squash/stretch make the idle cycles readable at phone scale.
        draw_rect(Rect2(x - sprite_width * depth_scale * 0.22, y - 2.0, sprite_width * depth_scale * 0.44, 3.0), Color("#05090a", 0.48))
        var stretch := 1.0 + absf(sprite_phase) * 0.012
        var sprite_facing := float(enemy_facing[index])
        if enemy_room[index] == room and absf(player_x - x) > 2.0:
            sprite_facing = -1.0 if player_x < x else 1.0
        draw_set_transform(Vector2(x + sprite_sway, y + sprite_bob), sprite_rotation, Vector2(sprite_facing * depth_scale / stretch, stretch * depth_scale))
        var directional_texture = mascot_side_textures[index] if mascot_side_textures.size() > index and mascot_side_textures[index] is Texture2D else mascot_sprite_textures[index]
        # Each mascot now uses two separately authored walk poses, with matching front/rear/side silhouettes.
        var walk_frame := int(floor(ambience_clock * (7.0 + float(index) * 0.35))) % 2
        if enemy_walking[index]:
            if walk_frame == 0:
                if depth_delta < -3.0 and mascot_walk_a_front_textures[index] is Texture2D:
                    directional_texture = mascot_walk_a_front_textures[index]
                elif depth_delta > 3.0 and mascot_walk_a_back_textures[index] is Texture2D:
                    directional_texture = mascot_walk_a_back_textures[index]
                else:
                    directional_texture = mascot_walk_a_side_textures[index] if mascot_walk_a_side_textures[index] is Texture2D else mascot_walk_a_textures[index]
            else:
                if depth_delta < -3.0 and mascot_walk_b_front_textures[index] is Texture2D:
                    directional_texture = mascot_walk_b_front_textures[index]
                elif depth_delta > 3.0 and mascot_walk_b_back_textures[index] is Texture2D:
                    directional_texture = mascot_walk_b_back_textures[index]
                else:
                    directional_texture = mascot_walk_b_side_textures[index] if mascot_walk_b_side_textures[index] is Texture2D else mascot_walk_b_textures[index]
        else:
            # Floor depth selects front/rear views; horizontal movement selects the side profile.
            if depth_delta < -3.0 and mascot_front_textures.size() > index and mascot_front_textures[index] is Texture2D:
                directional_texture = mascot_front_textures[index]
            elif depth_delta > 3.0 and mascot_back_textures.size() > index and mascot_back_textures[index] is Texture2D:
                directional_texture = mascot_back_textures[index]
            elif closing_distance and mascot_front_textures.size() > index and mascot_front_textures[index] is Texture2D:
                directional_texture = mascot_front_textures[index]
        # Select a genuinely authored animation set from the mascot's current AI state.
        if mascot_animation_textures.size() > index:
            var animation_name := "walk" if enemy_walking[index] else "idle"
            var animation_rate := 5.0
            if enemy_transition_timer[index] > 0.0:
                animation_name = "door_open" if enemy_transition_timer[index] > 0.26 else "door_close"
                animation_rate = 13.0
            elif jumpscare_time > 0.0 and last_death_index == index:
                animation_name = "jumpscare"
                animation_rate = 13.0
            elif enemy_stun_timer[index] > 0.0:
                animation_name = "damaged"
                animation_rate = 5.0
            elif enemy_state[index] == MASCOT_SEARCH:
                animation_name = "locker_search"
                animation_rate = 6.0
            elif enemy_state[index] == MASCOT_INVESTIGATE:
                animation_name = "investigate" if enemy_walking[index] else "vocalize"
                animation_rate = 5.5
            elif enemy_state[index] == MASCOT_CHASE:
                if absf(player_x - x) < 34.0:
                    animation_name = "attack"
                    animation_rate = 10.0
                else:
                    animation_name = "run"
                    animation_rate = 12.0
            elif enemy_state[index] == MASCOT_RETURN:
                animation_name = "walk"
                animation_rate = 6.5
            elif not enemy_walking[index]:
                animation_name = "idle"
                animation_rate = 2.8
            if index == 4 and hopper_was_watched:
                animation_name = "idle"
                animation_rate = 1.4
            var animation_library: Dictionary = mascot_animation_textures[index]
            var animation_frames: Array = animation_library.get(animation_name, [])
            if animation_frames.size() == 24:
                var animation_frame_index := int(floor(ambience_clock * animation_rate + float(index) * 1.7)) % 24
                var animation_frame: Dictionary = animation_frames[animation_frame_index]
                var animated_texture = directional_texture
                var mascot_frame_path := str(animation_frame.get("side_path", ""))
                if depth_delta < -3.0:
                    mascot_frame_path = str(animation_frame.get("front_path", mascot_frame_path))
                elif depth_delta > 3.0:
                    mascot_frame_path = str(animation_frame.get("back_path", mascot_frame_path))
                var mascot_frame_texture := _load_animation_texture(mascot_frame_path)
                if mascot_frame_texture is Texture2D:
                    animated_texture = mascot_frame_texture
                if animated_texture is Texture2D:
                    directional_texture = animated_texture
        draw_texture_rect(directional_texture, Rect2(-render_width * 0.5, -render_height, render_width, render_height), false)
        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
        # The release animation frames already contain authored facial motion and eye states.
        # Keep the old procedural face overlay only for legacy fallback sprites.
        if not _uses_full_release_mascot(index) and (depth_delta < -3.0 or (absf(depth_delta) <= 3.0 and closing_distance)):
            _draw_mascot_animation_overlay(index, x + sprite_sway, y + sprite_bob)
        if closing_distance:
            # Contact shadows and tiny floor ticks make the approach legible at native scale.
            var foot_phase := fposmod(ambience_clock * stride_rate + float(index) * 1.9, TAU)
            var foot_alpha := (0.06 + 0.16 * absf(sin(foot_phase))) * lerpf(0.65, 1.25, approach_strength)
            var foot_offset := 4.0 if sin(foot_phase) >= 0.0 else -4.0
            draw_line(Vector2(x + foot_offset - 2.0, y - 1.0), Vector2(x + foot_offset + 2.0, y - 1.0), Color("#c2b49a", foot_alpha), 1)
        if index == 4 and threat > 0.35:
            var eye_glow := 0.08 + 0.12 * absf(sin(ambience_clock * 5.0))
            draw_circle(Vector2(x - 7.0, y - 78.0), 2.0, Color(0.82, 0.12, 0.08, eye_glow))
            draw_circle(Vector2(x + 7.0, y - 78.0), 2.0, Color(0.82, 0.12, 0.08, eye_glow))
        return
    var phase := sin(ambience_clock * (1.7 + index * 0.13) + index) * 0.8
    var px := x + phase
    if index == 4:
        # ARKADY HOPPER: a tall human trapped inside the worn rabbit mascot suit.
        var fur := Color("#51443e")
        var fur_light := Color("#75635a")
        var fur_dark := Color("#292523")
        var cloth := Color("#302b29")
        draw_rect(Rect2(px-12, y-38, 24, 35), fur_dark)
        draw_rect(Rect2(px-15, y-34, 30, 25), cloth)
        draw_rect(Rect2(px-12, y-32, 24, 20), fur)
        draw_rect(Rect2(px-17, y-31, 8, 24), fur_dark)
        draw_rect(Rect2(px+9, y-31, 8, 24), fur_dark)
        draw_rect(Rect2(px-12, y-5, 9, 8), Color("#17191a"))
        draw_rect(Rect2(px+4, y-5, 9, 8), Color("#17191a"))
        draw_rect(Rect2(px-14, y-64, 28, 27), fur_dark)
        draw_rect(Rect2(px-12, y-63, 24, 23), fur)
        draw_rect(Rect2(px-10, y-61, 20, 18), fur_light.darkened(0.25))
        draw_rect(Rect2(px-12, y-83, 8, 22), fur_dark)
        draw_rect(Rect2(px-10, y-81, 4, 17), fur_light)
        draw_rect(Rect2(px+4, y-85, 8, 24), fur_dark)
        draw_rect(Rect2(px+6, y-83, 4, 19), fur_light)
        draw_rect(Rect2(px-9, y-79, 2, 12), Color("#302322"))
        draw_rect(Rect2(px+7, y-81, 2, 13), Color("#302322"))
        draw_rect(Rect2(px-10, y-59, 8, 9), Color("#08090b"))
        draw_rect(Rect2(px+2, y-59, 8, 9), Color("#08090b"))
        draw_rect(Rect2(px-7, y-56, 2, 2), Color("#f0eee3"))
        draw_rect(Rect2(px+5, y-56, 2, 2), Color("#f0eee3"))
        draw_rect(Rect2(px-7, y-48, 14, 8), fur_light)
        draw_rect(Rect2(px-2, y-50, 4, 3), Color("#171415"))
        draw_rect(Rect2(px-7, y-43, 14, 2), Color("#171415"))
        draw_rect(Rect2(px-6, y-41, 3, 2), Color("#c2b5a2"))
        draw_rect(Rect2(px+3, y-42, 3, 2), Color("#c2b5a2"))
        draw_line(Vector2(px-7,y-47), Vector2(px-18,y-50), fur_light, 1)
        draw_line(Vector2(px-7,y-45), Vector2(px-19,y-44), fur_light, 1)
        draw_line(Vector2(px+7,y-47), Vector2(px+18,y-50), fur_light, 1)
        draw_line(Vector2(px+7,y-45), Vector2(px+19,y-44), fur_light, 1)
        for j in range(9):
            var fx := px + float((j * 7) % 25) - 12.0
            draw_rect(Rect2(fx, y-62.0 + float((j*11)%16), 1, 2), fur_dark)
        draw_colored_polygon(PackedVector2Array([Vector2(px-8,y-35),Vector2(px-2,y-32),Vector2(px-8,y-28)]), Color("#6f2528"))
        draw_colored_polygon(PackedVector2Array([Vector2(px+8,y-35),Vector2(px+2,y-32),Vector2(px+8,y-28)]), Color("#6f2528"))
        draw_rect(Rect2(px-2,y-34,4,4), Color("#a44a43"))
        draw_rect(Rect2(px+5,y-23,9,7), Color("#a99b78"))
        draw_rect(Rect2(px+6,y-22,7,5), Color("#34302a"))
        draw_rect(Rect2(px+7,y-21,5,1), Color("#d0c3a4"))
        # Exposed springlock housings, retaining pins and worn access seams.
        draw_rect(Rect2(px-20,y-12,7,10), fur_dark)
        draw_rect(Rect2(px-13,y-29,3,7), Color("#9b927d"))
        draw_rect(Rect2(px+10,y-29,3,7), Color("#9b927d"))
        draw_rect(Rect2(px-14,y-25,2,3), Color("#242a29"))
        draw_rect(Rect2(px+12,y-25,2,3), Color("#242a29"))
        draw_line(Vector2(px-12,y-30),Vector2(px-9,y-22),Color("#a69b83"),1)
        draw_line(Vector2(px+12,y-30),Vector2(px+9,y-22),Color("#a69b83"),1)
        draw_rect(Rect2(px-3,y-17,6,3), Color("#8d826b"))
        draw_rect(Rect2(px-1,y-17,2,3), Color("#252522"))
        draw_rect(Rect2(px+13,y-13,8,11), fur_dark)
        draw_rect(Rect2(px-21,y-10,5,5), fur)
        draw_rect(Rect2(px+15,y-11,6,6), fur)
        draw_line(Vector2(px-10,y-28),Vector2(px-12,y-13),Color("#8b7770"),1)
        draw_line(Vector2(px+10,y-29),Vector2(px+12,y-15),Color("#17191a"),1)
    else:
        draw_rect(Rect2(px-9, y-26, 18, 23), c.darkened(0.2))
        draw_rect(Rect2(px-11, y-37, 22, 17), c)
        draw_rect(Rect2(px-9, y-34, 4, 4), Color("#e5d7b4"))
        draw_rect(Rect2(px+5, y-34, 4, 4), Color("#e5d7b4"))
        draw_rect(Rect2(px-7, y-22, 14, 3), Color("#191c1b"))
        if index == 0:
            draw_circle(Vector2(px-11,y-35), 5, c.darkened(0.12))
            draw_circle(Vector2(px+11,y-35), 5, c.darkened(0.12))
        elif index == 1:
            draw_line(Vector2(px-9,y-37),Vector2(px-13,y-44),c,3)
            draw_line(Vector2(px+9,y-37),Vector2(px+13,y-44),c,3)
        elif index == 2:
            draw_rect(Rect2(px-4,y-50,8,13),Color("#8b3c2c"))
        elif index == 3:
            draw_rect(Rect2(px-8,y-48,16,10),Color("#242d32"))
            draw_rect(Rect2(px-4,y-35,3,3),Color("#0c1416"))
            draw_rect(Rect2(px+3,y-35,3,3),Color("#0c1416"))
        draw_rect(Rect2(px-4, y-34, 3, 3), Color("#171a19"))
        draw_rect(Rect2(px+2, y-34, 3, 3), Color("#171a19"))

func _map_room_center(room_id: int) -> Vector2:
    if day_mode:
        match room_id:
            4: return Vector2(63, 105)
            16: return Vector2(151, 105)
            17: return Vector2(238, 70)
            18: return Vector2(238, 137)
        return Vector2.ZERO
    var room_ids := [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    var x_positions := [27.0, 119.0, 211.0]
    var y_positions := [51.0, 70.0, 89.0, 108.0, 127.0]
    var index := room_ids.find(room_id)
    if index >= 0:
        return Vector2(x_positions[index % 3] + 41.0, y_positions[int(index / 3)] + 8.0)
    if room_id == 4:
        return Vector2(252.0, 157.0)
    if room_id == 21:
        return Vector2(160.0, 157.0)
    return Vector2.ZERO

func _quest_room_unlocked(room_id: int) -> bool:
    # Investigation chain unfolds over seven shifts; later evidence cannot be
    # collected before the story has introduced the relevant threat.
    var required_night := {
        6: 1,  # Reception: access log and first anomaly.
        7: 2,  # Archive: altered personnel file.
        8: 2,  # Security: the impossible door recording.
        9: 3,  # Cafeteria: warning about the third call.
        10: 3, # Locker room: H-04 identity tag.
        11: 3, # Infirmary: falsified medical record.
        12: 4, # Loading bay: undocumented spring shipment.
        13: 4, # Storage: H-01 suit component.
        14: 5, # Service tunnel: unauthorized descent.
        15: 6  # Roof: Asya's recovered radio message.
    }
    return room_id >= 6 and room_id <= 15 and night >= int(required_night.get(room_id, 99))


func _map_room_has_objective(room_id: int) -> bool:
    match room_id:
        0:
            return not (flashlight_owned and tablet_owned)
        2:
            return not canister_pickups[0] or not canister_pickups[1]
        3:
            return not evidence_collected or (night >= 3 and not bathroom_body_found)
        4:
            return not park_clue_collected
        21:
            return night >= 5 and not old_store_searched
        5:
            return not generator_on and canisters > 0
        6, 7, 8, 9, 10, 11, 12, 13, 14, 15:
            return _quest_room_unlocked(room_id) and not location_objectives[room_id - 6]
    return false

func _map_room_objective_stage(room_id: int) -> int:
    if room_id >= 6 and room_id <= 15:
        return objective_stage[room_id - 6]
    return 0

func _draw_day_map() -> void:
    draw_rect(Rect2(14, 24, 292, 152), Color("#080b0c"))
    draw_rect(Rect2(14, 24, 292, 152), Color("#a18e6b"), false, 2)
    draw_rect(Rect2(19, 29, 282, 142), Color("#17201e"))
    draw_rect(Rect2(24, 34, 272, 13), Color("#26322d"))
    _pixel_text("ГОРОД / УТРЕННИЙ МАРШРУТ", 39, 44, Color("#e0d4bc"))
    var ids := [4, 16, 17, 18]
    var centers := {
        4: Vector2(63, 105),
        16: Vector2(151, 105),
        17: Vector2(238, 70),
        18: Vector2(238, 137)
    }
    for pair in [[4, 16], [16, 17], [16, 18]]:
        draw_line(centers[pair[0]], centers[pair[1]], Color("#8d9b7c", 0.9), 4)
        draw_line(centers[pair[0]], centers[pair[1]], Color("#303e35"), 1)
    if map_destination_room >= 0:
        var route := _find_room_path(room, map_destination_room)
        if route.size() > 1:
            for i in range(route.size() - 1):
                if centers.has(route[i]) and centers.has(route[i + 1]):
                    draw_line(centers[route[i]], centers[route[i + 1]], Color("#e3bd75"), 3)
    var labels := {4:"ПАРК", 16:"УЛИЦА", 17:"ДОМ", 18:"КАФЕ"}
    for id in ids:
        var center: Vector2 = centers[id]
        var node := Rect2(center.x - 35, center.y - 12, 70, 24)
        var current: bool = room == id
        var destination: bool = map_destination_room == id
        var quest_target: bool = day_mode and not day_quest_done and _day_quest_target_room() == id
        draw_rect(node, Color("#75453a") if current else Color("#67522f") if destination else Color("#80633b") if quest_target else Color("#34443a"))
        draw_rect(node, Color("#e0c58f") if current or destination or quest_target else Color("#71816b"), false, 1)
        _pixel_text(labels[id], int(node.position.x + 17), int(node.position.y + 15), Color("#f0e2c6"))
        if current:
            draw_circle(center, 3, Color("#f4d7a1"))
    _pixel_text("ГОРОДСКИЕ МЕСТА ДОСТУПНЫ ТОЛЬКО УТРОМ", 43, 166, Color("#c9c1a8"))
    _pixel_text("ВЫБЕРИТЕ МЕСТО — МАРШРУТ ПОКАЖЕТ ДОРОГУ", 35, 175, Color("#9ea99a"))

func _draw_map() -> void:
    if day_mode:
        _draw_day_map()
        return
    # Tablet casing and screen.
    draw_rect(Rect2(14, 24, 292, 152), Color("#080b0c"))
    draw_rect(Rect2(14, 24, 292, 152), Color("#a18e6b"), false, 2)
    draw_rect(Rect2(19, 29, 282, 142), Color("#10191b"))
    draw_rect(Rect2(19, 29, 282, 142), Color("#59635e"), false, 1)
    draw_rect(Rect2(24, 34, 272, 13), Color("#202b2b"))
    draw_rect(Rect2(24, 34, 272, 13), Color("#394642"), false, 1)
    _pixel_text("ПЛАН ЗДАНИЯ / МАРШРУТЫ И НЕСОБРАННЫЕ ЦЕЛИ", 33, 44, Color("#e0d4bc"))
    draw_circle(Vector2(287, 40), 2, Color("#8da28a"))
    # Fifteen rooms physically belonging to the company.
    var room_ids := [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    var labels := ["ОФИС", "КОРИДОР", "ЦЕХ", "ТУАЛЕТ", "ГЕНЕР.", "РЕСЕПШЕН", "АРХИВ", "ОХРАНА", "СТОЛОВАЯ", "РАЗДЕВАЛКА", "МЕДПУНКТ", "ПОГРУЗКА", "СКЛАД", "ТУННЕЛЬ", "КРЫША"]
    var node_w := 82.0
    var node_h := 16.0
    var x_positions := [27.0, 119.0, 211.0]
    var y_positions := [51.0, 70.0, 89.0, 108.0, 127.0]
    draw_rect(Rect2(23, 48, 274, 98), Color("#182322"))
    draw_rect(Rect2(23, 48, 274, 98), Color("#53635b"), false, 1)
    # Draw real corridor connections, not decorative grid lines.
    for source_room in room_ids:
        for target_room in _room_neighbors(source_room):
            if target_room <= source_room:
                continue
            var source_index := room_ids.find(source_room)
            if source_index < 0:
                continue
            var source_center := Vector2(x_positions[source_index % 3] + node_w * 0.5, y_positions[int(source_index / 3)] + node_h * 0.5)
            var target_center: Vector2
            if target_room == 4:
                target_center = Vector2(252, 157)
            else:
                var target_index := room_ids.find(target_room)
                if target_index < 0:
                    continue
                target_center = Vector2(x_positions[target_index % 3] + node_w * 0.5, y_positions[int(target_index / 3)] + node_h * 0.5)
            draw_line(source_center, target_center, Color("#9b9b7c", 0.72), 2)
            draw_circle(source_center, 1.5, Color("#c7b58d", 0.8))
    # Highlight the shortest walkable route; this is guidance only, never fast travel.
    if map_destination_room >= 0:
        var route := _find_room_path(room, map_destination_room)
        if route.size() > 1:
            for route_index in range(route.size() - 1):
                var route_start := _map_room_center(route[route_index])
                var route_end := _map_room_center(route[route_index + 1])
                draw_line(route_start, route_end, Color("#e2bd72", 0.95), 3)
                draw_circle(route_start, 2.0, Color("#f1d59d"))
            draw_circle(_map_room_center(route[route.size() - 1]), 3.0, Color("#f1d59d"))
    for i in range(room_ids.size()):
        var col := i % 3
        var row := int(i / 3)
        var node := Rect2(x_positions[col], y_positions[row], node_w, node_h)
        var is_current: bool = room_ids[i] == room
        var is_destination: bool = room_ids[i] == map_destination_room
        var has_objective := _map_room_has_objective(room_ids[i])
        draw_rect(node, Color("#783e34") if is_current else Color("#66502d") if is_destination else Color("#303d39"))
        draw_rect(node, Color("#e0c58f") if is_destination else Color("#a18d6a") if is_current else Color("#65736a"), false, 1)
        draw_rect(Rect2(node.position.x + 2, node.position.y + 2, 3, node_h - 4), Color("#d0b181") if is_current else Color("#d6b66e") if is_destination else Color("#708278"))
        _pixel_text(labels[i], int(node.position.x + 6), int(node.position.y + 12), Color("#eee3cd") if is_current or is_destination else Color("#d4d0c3"), node.size.x - 12.0, 1)
        if has_objective:
            var item_pulse := 0.72 + 0.28 * absf(sin(ambience_clock * 3.0 + float(room_ids[i])))
            var item_color := Color("#d7b36e", item_pulse) if _map_room_objective_stage(room_ids[i]) == 1 else Color("#8fc49a", item_pulse)
            draw_circle(Vector2(node.position.x + node.size.x - 6.0, node.position.y + 8.0), 3.0, item_color)
            draw_circle(Vector2(node.position.x + node.size.x - 6.0, node.position.y + 8.0), 1.0, Color("#18201c"))
        if is_current:
            var marker_x := node.position.x + 5.0 + clampf(player_x / 320.0, 0.0, 1.0) * (node.size.x - 10.0)
            draw_circle(Vector2(marker_x, node.position.y + 8.0), 2.5, Color("#f4d7a1"))
    # The abandoned shop is outside Hopper Inc.; the park remains independent public land.
    var shop_node := Rect2(119, 149, 82, 16)
    draw_rect(shop_node, Color("#66502d") if map_destination_room == 21 else Color("#783e34") if room == 21 else Color("#302b28"))
    draw_rect(shop_node, Color("#d0a879") if room == 21 or map_destination_room == 21 else Color("#74604a"), false, 1)
    _pixel_text("МАГАЗИН", 132, 160, Color("#d8c29e"), 58.0, 1)
    if _map_room_has_objective(21):
        draw_circle(Vector2(194, 157), 3, Color("#8fc49a", 0.8 + 0.2 * absf(sin(ambience_clock * 3.0))))
    draw_rect(Rect2(211, 149, 82, 16), Color("#66502d") if map_destination_room == 4 else Color("#1d3028") if room != 4 else Color("#783e34"))
    draw_rect(Rect2(211, 149, 82, 16), Color("#e0c58f") if map_destination_room == 4 else Color("#77907b"), false, 1)
    _pixel_text("ПАРК / ВНЕ", 220, 160, Color("#d3d9bd"), 66.0, 1)
    if _map_room_has_objective(4):
        draw_circle(Vector2(287, 157), 3.0, Color("#8fc49a", 0.9))
        draw_circle(Vector2(287, 157), 1.0, Color("#18201c"))
    if room == 4:
        draw_circle(Vector2(215.0 + clampf(player_x / 320.0, 0.0, 1.0) * 72.0, 157.0), 2.5, Color("#f4d7a1"))
    if map_destination_room >= 0:
        _pixel_text("МАРШРУТ: " + ROOM_NAMES[map_destination_room] + "  •  ЗЕЛЁНАЯ ТОЧКА = ПРЕДМЕТ / ЗАДАНИЕ", 29, 169, Color("#e1d5bd"))
    else:
        _pixel_text("ИВАН: " + ROOM_NAMES[room] + "  •  ЗЕЛЁНАЯ ТОЧКА = ПРЕДМЕТ / ЗАДАНИЕ", 29, 169, Color("#e1d5bd"))

func _map_room_at(point: Vector2) -> int:
    if day_mode:
        var day_nodes := {
            4: Rect2(28, 93, 70, 24),
            16: Rect2(116, 93, 70, 24),
            17: Rect2(203, 58, 70, 24),
            18: Rect2(203, 125, 70, 24)
        }
        for id in day_nodes:
            if day_nodes[id].has_point(point):
                return id
        return -1
    var room_ids := [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    var x_positions := [27.0, 119.0, 211.0]
    var y_positions := [51.0, 70.0, 89.0, 108.0, 127.0]
    for i in range(room_ids.size()):
        var node := Rect2(x_positions[i % 3], y_positions[int(i / 3)], 82.0, 16.0)
        if node.has_point(point):
            return room_ids[i]
    if Rect2(119, 149, 82, 16).has_point(point):
        return 21
    if Rect2(211, 149, 82, 16).has_point(point):
        return 4
    return -1

func _draw_new_location_art() -> void:
    match room:
        16:
            draw_rect(Rect2(0, 25, W, 103), Color("#66736b"))
            draw_rect(Rect2(0, 112, W, 68), Color("#343b3a"))
            for i in range(5):
                draw_rect(Rect2(i * 72 - 10, 42, 48, 57), Color("#a18d70"))
                draw_rect(Rect2(i * 72 - 6, 49, 40, 35), Color("#354c50"))
            _pixel_text("УЛ. СТАРАЯ", 24, 39, Color("#343d38"))
        17:
            draw_rect(Rect2(0, 25, W, 104), Color("#514b43"))
            draw_rect(Rect2(25, 45, 70, 50), Color("#252e30"))
            draw_rect(Rect2(29, 49, 62, 42), Color("#7d9a9a"))
            draw_rect(Rect2(126, 48, 58, 42), Color("#6a513e"))
            draw_rect(Rect2(131, 53, 48, 32), Color("#d0c3a4"))
            _pixel_text("ДОМ ИВАНА", 110, 150, Color("#d0c1a4"))
        18:
            draw_rect(Rect2(0, 25, W, 104), Color("#665d4b"))
            draw_rect(Rect2(18, 44, 85, 49), Color("#2a3330"))
            draw_rect(Rect2(22, 48, 77, 41), Color("#8ca5a0"))
            draw_rect(Rect2(125, 80, 85, 32), Color("#4b3b2e"))
            _pixel_text("КАФЕ", 248, 68, Color("#dfcba2"))
        19:
            draw_rect(Rect2(0, 25, W, 104), Color("#343b3a"))
            for x in [22, 91, 205, 274]:
                draw_rect(Rect2(x, 39, 5, 84), Color("#8a8068"))
                draw_rect(Rect2(x, 55, 45, 4), Color("#9a8b6d"))
            for x in [119, 169]:
                draw_circle(Vector2(x, 49), 7, Color("#9b9b86"))
                draw_line(Vector2(x, 56), Vector2(x, 94), Color("#a9a38d"), 4)
                draw_line(Vector2(x - 11, 67), Vector2(x + 11, 67), Color("#888e80"), 3)
            _pixel_text("ЭНДОСКЕЛЕТЫ E-02 / E-04", 93, 120, Color("#d2c4a4"))
        20:
            draw_rect(Rect2(0, 25, W, 104), Color("#282d2c"))
            draw_rect(Rect2(138, 49, 44, 13), Color("#70563f"))
            draw_circle(Vector2(160, 43), 15, Color("#795b3f"))
            draw_circle(Vector2(150, 33), 6, Color("#795b3f"))
            draw_circle(Vector2(170, 33), 6, Color("#795b3f"))
            draw_rect(Rect2(144, 58, 32, 54), Color("#6a5039"))
            draw_rect(Rect2(149, 64, 22, 37), Color("#b18a58"))
            for y in [70, 83, 96]:
                draw_line(Vector2(145, y), Vector2(151, y + 3), Color("#c7b18b"), 2)
                draw_line(Vector2(169, y + 3), Vector2(175, y), Color("#c7b18b"), 2)
            _pixel_text("H-01 / SPRINGLOCK", 113, 127, Color("#c9a977"))
        21:
            draw_rect(Rect2(0, 25, W, 104), Color("#302c29"))
            draw_rect(Rect2(0, 25, W, 9), Color("#171b1a"))
            draw_rect(Rect2(18, 38, 284, 5), Color("#66513b"))
            _pixel_text("HOPPER'S  •  ИГРУШКИ И МЕХАНИЗМЫ", 39, 36, Color("#b69b70"))
            draw_rect(Rect2(18, 52, 86, 45), Color("#182322"))
            draw_rect(Rect2(22, 56, 78, 37), Color("#40504a", 0.65))
            draw_line(Vector2(24, 58), Vector2(94, 90), Color("#9b9b86", 0.58), 1)
            draw_line(Vector2(92, 56), Vector2(43, 91), Color("#9b9b86", 0.46), 1)
            draw_rect(Rect2(192, 75, 108, 13), Color("#44372e"))
            draw_rect(Rect2(198, 88, 98, 5), Color("#211e1a"))
            draw_circle(Vector2(70, 116), 8, Color("#a17b4f"))
            draw_circle(Vector2(64, 109), 4, Color("#a17b4f"))
            draw_circle(Vector2(76, 109), 4, Color("#a17b4f"))
            draw_rect(Rect2(65, 116, 10, 11), Color("#79563c"))
            draw_rect(Rect2(68, 113, 2, 2), Color("#171b19"))
            draw_rect(Rect2(74, 113, 2, 2), Color("#171b19"))
            draw_rect(Rect2(118, 119, 12, 9), Color("#9b5545"))
            draw_rect(Rect2(132, 115, 10, 13), Color("#c0a36f"))
            draw_rect(Rect2(151, 119, 8, 8), Color("#667d77"))
            draw_circle(Vector2(177, 115), 4, Color("#c2a88a"))
            draw_rect(Rect2(173, 119, 8, 10), Color("#806b8a"))
            draw_rect(Rect2(238, 105, 30, 18), Color("#c9bea0"))
            for line_y in [110, 114, 118]:
                draw_line(Vector2(242, line_y), Vector2(263, line_y), Color("#6f6859"), 1)
            draw_rect(Rect2(278, 108, 19, 15), Color("#b8aa8a"))
            draw_line(Vector2(280, 111), Vector2(294, 120), Color("#9a5c4c"), 1)
            draw_rect(Rect2(34, 145, 19, 3), Color("#4b211f", 0.88))
            draw_rect(Rect2(42, 149, 9, 2), Color("#6b3029", 0.72))
            draw_circle(Vector2(58, 147), 2, Color("#542421", 0.82))
            _pixel_text("ЗАКРЫТО С 19__", 116, 165, Color("#9d8060"))

func _day_quest_target_room() -> int:
    match night:
        2, 4, 6:
            return 18
        3, 5:
            return 4
    return -1

func _day_quest_prompt() -> String:
    match night:
        2: return "КАФЕ «У МАЯКА»: СПРОСИТЕ О НОЧНОЙ ПОСТАВКЕ СТАРОГО КОСТЮМА."
        3: return "ПАРК: ПРОВЕРЬТЕ СТАРУЮ КНИГУ У СЛУЖЕБНОГО ВХОДА."
        4: return "КАФЕ: УЗНАЙТЕ, КТО РАБОТАЛ В КОМПАНИИ ДО БОРИСА."
        5: return "ПАРК: НАЙДИТЕ СТАРУЮ ПАМЯТНУЮ ТАБЛИЧКУ."
        6: return "КАФЕ: УЗНАЙТЕ, С ЧЕГО НАЧАЛАСЬ HOPPER INC."
    return "ВЕРНИТЕСЬ ДОМОЙ, КОГДА ЗАКОНЧИТЕ."

func _complete_day_quest() -> void:
    # A day objective may only complete at its assigned destination; this also
    # protects resumed saves and accidental E presses in unrelated locations.
    if not day_mode or day_quest_done:
        return
    if room != _day_quest_target_room():
        _say("ЭТО НЕ ТО МЕСТО. ПРОВЕРЬТЕ ЦЕЛЬ ДНЕВНОГО ДЕЛА.", 2.5)
        return
    var title := ""
    var body := ""
    var dialogue := ""
    match night:
        2:
            title = "НАКЛАДНАЯ 17-Б"
            body = "В кафе хозяйка показывает копию накладной: в ночь перед исчезновением Бориса на склад доставили костюм H-01. Получатель — лично Аркадий Хоппер. В графе возврата стоит подпись Бориса, хотя тот уже числился уволенным. На обороте: «Не включать модуль памяти. Он воспроизводит голос ребёнка и просит оставить свет»."
            dialogue = "«Костюм привезли после закрытия. Борис сказал, что его нельзя надевать. Наутро он исчез»."
        3:
            title = "КНИГА ПАРКА"
            body = "В старой книге посетителей сказано: парк принадлежал городскому кооперативу и никогда не входил в Hopper Inc. В день закрытия аттракционов кто-то вписал: «Не отдавать ключи людям из цеха». Подпись — Ася. На соседней странице она уточняет: Хоппер требовал доступ к старой сцене, чтобы записать реакции посетителей для модуля H-01."
            dialogue = "«Они пытались присвоить парк на бумаге. Но парк был отдельным. Ася это доказала»."
        4:
            title = "СПИСОК СМЕН"
            body = "Хозяйка кафе помнит троих ночных работников, которых нет в кадровом архиве. Их смены отмечены символом H-04. Они отказались участвовать в тайных испытаниях костюма: Хоппер просил их разговаривать с ним так, будто внутри находится живой ребёнок. После отказа записи об их сменах исчезли, а дату аварии компания официально отрицает."
            dialogue = "«Они приходили сюда молча. После той ночи никто из троих больше не заходил»."
        5:
            title = "ПАМЯТНАЯ ТАБЛИЧКА"
            body = "Под слоем краски обнаружена надпись: «Мастерская механических артистов. Основана рабочими парка». Сам парк принадлежал городу и не входил в Hopper Inc. Аркадий выкупил только мастерскую и старую лавку, забрал чертежи и переписал историю так, будто всё создал один. Ася и Борис пытались сохранить настоящие журналы."
            dialogue = "«Сначала это была маленькая мастерская. Хоппер купил её, а потом переписал всю историю под себя»."
        6:
            title = "ПЕРВАЯ КНИГА HOPPER INC."
            body = "В старом журнале кафе сохранилась копия первой страницы учредительной книги. Компания выросла из семейной лавки Хоппера и мастерской механических артистов, которую обслуживали рабочие парка. Ася вела журналы, Борис отвечал за механизмы. После гибели дочери Аркадий превратил H-01 в проект сохранения её голоса и повадок. Сначала он копировал записи, затем тайно собирал реакции сотрудников и посетителей. Когда Ася и Борис попытались остановить испытания, Хоппер удалил их имена и объявил их пропавшими. На полях: «Если Иван это читает — ищи оригинал в архиве»."
            dialogue = "«Хоппер не создал это место. Он забрал его у тех, кто построил его своими руками»."
    day_quest_done = true
    clues += 1
    tasks_done += 1
    _add_readable_note("day_history_%d" % night, title, body)
    _play_sound("pickup.wav")
    _say(dialogue + " ДОБАВЛЕНО В БЛОКНОТ: " + title + ". ТЕПЕРЬ ДОМОЙ — СПАТЬ.", 5.0)
    _save_progress()

func _tick_commute_world(delta: float) -> void:
    commute_scare_flash = maxf(0.0, commute_scare_flash - delta)
    if commute_pause_timer > 0.0:
        commute_pause_timer = maxf(0.0, commute_pause_timer - delta)
        return
    var axis := (1.0 if touch_right_held else 0.0) - (1.0 if touch_left_held else 0.0)
    if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
        axis = -1.0
    elif Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
        axis = 1.0
    player_move_axis = axis
    player_is_running = (touch_run_held or Input.is_key_pressed(KEY_SHIFT)) and absf(axis) > 0.01 and fatigue < 96.0
    var commute_speed := move_speed * (1.55 if player_is_running else 1.0)
    player_x = clampf(player_x + axis * commute_speed * 0.78 * delta, 13.0, 307.0)
    if absf(axis) > 0.01:
        facing = 1 if axis > 0.0 else -1
    if night == 4:
        if commute_scare_stage == 0 and player_x >= 76.0:
            commute_scare_stage = 1
            _say("В ОКНЕ ЗАКРЫТОГО МАГАЗИНА СТОИТ КТО-ТО В МАСКОТНОЙ ГОЛОВЕ. МОРГНИТЕ — ОКНО ПУСТОЕ.", 4.0)
            commute_pause_timer = 1.35
            _play_sound("camera_switch.wav")
        elif commute_scare_stage == 1 and player_x >= 151.0:
            commute_scare_stage = 2
            _say("ЗА СПИНОЙ РАЗДАЮТСЯ ТЯЖЁЛЫЕ ШАГИ. КОГДА ИВАН ОБОРАЧИВАЕТСЯ, УЛИЦА ПУСТА.", 4.0)
            commute_pause_timer = 1.55
            _play_sound("door_open.wav")
        elif commute_scare_stage == 2 and player_x >= 226.0:
            commute_scare_stage = 3
            commute_scare_flash = 0.62
            commute_pause_timer = 1.1
            _say("НА СЕКУНДУ ПЕРЕД ЛИЦОМ ВОЗНИКАЕТ МОРДА МЕДВЕДЯ. ЭТО НЕ МОГ БЫТЬ ОТРАЖЕНИЕМ.", 4.5)
            _add_readable_note("night4_commute", "ЗАПИСЬ ПЕРЕД СМЕНОЙ 4", "На улице перед четвёртой сменой Иван увидел силуэт в окне, услышал шаги за спиной и на мгновение — лицо старого медведя прямо перед собой. Камеры компании не зафиксировали никого у входа.")
            _play_sound("springlock_snap.wav")
            _save_progress()
    if player_x >= 294.0:
        commute_active = false
        room = 0
        player_x = 90.0
        player_y = 143.0
        night_clock = 0.0
        _set_room_ambience()
        _save_progress()
        _begin_story("night_%d" % night)
        return
    if absf(axis) > 0.01:
        player_step_clock += delta
        if player_step_clock >= (0.31 if player_is_running else 0.52):
            player_step_clock = 0.0
            _play_positioned_sound(_player_footstep_file(), Vector2(player_x, player_y), player_step_player)
        if player_is_running:
            fatigue = clampf(fatigue + delta * 0.08, 0.0, 100.0)
    else:
        player_step_clock = 0.0
    if audio_listener != null:
        audio_listener.position = Vector2(player_x, player_y)

func _draw_commute_scare() -> void:
    # Every commute is after dark; the fourth night adds authored scare beats on top.
    draw_rect(Rect2(0, 24, W, 156), Color("#03070b", 0.43))
    draw_rect(Rect2(24, 45, 28, 4), Color("#b5a078", 0.28))
    draw_rect(Rect2(143, 38, 34, 4), Color("#b5a078", 0.24))
    draw_rect(Rect2(263, 48, 28, 4), Color("#b5a078", 0.28))
    if night != 4 or commute_scare_stage <= 0:
        return
    if commute_scare_stage == 1:
        draw_rect(Rect2(225, 58, 24, 49), Color("#111719"))
        draw_circle(Vector2(237, 49), 14, Color("#111719"))
        draw_circle(Vector2(229, 39), 6, Color("#111719"))
        draw_circle(Vector2(245, 39), 6, Color("#111719"))
        draw_rect(Rect2(232, 46, 3, 3), Color("#a84f42"))
        draw_rect(Rect2(240, 46, 3, 3), Color("#a84f42"))
    elif commute_scare_stage >= 2:
        draw_rect(Rect2(0, 24, W, 156), Color("#030608", 0.13))
        if commute_scare_flash > 0.0:
            draw_rect(Rect2(0, 24, W, 156), Color("#a9b0a1", clampf(commute_scare_flash * 0.65, 0.0, 0.42)))
            draw_circle(Vector2(160, 88), 39, Color("#171311"))
            draw_circle(Vector2(143, 69), 13, Color("#34251f"))
            draw_circle(Vector2(177, 69), 13, Color("#34251f"))
            draw_rect(Rect2(139, 86, 42, 27), Color("#684332"))
            draw_rect(Rect2(147, 91, 8, 6), Color("#e5c9a1"))
            draw_rect(Rect2(166, 91, 8, 6), Color("#e5c9a1"))
            draw_rect(Rect2(157, 103, 7, 5), Color("#151515"))

func _tick_day_world(delta: float) -> void:
    var axis := (1.0 if touch_right_held else 0.0) - (1.0 if touch_left_held else 0.0)
    if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
        axis = -1.0
    elif Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
        axis = 1.0
    var depth_axis := (-1.0 if depth_up_held else 0.0) + (1.0 if depth_down_held else 0.0)
    if Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_W):
        depth_axis = -1.0
    elif Input.is_key_pressed(KEY_DOWN) or Input.is_key_pressed(KEY_S):
        depth_axis = 1.0
    player_move_axis = axis
    player_depth_axis = depth_axis
    var day_moving := absf(axis) > 0.01 or absf(depth_axis) > 0.01
    player_is_running = (touch_run_held or Input.is_key_pressed(KEY_SHIFT)) and day_moving and fatigue < 96.0
    var day_speed := move_speed * (1.55 if player_is_running else 1.0)
    player_x = clampf(player_x + axis * day_speed * delta, 13.0, 307.0)
    player_y = clampf(player_y + depth_axis * day_speed * 0.62 * delta, 105.0, 143.0)
    if absf(axis) > 0.01:
        facing = 1 if axis > 0.0 else -1
    if Input.is_action_just_pressed("interact"):
        _interact()
    if day_moving:
        player_step_clock += delta
        if player_step_clock >= (0.31 if player_is_running else 0.52):
            player_step_clock = 0.0
            _play_positioned_sound(_player_footstep_file(), Vector2(player_x, player_y), player_step_player)
        if player_is_running:
            fatigue = clampf(fatigue + delta * 0.10, 0.0, 100.0)
    else:
        player_step_clock = 0.0
    if audio_listener != null:
        audio_listener.position = Vector2(player_x, player_y)

func _tick_springlock(delta: float) -> void:
    if not springlock_death_armed or springlock_stage >= 3:
        return
    springlock_timer += delta
    var cycle := fposmod(springlock_timer, 3.8)
    var was_safe_window := springlock_safe_window
    springlock_safe_window = cycle >= 1.45 and cycle <= 1.95
    if springlock_safe_window and not was_safe_window:
        _play_sound("springlock_double_click.wav")
    if springlock_timer >= 12.0:
        springlock_death_armed = false
        dead = true
        springlock_inside = false
        last_death_index = 4
        jumpscare_time = 1.1
        _play_sound("metal_body_shift.wav")
        _play_sound("springlock_snap.wav")
        _say("ПРУЖИННЫЙ МЕХАНИЗМ СОРВАЛСЯ. ВЫ НЕ УСПЕЛИ ПОКИНУТЬ КОСТЮМ.", 4.0)

func _room_neighbors(room_id: int) -> Array[int]:
    var links := {
        0: [1, 19], 1: [0, 6, 7, 3, 9, 4, 2],
        2: [1, 5], 3: [1, 11], 4: [1, 16, 21],
        5: [2, 14], 6: [1, 7, 8, 9], 7: [6, 10, 12],
        8: [6, 9, 13], 9: [6, 10, 11], 10: [7, 9, 11, 12],
        11: [3, 9, 10, 13], 12: [7, 10, 13, 14],
        13: [8, 11, 12, 14], 14: [5, 12, 13, 15], 15: [14], 16: [4, 17, 18], 17: [16], 18: [16], 19: [0, 20], 20: [19], 21: [4]
    }
    var result: Array[int] = []
    for target in links.get(room_id, []):
        result.append(int(target))
    return result

func _find_room_path(from_room: int, to_room: int) -> Array[int]:
    var path: Array[int] = []
    if from_room == to_room:
        path.append(from_room)
        return path
    var queue: Array[int] = [from_room]
    var previous: Dictionary = {from_room: -1}
    while not queue.is_empty():
        var current: int = queue.pop_front()
        for neighbor in _room_neighbors(current):
            if previous.has(neighbor):
                continue
            previous[neighbor] = current
            if neighbor == to_room:
                queue.clear()
                break
            queue.append(neighbor)
    if not previous.has(to_room):
        return path
    var cursor := to_room
    while cursor != -1:
        path.push_front(cursor)
        cursor = int(previous[cursor])
    return path

func _travel_from_map(target_room: int) -> void:
    if target_room < 0 or target_room >= ROOM_NAMES.size():
        return
    map_open = false
    if target_room == room:
        map_destination_room = -1
        _say("МАРШРУТ СБРОШЕН. ВЫ НАХОДИТЕСЬ: " + ROOM_NAMES[room], 2.5)
        return
    var path := _find_room_path(room, target_room)
    if path.size() < 2:
        _say("МАРШРУТ НЕ НАЙДЕН.", 2.5)
        return
    map_destination_room = target_room
    _say("МАРШРУТ ПРОЛОЖЕН: " + ROOM_NAMES[target_room] + ". СЛЕДУЮЩАЯ ДВЕРЬ: " + ROOM_NAMES[path[1]] + ". ИДИТЕ САМИ.", 4.0)

func _handle_inventory_pointer(pointer: Vector2) -> void:
    # Five broad tabs are sized for touch; the fifth opens the evidence notebook.
    if pointer.y >= 47.0 and pointer.y <= 76.0 and pointer.x >= 24.0 and pointer.x <= 296.0:
        inventory_page = clampi(int((pointer.x - 24.0) / 54.4), 0, 4)
        _play_sound("camera_switch.wav")
    elif inventory_page == 4 and pointer.y >= 82.0 and pointer.y <= 128.0:
        var row_index := int((pointer.y - 82.0) / 19.0)
        if row_index >= 0 and row_index < mini(2, readable_notes.size()):
            selected_note_index = clampi(row_index + maxi(0, readable_notes.size() - 2), 0, readable_notes.size() - 1)
            _play_sound("paper_rustle.wav")
    elif pointer.x >= 278.0 and pointer.y <= 48.0:
        inventory_open = false


func _add_readable_note(note_id: String, title: String, body: String) -> void:
    for existing in readable_notes:
        if str(existing.get("id", "")) == note_id:
            return
    readable_notes.append({"id": note_id, "title": title, "body": body})
    selected_note_index = readable_notes.size() - 1
    _save_progress()


func _load_full_release_inventory_icon(icon_name: String) -> Texture2D:
    if icon_name.is_empty():
        return null
    var state := "normal"
    if icon_name == "flashlight":
        state = "on" if flashlight else "off"
    var cache_key := icon_name + "|" + state
    if full_release_inventory_icon_cache.has(cache_key):
        return full_release_inventory_icon_cache[cache_key] as Texture2D
    var icon_path := "res://art/release_import_full/inventory/%s/%s_%s.png" % [icon_name, icon_name, state]
    var texture: Texture2D = null
    if ResourceLoader.exists(icon_path):
        texture = load(icon_path) as Texture2D
    full_release_inventory_icon_cache[cache_key] = texture
    return texture

func _draw_inventory_item_slot(slot: Rect2, title: String, detail: String, owned: bool, accent: Color, icon_name: String = "") -> void:
    draw_rect(slot, Color("#182321") if owned else Color("#101617"))
    draw_rect(slot, accent if owned else Color("#46504a"), false, 1)
    var icon_texture := _load_full_release_inventory_icon(icon_name)
    if icon_texture is Texture2D:
        draw_texture_rect(icon_texture, Rect2(slot.position.x + 3, slot.position.y + 3, 18, 18), false, Color(1, 1, 1, 1.0 if owned else 0.38))
    else:
        draw_rect(Rect2(slot.position.x + 5, slot.position.y + 5, 14, 14), accent if owned else Color("#343d39"))
        if owned:
            draw_rect(Rect2(slot.position.x + 9, slot.position.y + 9, 6, 6), Color("#e0d1ad"))
    _pixel_text(title, int(slot.position.x + 24), int(slot.position.y + 13), Color("#e0d4bc") if owned else Color("#78817a"))
    _pixel_text(detail, int(slot.position.x + 24), int(slot.position.y + 26), Color("#aeb6a5") if owned else Color("#68716b"))


func _draw_inventory() -> void:
    draw_rect(Rect2(12, 20, 296, 158), Color("#070c0eee"))
    draw_rect(Rect2(12, 20, 296, 158), Color("#a18e6b"), false, 2)
    draw_rect(Rect2(17, 25, 286, 148), Color("#10191b"))
    _pixel_text("ЛИЧНЫЕ ВЕЩИ ИВАНА", 27, 39, Color("#e0d4bc"))
    draw_rect(Rect2(277, 27, 18, 15), Color("#482f2b"))
    draw_rect(Rect2(277, 27, 18, 15), Color("#a98770"), false, 1)
    _pixel_text("X", 283, 39, Color("#f0d7c2"))
    var tab_names := ["СНАР.", "РЕС.", "УЛИКИ", "ДЕЛО", "ЗАПИСКИ"]
    for tab_index in range(5):
        var tab := Rect2(24 + tab_index * 54.4, 47, 51, 19)
        draw_rect(tab, Color("#66502d") if inventory_page == tab_index else Color("#26322e"))
        draw_rect(tab, Color("#d2b77f") if inventory_page == tab_index else Color("#56665b"), false, 1)
        _pixel_text(tab_names[tab_index], int(tab.position.x + 3), 60, Color("#f0dfbd") if inventory_page == tab_index else Color("#aab2a4"), tab.size.x - 6.0, 1)
    draw_line(Vector2(24, 72), Vector2(296, 72), Color("#59665b"), 1)
    match inventory_page:
        0:
            _pixel_text("ОСНОВНОЕ СНАРЯЖЕНИЕ", 29, 85, Color("#cdbb98"))
            _draw_inventory_item_slot(Rect2(27, 91, 128, 35), "ФОНАРИК", "F — включить / выключить", flashlight_owned, Color("#d4bb78"), "flashlight")
            _draw_inventory_item_slot(Rect2(163, 91, 128, 35), "ПЛАНШЕТ", "M — карта / C — камеры", tablet_owned, Color("#83a89a"))
            _pixel_text("СОСТОЯНИЕ: " + ("ФОНАРЬ ВКЛЮЧЁН" if flashlight else "ФОНАРЬ ВЫКЛЮЧЕН") if flashlight_owned else "СНАРЯЖЕНИЕ ЕЩЁ НЕ ПОЛУЧЕНО", 29, 145, Color("#b8c2ad"))
        1:
            _pixel_text("ПЕРЕНОСИМЫЕ РЕСУРСЫ", 29, 85, Color("#cdbb98"))
            _draw_inventory_item_slot(Rect2(27, 91, 128, 35), "КАНИСТРЫ", "%d / 2 · топливо генератора" % canisters, canisters > 0, Color("#c69b61"), "oilcan")
            _draw_inventory_item_slot(Rect2(163, 91, 128, 35), "ТОПЛИВО", "%d секунд в баке" % int(fuel), fuel > 0.0, Color("#d5b66e"), "battery")
            _pixel_text("ПЕРЕКУС: " + ("ИСПОЛЬЗОВАН" if meal_used_this_night else "ДОСТУПЕН В СТОЛОВОЙ"), 29, 145, Color("#b8c2ad"))
            _pixel_text("АПТЕЧКА: " + ("ИСПОЛЬЗОВАНА" if medicine_used_this_night else "ДОСТУПНА В МЕДПУНКТЕ"), 29, 158, Color("#b8c2ad"))
        2:
            _pixel_text("СОБРАННЫЕ МАТЕРИАЛЫ РАССЛЕДОВАНИЯ", 29, 85, Color("#cdbb98"))
            _draw_inventory_item_slot(Rect2(27, 91, 128, 35), "УЛИКИ", "%d записей в деле" % clues, clues > 0, Color("#9ab18c"), "notebook")
            _draw_inventory_item_slot(Rect2(163, 91, 128, 35), "ОСМОТРЫ", "%d / 10 объектов" % location_objectives.count(true), location_objectives.count(true) > 0, Color("#b5a078"), "wrench")
            _pixel_text("ЗЕРКАЛО: " + ("ЗАПИСЬ СОХРАНЕНА" if evidence_collected else "НЕ ИССЛЕДОВАНО"), 29, 145, Color("#b8c2ad"))
            _pixel_text("ПАРК: " + ("СЛЕДЫ ЗАНЕСЕНЫ" if park_clue_collected else "УЛИКА НЕ НАЙДЕНА"), 29, 158, Color("#b8c2ad"))
        3:
            _pixel_text("ТЕКУЩЕЕ ДЕЛО / ХОД РАССЛЕДОВАНИЯ", 29, 85, Color("#cdbb98"))
            _pixel_text("СМЕНА: %d / 6" % mini(night, 6), 29, 102, Color("#e0d4bc"))
            _pixel_text("ВЫПОЛНЕНО: %d / %d ЗАДАЧ" % [tasks_done, task_total], 29, 116, Color("#b8c2ad"))
            _pixel_text("УЛИКИ: %d  ·  КАНИСТРЫ: %d" % [clues, canisters], 29, 130, Color("#b8c2ad"))
            _pixel_text("ПРОГРЕСС СОХРАНЯЕТСЯ АВТОМАТИЧЕСКИ", 29, 153, Color("#91a18e"))
        4:
            _pixel_text("ЛИЧНЫЙ БЛОКНОТ / НАЙДЕНО: %d" % readable_notes.size(), 29, 84, Color("#cdbb98"))
            if readable_notes.is_empty():
                _pixel_text("ПОКА НЕТ ЗАПИСОК. ИЩИТЕ БУМАГИ,", 29, 111, Color("#aab2a4"))
                _pixel_text("ЖУРНАЛЫ И СООБЩЕНИЯ В ЗДАНИИ.", 29, 125, Color("#aab2a4"))
            else:
                var first_visible := maxi(0, mini(selected_note_index - 1, readable_notes.size() - 2))
                for row_index in range(mini(2, readable_notes.size())):
                    var note_index := first_visible + row_index
                    var note: Dictionary = readable_notes[note_index]
                    var row_y := 89 + row_index * 17
                    draw_rect(Rect2(26, row_y - 10, 268, 14), Color("#56452d", 0.78) if note_index == selected_note_index else Color("#202c29", 0.9))
                    _pixel_text(str(note.get("title", "ЗАПИСЬ")), 31, row_y, Color("#f0dfbd") if note_index == selected_note_index else Color("#aab2a4"))
                var selected: Dictionary = readable_notes[selected_note_index]
                draw_line(Vector2(27, 115), Vector2(293, 115), Color("#786b53"), 1)
                _pixel_text(str(selected.get("body", "")), 29, 151, Color("#d2d0bd"))
                _pixel_text("↑ / ↓ — ВЫБРАТЬ ЗАПИСЬ", 29, 168, Color("#91a18e"))
    if inventory_page != 4:
        _pixel_text("◀ ▶ / КАСАНИЕ ВКЛАДКИ · TAB — ЗАКРЫТЬ", 29, 169, Color("#8d998f"))

func _draw_camera_feed() -> void:
    # Every company camera uses the exact same full-room art plate as exploration.
    # The park is public land and has no HOPPER CCTV installation.
    var view_room := _camera_room_for_channel(camera_channel)
    _draw_room_plate(view_room)
    var foreground_room := room
    room = view_room
    _draw_room_foreground()
    room = foreground_room
    var previous_room := room
    room = view_room
    if view_room == 0:
        _draw_office()
    elif view_room == 5:
        _draw_generator()
    elif view_room == 2:
        _draw_canister_props()
    room = previous_room

    # Every visible mascot is drawn at its current position in the surveyed room.
    for enemy in range(5):
        if night >= _mascot_unlock_night(enemy) and enemy_room[enemy] == view_room and not dead:
            _draw_mascot(enemy, enemy_x[enemy], enemy_y[enemy])

    # CCTV shows the whole room, including Ivan when he is inside the selected camera zone.
    # A hidden player remains hidden; the surveillance feed never reveals locker occupants.
    if room == view_room and not in_locker and not dead:
        var previous_flashlight := flashlight
        flashlight = false
        _draw_player()
        flashlight = previous_flashlight

    # Fixed-lens CCTV treatment: low-light monochrome, scanlines and mild signal noise.
    draw_rect(Rect2(0, 0, W, 17), Color("#030809", 0.82))
    draw_rect(Rect2(0, H - 19, W, 19), Color("#030809", 0.86))
    for y in range(0, H, 3):
        draw_line(Vector2(0, y), Vector2(W, y), Color(0.72, 0.82, 0.75, 0.055), 1)
    var flicker_alpha := 0.025 + absf(sin(ambience_clock * 17.0)) * 0.025
    draw_rect(Rect2(0, 17, W, H - 36), Color(0.70, 0.82, 0.74, flicker_alpha))
    if int(ambience_clock * 2.0) % 11 == 0:
        var noise_y := float(int(ambience_clock * 37.0) % 150) + 17.0
        draw_rect(Rect2(0, noise_y, W, 1), Color(0.78, 0.88, 0.8, 0.12))
    # Rolling tape damage is brief and restrained, so the room remains readable.
    var signal_phase := fposmod(ambience_clock * 31.0, 173.0)
    if signal_phase < 3.0:
        var band_y := 17.0 + signal_phase
        draw_rect(Rect2(0, band_y, W, 2), Color("#c7d6c6", 0.13))
        draw_rect(Rect2(0, band_y + 3.0, W, 1), Color("#172421", 0.30))
    if int(ambience_clock * 1.7) % 17 == 0:
        var tear_y := 24.0 + float(int(ambience_clock * 19.0) % 112)
        draw_rect(Rect2(12, tear_y, 54, 1), Color("#d0dfcf", 0.16))
        draw_rect(Rect2(247, tear_y + 1.0, 61, 1), Color("#d0dfcf", 0.10))

    # The CCTV signal degrades with the building's remaining power.
    # At zero power the feed is lost, so the player must restore the generator.
    var signal_loss := clampf((24.0 - power) / 24.0, 0.0, 1.0)
    if signal_loss > 0.0:
        var interference := 0.10 + signal_loss * 0.34
        for band in range(5):
            var band_y := fposmod(ambience_clock * (19.0 + band * 3.0) + float(band * 31), 142.0) + 18.0
            draw_rect(Rect2(0, band_y, W, 1.0 + signal_loss), Color("#c2d0c4", interference * (0.45 + 0.1 * float(band))))
        draw_rect(Rect2(0, 17, W, H - 36), Color("#071014", signal_loss * 0.34))
    if power <= 0.5:
        draw_rect(Rect2(0, 17, W, H - 36), Color("#020506", 0.96))
        _pixel_text("НЕТ ПИТАНИЯ", 119, 88, Color("#d28a78"))
        _pixel_text("ВОССТАНОВИТЕ ГЕНЕРАТОР", 92, 101, Color("#a7aaa0"))

    # Motion detection is unavailable when the surveillance circuit has no power.
    var detected_mascots: Array[String] = []
    if power > 0.5:
        for enemy in range(5):
            if night >= _mascot_unlock_night(enemy) and enemy_room[enemy] == view_room and not dead:
                detected_mascots.append(str(MASCOTS[enemy]).to_upper())
    if power <= 0.5:
        draw_rect(Rect2(211, 20, 98, 13), Color("#21100e", 0.86))
        draw_circle(Vector2(219, 26), 2.0, Color("#bd6254", 0.78))
        _pixel_text("OFFLINE", 225, 29, Color("#d28a78"))
    elif not detected_mascots.is_empty():
        var alert_pulse := 0.55 + 0.45 * absf(sin(ambience_clock * 6.0))
        draw_rect(Rect2(211, 20, 98, 13), Color("#260d0b", 0.78))
        draw_rect(Rect2(211, 20, 98, 13), Color("#a94a3d", 0.42 + alert_pulse * 0.32), false, 1)
        draw_circle(Vector2(219, 26), 2.0, Color("#ef6653", alert_pulse))
        _pixel_text("ДВИЖЕНИЕ", 225, 29, Color("#f0b2a1", alert_pulse))
    else:
        draw_rect(Rect2(211, 20, 98, 13), Color("#0c1714", 0.66))
        draw_circle(Vector2(219, 26), 2.0, Color("#6c9a7c", 0.72))
        _pixel_text("ТИХО", 225, 29, Color("#9ab6a0", 0.72))

    # Lens brackets and recording indicator make the camera feel like physical hardware.
    var rec_blink := 0.55 + 0.45 * absf(sin(ambience_clock * 3.8))
    draw_circle(Vector2(294, 9), 2.0, Color("#d34b3f", rec_blink))
    _pixel_text("REC", 278, 12, Color("#d78a79", rec_blink))
    _pixel_text("HOPPER INC. / CCTV     CAM %02d / 15" % camera_channel, 8, 12, Color("#b6c4b5"))
    draw_line(Vector2(7, 23), Vector2(17, 23), Color("#aab9aa", 0.30), 1)
    draw_line(Vector2(7, 23), Vector2(7, 33), Color("#aab9aa", 0.30), 1)
    draw_line(Vector2(313, 23), Vector2(303, 23), Color("#aab9aa", 0.30), 1)
    draw_line(Vector2(313, 23), Vector2(313, 33), Color("#aab9aa", 0.30), 1)
    draw_line(Vector2(7, 155), Vector2(17, 155), Color("#aab9aa", 0.24), 1)
    draw_line(Vector2(7, 155), Vector2(7, 145), Color("#aab9aa", 0.24), 1)
    draw_line(Vector2(313, 155), Vector2(303, 155), Color("#aab9aa", 0.24), 1)
    draw_line(Vector2(313, 155), Vector2(313, 145), Color("#aab9aa", 0.24), 1)
    _pixel_text(ROOM_NAMES[view_room] + "  |  ОБЗОР ВСЕЙ ЛОКАЦИИ", 8, 174, Color("#b6c4b5"))
    _pixel_text("‹ ЛЕВО / ПРАВО ›  •  C / ВЫХОД", 194, 174, Color("#91a295"))
    # Fifteen direct touch targets make camera changes predictable on a phone.
    for channel_index in range(15):
        var chip_width := float(W) / 15.0
        var chip := Rect2(float(channel_index) * chip_width + 1.5, 21, chip_width - 3.0, 9.0)
        var selected := camera_channel == channel_index + 1
        draw_rect(chip, Color("#b58c54", 0.95) if selected else Color("#14201e", 0.92))
        draw_rect(chip, Color("#e8d2a4", 0.9) if selected else Color("#63766a", 0.72), false, 1)
        _pixel_text(str(channel_index + 1), int(chip.position.x + chip.size.x * 0.5 - 2.0), 29, Color("#101515") if selected else Color("#b8c5b6"))

func _draw_jumpscare() -> void:
    var i := last_death_index
    var progress := 1.0 - jumpscare_time / 1.15
    var scale_factor := 1.0 + progress * 1.65
    var shake := (sin(ambience_clock * 83.0) + sin(ambience_clock * 47.0)) * (2.0 + progress * 5.0)
    draw_rect(Rect2(0,0,W,H),Color("#08090a"))
    draw_set_transform(Vector2(160.0 + shake, 90.0 + sin(ambience_clock*61.0)*3.0), 0.0, Vector2(scale_factor, scale_factor))
    _draw_mascot(i, 0.0, 58.0)
    draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
    if jumpscare_time > 0.0:
        var flash_alpha := 0.12 + 0.16 * absf(sin(ambience_clock * 49.0))
        draw_rect(Rect2(0,0,W,H),Color(0.65,0.04,0.02,flash_alpha))
        if int(ambience_clock * 24.0) % 3 == 0:
            draw_rect(Rect2(0,randf_range(20.0,145.0),W,randf_range(2.0,7.0)),Color(0.8,0.82,0.76,0.16))

func _draw_vignette() -> void:
    var darkness := 0.20 + (1.0 - power / 100.0) * 0.18
    if flashlight and flashlight_owned:
        darkness *= 0.72
    draw_rect(Rect2(0,0,W,5),Color(0,0,0,0.45))
    draw_rect(Rect2(0,H-8,W,8),Color(0,0,0,0.42))
    draw_rect(Rect2(0,0,6,H),Color(0,0,0,0.28))
    draw_rect(Rect2(W-6,0,6,H),Color(0,0,0,0.28))
    if power < 25.0:
        draw_rect(Rect2(0,0,W,H),Color(0.08,0.02,0.01,0.06+0.04*sin(ambience_clock*12.0)))
    if psyche < 25.0 and started and not camera_mode and not paused:
        var hallucination_alpha := (25.0 - psyche) / 25.0 * (0.035 + 0.035 * absf(sin(ambience_clock * 8.0)))
        draw_rect(Rect2(0, 0, W, H), Color("#5d2528", hallucination_alpha))
        if int(ambience_clock * 3.0) % 7 == 0:
            var false_shadow_x := fposmod(ambience_clock * 53.0, 280.0) + 20.0
            draw_rect(Rect2(false_shadow_x, 104, 2, 22), Color("#090d0d", hallucination_alpha * 1.8))

func _pixel_text(text: String, x: int, y: int, color: Color, max_width: float = 300.0, max_lines: int = 3) -> void:
    # Keep every drawn line inside the 320x180 logical viewport.
    var font_ref := ThemeDB.fallback_font
    var font_size := 10
    var safe_x := clampi(x, 2, W - 20)
    var available_width := maxf(8.0, minf(max_width, float(W - safe_x - 4)))
    var lines: Array[String] = []

    for paragraph in text.split("\n"):
        var current := ""
        for word in paragraph.split(" ", false):
            if word.is_empty():
                continue
            var candidate := word if current.is_empty() else current + " " + word
            if font_ref.get_string_size(candidate, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x <= available_width:
                current = candidate
                continue

            if not current.is_empty():
                lines.append(current)
                current = ""

            # A single long Russian word must also wrap instead of escaping the screen.
            var fragment := ""
            for character in word:
                var next_fragment := fragment + character
                if not fragment.is_empty() and font_ref.get_string_size(next_fragment, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > available_width:
                    lines.append(fragment)
                    fragment = character
                else:
                    fragment = next_fragment
            current = fragment

        if not current.is_empty() or paragraph.is_empty():
            lines.append(current)

    if lines.is_empty():
        return

    var line_limit := maxi(1, max_lines)
    var was_truncated := lines.size() > line_limit
    while lines.size() > line_limit:
        lines.pop_back()
    if was_truncated:
        var last_index := lines.size() - 1
        var last_line := lines[last_index]
        while not last_line.is_empty() and font_ref.get_string_size(last_line + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > available_width:
            last_line = last_line.substr(0, last_line.length() - 1)
        lines[last_index] = last_line + "…"

    var line_count := lines.size()
    var first_y := y - (line_count - 1) * 11
    var max_first_y := H - 4 - (line_count - 1) * 11
    first_y = clampi(first_y, 10, max_first_y)
    for line_index in range(line_count):
        var baseline := first_y + line_index * 11
        draw_string(font_ref, Vector2(safe_x + 1, baseline + 1), lines[line_index], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(0.0, 0.0, 0.0, 0.9))
        draw_string(font_ref, Vector2(safe_x, baseline), lines[line_index], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)
