extends RefCounted
## Animation file evaluation: key poses, easing, follow-through, layer states.
##
## Animation JSON (paths relative to the animation file):
## {
##   "rig": "iau",                 # <rigs>/<rig>.rig.v2.json
##   "fps": 24,
##   "size": [1280, 720],          # output frame; default = rig master canvas
##   "placement": {"scale": 1.0, "offset": [0, 0], "mirror": false},
##   "background": "bg.png",       # optional image (scaled to the frame) or "#rrggbb"
##   "background_color": "#eee6cd",# optional solid colour behind everything
##   "follow_through": {"lag": 0.08, "parts": ["crest", "tail"]},  # optional
##   "layer_states": {             # machine-readable per-pose layering
##     "grip": {"order": [...], "props": [{"name": "page", "after": "forearm_L",
##               "parent": "hand_R", "file": "page.png", "bbox_master": [..]}]}
##   },
##   "keys": [
##     {"t": 0.0, "pose": {}},
##     {"t": 1.0, "pose": {"forearm_R": 40, "__dy": 6}, "ease": "smooth"},
##     {"t": 2.0, "name": "grip", "pose": {...}, "layers": "grip"}
##   ]
## }
## Angles: degrees, positive = counter-clockwise as viewed (PIL convention of
## the existing renderers). "__dx"/"__dy" shift the whole rig (positive dy = down).
## A part missing from a key is at rest (0) in that key.
## "ease" on a key shapes the motion FROM that key to the next:
## "smooth" (slow in / slow out, default), "linear", "in", "out", "hold".

const Rig := preload("res://src/rig.gd")

var rig
var data := {}
var base_dir := ""
var rigs_dir := ""
var fps := 24.0
var keys: Array = []
var duration := 0.0
var size := Vector2i(720, 720)
var lag := 0.0
var lag_parts := {}      # empty = all parts
var states := {}         # name -> resolved {"order": [...], "props": {name: {...}}}
var props := {}          # prop name -> {texture, bbox, parent}
var key_state: Array = []  # per key: state name or "" for rest


static func fail(msg: String) -> Dictionary:
	return {"ok": false, "error": msg}


static func load_anim(path: String, rigs_dir: String, placeholder_flag: bool) -> Dictionary:
	var r := Rig.read_json(path)
	if not r.ok:
		return r
	return load_from_data(r.data, path.get_base_dir(), rigs_dir, placeholder_flag, path.get_file())


## Load from an already-parsed dictionary (used by multi-character shots).
static func load_from_data(d: Dictionary, base_dir: String, rigs_dir: String,
		placeholder_flag: bool, label: String) -> Dictionary:
	var a = new()
	a.data = d
	a.base_dir = base_dir
	a.rigs_dir = rigs_dir
	if not d.has("rig"):
		return fail(label + ": animation has no 'rig'")
	var use_ph := placeholder_flag or bool(d.get("placeholder", false))
	var rr := Rig.load_rig(rigs_dir, String(d.rig), use_ph)
	if not rr.ok:
		return rr
	a.rig = rr.rig
	var err: String = a._build()
	if err != "":
		return fail(label + ": " + err)
	return {"ok": true, "anim": a}


func _rel(p: String) -> String:
	return p if p.is_absolute_path() else base_dir.path_join(p)


