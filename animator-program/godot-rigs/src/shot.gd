extends RefCounted
## A shot is one or more rig animations sharing a frame, plus an optional
## authored camera framing. Single-rig animation files still load as a
## one-character shot so existing demos keep working.
##
## Multi-character JSON:
## {
##   "fps": 24, "duration": 4.0, "size": [1280, 720],
##   "framing": "two-shot",
##   "background_color": "#d9c7a3",
##   "placeholder": true,
##   "characters": [
##     {"id": "dig", "rig": "dig", "slot": "left", "keys": [...]},
##     {"id": "iau", "rig": "iau", "slot": "right", "keys": [...]}
##   ]
## }
## A character may set "placement" to override the framing slot.
## Framings live in camera-kit.json next to this project (authored, never
## computed from the action).

const Anim := preload("res://src/anim.gd")
const Rig := preload("res://src/rig.gd")

var data := {}
var base_dir := ""
var fps := 24.0
var duration := 0.0
var size := Vector2i(1280, 720)
var framing := ""
var characters: Array = []   # {id, anim, placement: {scale, offset, mirror}}
var camera_kit := {}


static func fail(msg: String) -> Dictionary:
	return {"ok": false, "error": msg}


static func load_shot(path: String, rigs_dir: String, placeholder_flag: bool,
		kit_path: String = "") -> Dictionary:
	var r := Rig.read_json(path)
	if not r.ok:
		return r
	var s = new()
	s.data = r.data
	s.base_dir = path.get_base_dir()
	var kit := kit_path
	if kit == "":
		kit = ProjectSettings.globalize_path("res://camera-kit.json")
	if FileAccess.file_exists(kit):
		var kr := Rig.read_json(kit)
		if not kr.ok:
			return kr
		s.camera_kit = kr.data
	var err: String = s._build(rigs_dir, placeholder_flag, path.get_file())
	if err != "":
		return fail(err)
	return {"ok": true, "shot": s}


func _build(rigs_dir: String, placeholder_flag: bool, label: String) -> String:
	var d := data
	fps = float(d.get("fps", 24))
	if fps <= 0.0:
		return label + ": fps must be > 0"

	if d.has("characters"):
		return _build_multi(rigs_dir, placeholder_flag, label)
	return _build_single(rigs_dir, placeholder_flag, label)


func _build_single(rigs_dir: String, placeholder_flag: bool, label: String) -> String:
	var r := Anim.load_from_data(data, base_dir, rigs_dir, placeholder_flag, label)
	if not r.ok:
		return r.error
	var anim = r.anim
	fps = anim.fps
	duration = anim.duration
	size = anim.size
	var pl: Dictionary = data.get("placement", {})
	characters = [{
		"id": String(data.get("rig", "rig")),
		"anim": anim,
		"placement": {
			"scale": float(pl.get("scale", 1.0)),
			"offset": pl.get("offset", [0, 0]),
			"mirror": bool(pl.get("mirror", false)),
		},
		"tint": String(data.get("tint", "")),
	}]
	return ""


func _build_multi(rigs_dir: String, placeholder_flag: bool, label: String) -> String:
	var d := data
	var clist = d.characters
	if typeof(clist) != TYPE_ARRAY or clist.is_empty():
		return label + ": 'characters' must be a non-empty list"
	framing = String(d.get("framing", ""))
	size = Vector2i(1280, 720)
	if d.has("size"):
		size = Vector2i(int(d.size[0]), int(d.size[1]))
	elif framing != "":
		var fr := _framing(framing)
		if fr.is_empty():
			return label + ": unknown framing '%s'" % framing
		if fr.has("size"):
			size = Vector2i(int(fr.size[0]), int(fr.size[1]))
	if size.x <= 0 or size.y <= 0 or size.x % 2 or size.y % 2:
		return label + ": size must be positive and even (H.264 needs even dimensions)"

	var max_dur := 0.0
	var seen := {}
	for i in clist.size():
		var c = clist[i]
		if typeof(c) != TYPE_DICTIONARY:
			return label + ": character %d is not an object" % i
		if not c.has("rig"):
			return label + ": character %d has no 'rig'" % i
		var cid := String(c.get("id", c.rig))
		if seen.has(cid):
			return label + ": duplicate character id '%s'" % cid
		seen[cid] = true
		var piece: Dictionary = c.duplicate(true)
		piece["placeholder"] = bool(d.get("placeholder", false)) or bool(c.get("placeholder", false))
		if not piece.has("fps"):
			piece["fps"] = fps
		if d.has("duration") and not piece.has("duration"):
			piece["duration"] = d.duration
		# Size on the piece is the rig canvas; the shot size is the frame.
		piece.erase("size")
		var r := Anim.load_from_data(piece, base_dir, rigs_dir, placeholder_flag,
			"%s/%s" % [label, cid])
		if not r.ok:
			return r.error
		var anim = r.anim
		if absf(anim.fps - fps) > 1e-6:
			return label + ": character '%s' fps %s does not match shot fps %s" % [cid, anim.fps, fps]
		max_dur = maxf(max_dur, anim.duration)
		var placed := _placement_for(c, framing, label, cid)
		if placed.has("error"):
			return placed.error
		var tint := String(c.get("tint", ""))
		characters.append({"id": cid, "anim": anim, "placement": placed, "tint": tint})

	duration = float(d.get("duration", max_dur))
	if duration < max_dur - 1e-6:
		return label + ": duration ends before a character's last key"
	return ""


func _framing(name: String) -> Dictionary:
	var framings = camera_kit.get("framings", {})
	if typeof(framings) != TYPE_DICTIONARY or not framings.has(name):
		return {}
	var fr = framings[name]
	return fr if typeof(fr) == TYPE_DICTIONARY else {}


func _placement_for(c: Dictionary, framing_name: String, label: String, cid: String) -> Dictionary:
	if c.has("placement"):
		var pl: Dictionary = c.placement
		return {
			"scale": float(pl.get("scale", 1.0)),
			"offset": pl.get("offset", [0, 0]),
			"mirror": bool(pl.get("mirror", false)),
		}
	var slot := String(c.get("slot", ""))
	if slot == "":
		return {"scale": 1.0, "offset": [0, 0], "mirror": false}
	if framing_name == "":
		return {"error": label + ": character '%s' names slot '%s' but the shot has no framing" % [cid, slot]}
	var fr := _framing(framing_name)
	if fr.is_empty():
		return {"error": label + ": unknown framing '%s'" % framing_name}
	var slots = fr.get("slots", {})
	if typeof(slots) != TYPE_DICTIONARY or not slots.has(slot):
		return {"error": label + ": framing '%s' has no slot '%s'" % [framing_name, slot]}
	var sl: Dictionary = slots[slot]
	return {
		"scale": float(sl.get("scale", 1.0)),
		"offset": sl.get("offset", [0, 0]),
		"mirror": bool(sl.get("mirror", false)),
	}


func frame_count() -> int:
	return int(round(duration * fps)) + 1
