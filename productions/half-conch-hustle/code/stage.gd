# stage.gd — REFERENCE SCAFFOLD for the Half-Conch Hustle stage (not yet wired into godot-rigs).
# Alignment notes (Muse, 2026-12-31): formations.yaml slots carry BOTH normalized position
# (0-1) and godot_position (1280x720 px) — the loader below must read godot_position.
# Rig scenes are per-character (rigs/keone.tscn, rigs/kimo.tscn, rigs/ku.tscn, rigs/kainoa.tscn);
# there is no shared yni scene — the Guyz are individual bodies.
# Tints come from beats/color-variants.yaml (Keone blue, Kimo red, Ku green, Kainoa yellow).

extends Node2D

@export var beat_sheet: Resource   # or load the JSON/YAML at runtime
@export var formations: Resource

func _ready():
    # Example: instantiate one formation
    call_deferred("load_formation", "standoff")

func load_formation(name: String):
    var form = formations.get_formation(name)
    for slot in form.slots:
        var char = load_character(slot.character)
        char.position = Vector2(slot.position[0], slot.position[1])
        char.z_index = slot.z_index
        char.modulate = Color(slot.get("tint", Color.WHITE))  # from color-variants
        if slot.get("visible", true) == false:
            char.visible = false
        add_child(char)
        # Optional: play pose
        if char.has_method("play_pose"):
            char.play_pose(slot.pose)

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