func _build() -> String:
	var d := data
	fps = float(d.get("fps", 24))
	if fps <= 0.0:
		return "fps must be > 0"
	size = rig.canvas
	if d.has("size"):
		size = Vector2i(int(d.size[0]), int(d.size[1]))
	if size.x <= 0 or size.y <= 0 or size.x % 2 or size.y % 2:
		return "size must be positive and even (H.264 needs even dimensions)"

	if not d.has("keys") or typeof(d.keys) != TYPE_ARRAY or d.keys.is_empty():
		return "animation has no keys"
	keys = d.keys.duplicate(true)
	var last := -1.0
	for k in keys:
		if typeof(k) != TYPE_DICTIONARY or not k.has("t"):
			return "every key needs 't'"
		if float(k.t) < last:
			return "keys must be sorted by t"
		last = float(k.t)
		var pose = k.get("pose", {})
		if typeof(pose) != TYPE_DICTIONARY:
			return "key at t=%s: pose is not an object" % k.t
		for pn in pose:
			if pn in Rig.OFFSET_KEYS:
				continue
			if not rig.parts.has(pn) and not String(pn).begins_with("prop:"):
				return "key at t=%s: unknown pose part '%s'" % [k.t, pn]
		var e := String(k.get("ease", "smooth"))
		if e not in ["smooth", "linear", "in", "out", "hold"]:
			return "key at t=%s: unknown ease '%s'" % [k.t, e]
	duration = float(d.get("duration", keys[-1].t))
	if duration < float(keys[-1].t):
		return "duration ends before the last key"

	var ft = d.get("follow_through", {})
	if typeof(ft) != TYPE_DICTIONARY:
		return "follow_through must be an object"
	lag = float(ft.get("lag", 0.0))
	if lag < 0.0:
		return "follow_through.lag must be >= 0"
	for pn in ft.get("parts", []):
		if not rig.parts.has(pn):
			return "follow_through: unknown part '%s'" % pn
		lag_parts[pn] = true

	# layer states
	var ls = d.get("layer_states", {})
	if typeof(ls) != TYPE_DICTIONARY:
		return "layer_states must be an object"
	for sn in ls:
		if typeof(ls[sn]) != TYPE_DICTIONARY:
			return "layer_state '%s' is not machine-readable (must be an object with order/props)" % sn
		var res := _resolve_state(String(sn), ls[sn])
		if res.has("error"):
			return res.error
		states[sn] = res

	# per-key layer state, carried forward until changed
	var cur := ""
	for k in keys:
		var ref := ""
		if k.has("layers"):
			if typeof(k.layers) != TYPE_STRING:
				return "key at t=%s: 'layers' must name a layer state" % k.t
			ref = k.layers
			if ref == "rest":
				cur = ""
				key_state.append(cur)
				continue
		elif k.has("name") and (states.has(k.name) or rig.overrides.has(k.name)):
			ref = String(k.name)
		if ref != "":
			if not states.has(ref):
				if rig.overrides.has(ref):
					return ("key at t=%s uses pose '%s', whose layer_manifest override is not " +
						"machine-readable: %s -- declare layer_states['%s'] in the animation") % [
						k.t, ref, JSON.stringify(rig.overrides[ref]), ref]
				return "key at t=%s: unknown layer state '%s'" % [k.t, ref]
			cur = ref
		key_state.append(cur)

	# prop: pose keys must name known props
	for k in keys:
		for pn in k.get("pose", {}):
			if String(pn).begins_with("prop:") and not props.has(String(pn).substr(5)):
				return "key at t=%s: unknown prop '%s'" % [k.t, pn]
	return ""


func _resolve_state(sn: String, st: Dictionary) -> Dictionary:
	var plist: Array = st.get("props", [])
	if typeof(plist) != TYPE_ARRAY:
		return {"error": "layer_state '%s': props must be a list" % sn}
	var names := []
	for pr in plist:
		if typeof(pr) != TYPE_DICTIONARY or not pr.has("name"):
			return {"error": "layer_state '%s': every prop needs a name" % sn}
		var pn := String(pr.name)
		if rig.parts.has(pn) or pn in names:
			return {"error": "layer_state '%s': prop name '%s' collides" % [sn, pn]}
		names.append(pn)
		var parent := String(pr.get("parent", "root"))
		if parent != "root" and not rig.parts.has(parent):
			return {"error": "layer_state '%s': prop '%s' has bad parent '%s'" % [sn, pn, parent]}
		if not props.has(pn):
			var err := _load_prop(pn, pr)
			if err != "":
				return {"error": "layer_state '%s': %s" % [sn, err]}
		props[pn].parent = parent

	var order: Array
	if st.has("order"):
		order = st.order.duplicate()
	else:
		order = rig.order.duplicate()
		for pr in plist:
			var pn := String(pr.name)
			if pn in order:
				continue
			if not pr.has("after"):
				return {"error": "layer_state '%s': prop '%s' needs 'after' (or give a full order)" % [sn, pn]}
			var idx: int = order.find(String(pr.after))
			if idx < 0:
				return {"error": "layer_state '%s': prop '%s' after unknown part '%s'" % [sn, pn, pr.after]}
			order.insert(idx + 1, pn)
	# props declared but not placed
	for pr in plist:
		if pr.has("after") and st.has("order"):
			var i: int = order.find(String(pr.name))
			if i <= 0 or order[i - 1] != String(pr.after):
				return {"error": "layer_state '%s': prop '%s' is not directly after '%s' in order" % [sn, pr.name, pr.after]}
	var cerr: String = rig.check_order(order, names)
	if cerr != "":
		return {"error": "layer_state '%s' order: %s" % [sn, cerr]}
	# every prop in the order must be declared in this state
	for n in order:
		if not rig.parts.has(n) and n not in names:
			return {"error": "layer_state '%s': '%s' is not a declared prop" % [sn, n]}
	return {"order": order, "props": names}


