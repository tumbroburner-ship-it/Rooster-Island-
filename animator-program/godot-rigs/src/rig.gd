extends RefCounted
## Rig loading, validation, placeholder art and hierarchy transforms.
##
## ANGLE CONVENTION (verified empirically against PIL):
## Pose angles are the values the existing renderers (render_rig_v2.py,
## rigbuild.py) hand to PIL Image.rotate(): degrees, POSITIVE =
## COUNTER-CLOCKWISE as viewed on screen. PIL rotate(+90) moves a mark
## below the pivot to the right of the pivot. Godot's Node2D rotation is
## clockwise-positive, so a Godot node gets rotation = -deg_to_rad(angle).
## (Zero's manifest note says "screen-clockwise-positive ... the renderer
## negates"; the renderer code does not negate, and the note is wrong.)

const OFFSET_KEYS := ["__dx", "__dy"]

var name := ""
var path := ""
var canvas := Vector2i(720, 720)
var root_pivot := Vector2.ZERO
var parts := {}          # name -> {parent, pivot: Vector2, bbox: Rect2, file, depth}
var order: Array = []    # rest_z_order_back_to_front
var overrides := {}      # layer_manifest.pose_overrides (may be prose)
var chains := {}         # name -> [self, parent, ..., top] excluding root
var textures := {}       # name -> Texture2D
var placeholder := false


static func fail(msg: String) -> Dictionary:
	return {"ok": false, "error": msg}


static func read_json(p: String) -> Dictionary:
	if not FileAccess.file_exists(p):
		return fail("file not found: " + p)
	var txt := FileAccess.get_file_as_string(p)
	var parsed = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		return fail("not a JSON object: " + p)
	return {"ok": true, "data": parsed}


## Load <dir>/<rig>.rig.v2.json (or a direct path to a .json file).
static func load_rig(rigs_dir: String, rig_name: String, use_placeholder: bool) -> Dictionary:
	var p := rig_name
	if not rig_name.ends_with(".json"):
		p = rigs_dir.path_join(rig_name + ".rig.v2.json")
	var r := read_json(p)
	if not r.ok:
		return r
	var rig = new()
	rig.path = p
	rig.name = p.get_file().trim_suffix(".rig.v2.json").trim_suffix(".json")
	rig.placeholder = use_placeholder
	var err: String = rig._build(r.data, p.get_base_dir())
	if err != "":
		return fail(rig.name + ": " + err)
	return {"ok": true, "rig": rig}


func _build(d: Dictionary, base_dir: String) -> String:
	if not d.has("parts") or typeof(d.parts) != TYPE_DICTIONARY or d.parts.is_empty():
		return "manifest has no parts"
	if d.has("master_canvas"):
		canvas = Vector2i(int(d.master_canvas[0]), int(d.master_canvas[1]))
	if d.has("root_pivot_master"):
		root_pivot = Vector2(d.root_pivot_master[0], d.root_pivot_master[1])
	if not d.has("layer_manifest") or typeof(d.layer_manifest) != TYPE_DICTIONARY:
		return "manifest has no layer_manifest"
	var lm: Dictionary = d.layer_manifest
	if not lm.has("rest_z_order_back_to_front"):
		return "layer_manifest has no rest_z_order_back_to_front"
	overrides = lm.get("pose_overrides", {})

	for pname in d.parts:
		var p: Dictionary = d.parts[pname]
		for k in ["parent", "pivot_master", "bbox_master", "file"]:
			if not p.has(k):
				return "part '%s' lacks '%s'" % [pname, k]
		var bb: Array = p.bbox_master
		parts[pname] = {
			"parent": String(p.parent),
			"pivot": Vector2(p.pivot_master[0], p.pivot_master[1]),
			"bbox": Rect2(bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]),
			"file": String(p.file),
			"depth": 0,
		}

	# parents and chains
	for pname in parts:
		var cur: String = pname
		var chain: Array = []
		var seen := {}
		while cur != "root":
			if not parts.has(cur):
				return "part '%s' has bad parent '%s'" % [pname, cur]
			if seen.has(cur):
				return "parent cycle at '%s'" % cur
			seen[cur] = true
			chain.append(cur)
			cur = parts[cur].parent
		chains[pname] = chain
		parts[pname].depth = chain.size()

	var err := check_order(lm.rest_z_order_back_to_front, [])
	if err != "":
		return "rest_z_order_back_to_front: " + err
	order = lm.rest_z_order_back_to_front.duplicate()

	# art
	for pname in parts:
		var f: String = parts[pname].file
		var fp := f if f.is_absolute_path() else base_dir.path_join(f)
		var img := Image.new()
		var loaded := FileAccess.file_exists(fp) and img.load(fp) == OK
		if loaded:
			img.convert(Image.FORMAT_RGBA8)
			var bb: Rect2 = parts[pname].bbox
			if img.get_width() != int(bb.size.x) or img.get_height() != int(bb.size.y):
				return "part '%s' image %s is %dx%d but bbox_master is %dx%d" % [pname, fp,
					img.get_width(), img.get_height(), int(bb.size.x), int(bb.size.y)]
		elif placeholder:
			img = make_placeholder(pname, parts[pname], self)
		else:
			return "missing art for part '%s': %s (use --placeholder to draw stand-ins)" % [pname, fp]
		textures[pname] = ImageTexture.create_from_image(img)
	return ""


