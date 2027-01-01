# stage.gd — REFERENCE SCAFFOLD for the Half-Conch Hustle stage (not yet wired into godot-rigs).
# Alignment notes (Muse, 2026-12-31): formations.yaml slots carry BOTH normalized position
# (0-1) and godot_position (1280x720 px) — the loader below must read godot_position.
# Rig scenes are per-character (rigs/keone.tscn, rigs/kimo.tscn, rigs/ku.tscn, rigs/kainoa.tscn);
# there is no shared yni scene — the Guyz are individual bodies.
# CHARACTER COLORS: beats/color-variants.yaml is the palette of record and the SINGLE source
# for character colors in code. Its tints are measured from each character's own rig art
# (Keone blue, Kimo red, Ku green, Kainoa yellow — values live in the palette file only).
# Code must NEVER hardcode a character color — load the palette and look the character up.

extends Node2D

@export var beat_sheet: Resource   # or load the JSON/YAML at runtime
@export var formations: Resource
@export_file("*.yaml") var palette_path := "res://beats/color-variants.yaml"  # palette of record

var palette: Dictionary = {}  # character id ("KEONE") -> Color, filled by load_palette()

func _ready():
    palette = load_palette(palette_path)
    # Example: instantiate one formation
    call_deferred("load_formation", "standoff")

# Minimal reader for the palette of record's fixed layout:
#   color_variants:
#     KEONE:
#       tint: [r, g, b]
#       hex: "#RRGGBB"
# The tint triple wins; hex is the fallback if a tint is ever missing.
func load_palette(path: String) -> Dictionary:
    var result: Dictionary = {}
    var file := FileAccess.open(path, FileAccess.READ)
    if file == null:
        push_warning("stage.gd: palette not found at %s — characters keep default colors" % path)
        return result
    var char_re := RegEx.new()
    char_re.compile("^  ([A-Z_]+):$")
    var tint_re := RegEx.new()
    tint_re.compile("^\\s+tint:\\s*\\[([0-9.]+),\\s*([0-9.]+),\\s*([0-9.]+)\\]")
    var hex_re := RegEx.new()
    hex_re.compile("^\\s+hex:\\s*\"(#[0-9A-Fa-f]{6})\"")
    var current := ""
    while not file.eof_reached():
        var line := file.get_line()
        var m := char_re.search(line)
        if m:
            current = m.get_string(1)
            continue
        if current == "":
            continue
        m = tint_re.search(line)
        if m:
            result[current] = Color(float(m.get_string(1)), float(m.get_string(2)), float(m.get_string(3)))
            continue
        m = hex_re.search(line)
        if m and not result.has(current):
            result[current] = Color.html(m.get_string(1))
    return result

func palette_color(character_id: String) -> Color:
    # Palette of record only — no character colors hardcoded here.
    # A character missing from the palette is left at the default white modulate.
    return palette.get(character_id.to_upper(), Color.WHITE)

func load_formation(formation_name: String):
    var form = formations.get_formation(formation_name)
    for slot in form.slots:
        var char_node = load_character(slot.character)
        char_node.position = Vector2(slot.position[0], slot.position[1])
        char_node.z_index = slot.z_index
        char_node.modulate = palette_color(slot.character)  # from beats/color-variants.yaml
        if slot.get("visible", true) == false:
            char_node.visible = false
        add_child(char_node)
        # Optional: play pose
        if char_node.has_method("play_pose"):
            char_node.play_pose(slot.pose)

func load_character(id: String) -> Node2D:
    # Swap for your actual rig loader (AnimatedSprite2D or custom rig scene)
    var scene = load("res://rigs/%s.tscn" % id.to_lower())
    return scene.instantiate()

# Character scene template (paka.tscn / keone.tscn / kimo.tscn / ku.tscn / kainoa.tscn etc.):
#   Node2D (root)
#   └── AnimatedSprite2D
#       └── SpriteFrames (from the .rig.v2.json or pre-baked SpriteFrames)

# Prop attachment helper (defs in beats/prop-offsets.yaml):
func attach_prop(prop_id: String, parent: Node2D, prop_offsets: Dictionary):
    var def = prop_offsets[prop_id]
    var prop = load("res://props/%s.tscn" % prop_id).instantiate()
    prop.position = Vector2(def.offset[0], def.offset[1]) if def.has("offset") else Vector2.ZERO
    prop.z_index = def.get("z_index", 0)
    parent.add_child(prop)