func _load_prop(pn: String, pr: Dictionary) -> String:
	var img := Image.new()
	var bb := Rect2()
	var fp := _rel(String(pr.get("file", "")))
	if pr.has("file") and not FileAccess.file_exists(fp) and rigs_dir != "":
		var alt := rigs_dir.path_join(String(pr.file))
		if FileAccess.file_exists(alt):
			fp = alt
	var loaded: bool = pr.has("file") and FileAccess.file_exists(fp) and img.load(fp) == OK
	if loaded:
		img.convert(Image.FORMAT_RGBA8)
		if pr.has("bbox_master"):
			var b: Array = pr.bbox_master
			bb = Rect2(b[0], b[1], b[2] - b[0], b[3] - b[1])
		else:
			bb = Rect2(0, 0, img.get_width(), img.get_height())
		if int(bb.size.x) != img.get_width() or int(bb.size.y) != img.get_height():
			return "prop '%s' image size does not match bbox_master" % pn
	elif rig.placeholder and pr.has("bbox_master"):
		var b: Array = pr.bbox_master
		bb = Rect2(b[0], b[1], b[2] - b[0], b[3] - b[1])
		var piv := bb.get_center()
		img = Rig.make_placeholder("prop_" + pn, {"bbox": bb, "pivot": piv}, null)
	else:
		return "missing art for prop '%s': %s" % [pn, fp]
	props[pn] = {"texture": ImageTexture.create_from_image(img), "bbox": bb, "parent": "root"}
	return ""


# ------------------------------------------------------------ sampling
static func ease_curve(kind: String, u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	match kind:
		"linear":
			return u
		"in":
			return u * u
		"out":
			return 1.0 - (1.0 - u) * (1.0 - u)
		"hold":
			return 0.0 if u < 1.0 else 1.0
		_:
			return u * u * (3.0 - 2.0 * u)


func _value(k: Dictionary, pn: String) -> float:
	return float(k.get("pose", {}).get(pn, 0.0))


## Interpolated value of a pose channel at time t (no lag).
func channel(pn: String, t: float) -> float:
	if t <= float(keys[0].t):
		return _value(keys[0], pn)
	for i in range(keys.size() - 1):
		var t0 := float(keys[i].t)
		var t1 := float(keys[i + 1].t)
		if t <= t1:
			if t1 <= t0:
				return _value(keys[i + 1], pn)
			var u := ease_curve(String(keys[i].get("ease", "smooth")), (t - t0) / (t1 - t0))
			return lerpf(_value(keys[i], pn), _value(keys[i + 1], pn), u)
	return _value(keys[-1], pn)


## Angles for every part at time t, with follow-through: a lagged part reads
## its own channel earlier by lag * (depth - 1), so children trail parents.
func angles_at(t: float) -> Dictionary:
	var out := {}
	var names: Array = rig.parts.keys()
	for pn in props:
		names.append("prop:" + pn)
	for pn in names:
		var tt := t
		if lag > 0.0 and not String(pn).begins_with("prop:"):
			if lag_parts.is_empty() or lag_parts.has(pn):
				tt = t - lag * float(rig.parts[pn].depth - 1)
		out[pn] = channel(pn, tt)
	return out


func offset_at(t: float) -> Vector2:
	return Vector2(channel("__dx", t), channel("__dy", t))


func state_at(t: float) -> String:
	var s := ""
	for i in keys.size():
		if float(keys[i].t) <= t + 1e-9:
			s = key_state[i]
	return s


func order_at(t: float) -> Array:
	var s := state_at(t)
	return rig.order if s == "" else states[s].order


func frame_count() -> int:
	return int(round(duration * fps)) + 1