## An order must list every part (plus the given extras) exactly once.
func check_order(o, extras: Array) -> String:
	if typeof(o) != TYPE_ARRAY:
		return "order is not a list"
	var want := {}
	for n in parts:
		want[n] = true
	for n in extras:
		want[n] = true
	var seen := {}
	for n in o:
		if not want.has(n):
			return "unknown entry '%s'" % n
		if seen.has(n):
			return "'%s' listed twice" % n
		seen[n] = true
	var missing := []
	for n in want:
		if not seen.has(n):
			missing.append(n)
	if not missing.is_empty():
		return "missing " + str(missing)
	return ""


## Transform of a part (master coords -> posed master coords), matching
## render_rig_v2: rotate about own pivot, then each ancestor's pivot.
## angles: {part: degrees}; lag: optional {part: seconds} sampling handled by caller.
func part_transform(pname: String, angles: Dictionary) -> Transform2D:
	var t := Transform2D.IDENTITY
	for anc in chains[pname]:
		var a := float(angles.get(anc, 0.0))
		if a != 0.0:
			t = rot_about(parts[anc].pivot, a) * t
	return t


## Prop attached to a part follows that part's full chain (as its child would).
func attached_transform(parent: String, angles: Dictionary) -> Transform2D:
	if parent == "root" or parent == "":
		return Transform2D.IDENTITY
	return part_transform(parent, angles)


static func rot_about(c: Vector2, deg: float) -> Transform2D:
	# positive deg = counter-clockwise as viewed (see header)
	return Transform2D(-deg_to_rad(deg), c) * Transform2D(0.0, -c)


# ---------------------------------------------------------------- placeholders
const INK := Color(0.15, 0.12, 0.09)

static func _role_color(n: String) -> Color:
	var base := n
	if base.begins_with("ph_"):
		base = base.substr(3)
	if base in ["torso", "body_upper", "body_lower"]:
		return Color(0.86, 0.70, 0.45)
	if base in ["head"]:
		return Color(0.95, 0.90, 0.78)
	if "arm" in base or base.begins_with("hand") or base.begins_with("wing") or base.begins_with("fin"):
		return Color(0.80, 0.55, 0.35) if base.ends_with("_R") else Color(0.70, 0.46, 0.30)
	if base.begins_with("thigh") or base.begins_with("shin") or base.begins_with("foot"):
		return Color(0.55, 0.45, 0.62) if base.ends_with("_R") else Color(0.47, 0.38, 0.55)
	if base in ["tail", "tail_fin", "crest", "comb", "pompadour", "horns"]:
		return Color(0.85, 0.35, 0.30)
	if base == "prop" or base.begins_with("prop"):
		return Color(0.85, 0.72, 0.25)
	if base in ["shirt", "tank", "top", "shorts", "muumuu", "wrap", "belt"]:
		return Color(0.35, 0.55, 0.70)
	return Color(0.45, 0.65, 0.50)


## Draws a stand-in for one part: a rounded shape filling its bbox, inked
## outline, a pivot dot, and (for real rig parts) the part's initial.
static func make_placeholder(pname: String, p: Dictionary, rig) -> Image:
	var bb: Rect2 = p.bbox
	var w := maxi(2, int(bb.size.x))
	var h := maxi(2, int(bb.size.y))
	var img := Image.create_empty(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var col := _role_color(pname)
	var piv: Vector2 = p.pivot - bb.position
	var limb: bool = ("arm" in pname or pname.begins_with("hand") or pname.begins_with("thigh")
		or pname.begins_with("shin") or pname.begins_with("wing") or pname.begins_with("tail"))
	# find the child joint (a child whose pivot lies near this part) to aim a capsule
	var tip := Vector2(w, h) * 0.5
	var best := -1.0
	if rig != null:
		for c in rig.parts:
			if rig.parts[c].parent == pname:
				var cp: Vector2 = rig.parts[c].pivot - bb.position
				if cp.distance_to(piv) > best:
					best = cp.distance_to(piv)
					tip = cp
	if best < 0.0:
		# aim away from the pivot toward the far side of the bbox
		tip = Vector2(w, h) - piv
	var r := 0.5 * minf(w, h) - 2.0
	r = maxf(r, 2.0)
	var inset := 2.0
	for y in h:
		for x in w:
			var q := Vector2(x + 0.5, y + 0.5)
			var d: float
			if limb and best > 4.0:
				d = _seg_dist(q, piv, tip) - r * 0.8
			else:
				# rounded rectangle / ellipse blend: ellipse inside bbox
				var c := Vector2(w, h) * 0.5
				var rr := Vector2(maxf(w * 0.5 - inset, 1.0), maxf(h * 0.5 - inset, 1.0))
				var e := Vector2((q.x - c.x) / rr.x, (q.y - c.y) / rr.y).length()
				d = (e - 1.0) * minf(rr.x, rr.y)
			if d <= 0.0:
				img.set_pixel(x, y, INK if d > -2.5 else col)
	# pivot marker
	for y in range(maxi(0, int(piv.y) - 3), mini(h, int(piv.y) + 4)):
		for x in range(maxi(0, int(piv.x) - 3), mini(w, int(piv.x) + 4)):
			if Vector2(x + 0.5, y + 0.5).distance_to(piv) <= 3.0 and img.get_pixel(x, y).a > 0.0:
				img.set_pixel(x, y, Color(0.1, 0.1, 0.1) if Vector2(x + 0.5, y + 0.5).distance_to(piv) > 1.6 else Color(1, 1, 1))
	return img


static func _seg_dist(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
	return (p - (a + ab * t)).length()
