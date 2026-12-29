extends SceneTree
## Automated tests. Run: godot --headless --path . --script tests/run_tests.gd
## Writes scratch files under tests/_work (ignored by git).

const Rig := preload("res://src/rig.gd")
const Anim := preload("res://src/anim.gd")
const Shot := preload("res://src/shot.gd")

var passed := 0
var failed := 0
var work := ProjectSettings.globalize_path("res://tests/_work")
var rigs_dir := ProjectSettings.globalize_path("res://../studio/rigs")


func check(cond: bool, label: String) -> void:
	if cond:
		passed += 1
	else:
		failed += 1
		print("FAIL: " + label)


func near(a: Vector2, b: Vector2, eps := 0.01) -> bool:
	return a.distance_to(b) <= eps


## Reference geometry: render_rig_v2.global_point (PIL convention).
func ref_point(rig, pose: Dictionary, part: String, p: Vector2) -> Vector2:
	var x := p.x
	var y := p.y
	for anc in rig.chains[part]:
		var a := float(pose.get(anc, 0.0))
		if a == 0.0:
			continue
		var c: Vector2 = rig.parts[anc].pivot
		var th := deg_to_rad(a)
		var dx := x - c.x
		var dy := y - c.y
		x = c.x + dx * cos(th) + dy * sin(th)
		y = c.y - dx * sin(th) + dy * cos(th)
	return Vector2(x, y)


func write_json(path: String, d) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(d, " "))
	f.close()


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(work)
	test_all_rigs_load()
	test_rotation_sign()
	test_hierarchy_matches_reference()
	test_layer_order()
	test_failures()
	test_animation()
	test_shot()
	print("TESTS: %d passed, %d failed" % [passed, failed])
	quit(0 if failed == 0 else 1)


func test_all_rigs_load() -> void:
	var n := 0
	for f in DirAccess.get_files_at(rigs_dir):
		if not f.ends_with(".rig.v2.json"):
			continue
		n += 1
		var r := Rig.load_rig(rigs_dir, f.trim_suffix(".rig.v2.json"), true)
		check(r.ok, "load " + f + ("" if r.ok else ": " + r.error))
		if r.ok:
			var rig = r.rig
			check(rig.order.size() == rig.parts.size(), f + " order covers parts")
			for pn in rig.parts:
				check(rig.textures[pn].get_width() == int(rig.parts[pn].bbox.size.x), f + " tex width " + pn)
	check(n == 30, "found 30 manifests, got %d" % n)
	var r2 := Rig.load_rig(rigs_dir, "iau", false)
	check(r2.ok, "iau loads with real part art" + ("" if r2.ok else ": " + r2.error))
	# missing art is still an error: load the iau manifest from a folder with no parts
	var missing_dir := work.path_join("no-art")
	DirAccess.make_dir_recursive_absolute(missing_dir)
	var iau_txt := FileAccess.get_file_as_string(rigs_dir.path_join("iau.rig.v2.json"))
	var mf := FileAccess.open(missing_dir.path_join("iau.rig.v2.json"), FileAccess.WRITE)
	mf.store_string(iau_txt)
	mf.close()
	var r3 := Rig.load_rig(missing_dir, "iau", false)
	check(not r3.ok and "missing art" in r3.error, "missing art is an error without --placeholder")


func test_rotation_sign() -> void:
	# A point straight below the pivot, rotated by +90, must land to the RIGHT
	# (counter-clockwise as viewed), as PIL rotate(+90) does.
	var t: Transform2D = Rig.rot_about(Vector2(100, 100), 90.0)
	var q := t * Vector2(100, 150)
	check(near(q, Vector2(150, 100)), "positive angle is counter-clockwise as viewed, got %s" % q)
	var node := Node2D.new()
	node.rotation = -deg_to_rad(90.0)
	check(near(node.transform.basis_xform(Vector2(0, 50)) + Vector2(100, 100), Vector2(150, 100)),
		"Godot node rotation is clockwise-positive, so negate")
	node.free()


func test_hierarchy_matches_reference() -> void:
	for rn in ["zero", "iau", "charley", "ronrico"]:
		var rig = Rig.load_rig(rigs_dir, rn, true).rig
		var pose := {}
		var i := 0
		for pn in rig.parts:
			pose[pn] = [-35.0, 20.0, 47.0, -12.0][i % 4]
			i += 1
		for pn in rig.parts:
			var tr: Transform2D = rig.part_transform(pn, pose)
			for p in [rig.parts[pn].pivot, rig.parts[pn].bbox.position,
					rig.parts[pn].bbox.end, Vector2(0, 0)]:
				check(near(tr * p, ref_point(rig, pose, pn, p)), "%s/%s point %s" % [rn, pn, p])
	# explicit chain: rotating the parent carries the child; the child's own
	# rotation happens first, about its own pivot.
	var rig = Rig.load_rig(rigs_dir, "iau", true).rig
	var ep: Vector2 = rig.parts.forearm_R.pivot
	var hp: Vector2 = rig.parts.hand_R.pivot
	var only_parent: Transform2D = rig.part_transform("hand_R", {"forearm_R": 90.0})
	check(near(only_parent * hp, ep + Vector2(hp.y - ep.y, -(hp.x - ep.x))),
		"parent rotation moves child pivot around the parent pivot (CCW)")
	var both: Transform2D = rig.part_transform("hand_R", {"forearm_R": 90.0, "hand_R": 30.0})
	var expect := ref_point(rig, {"forearm_R": 90.0, "hand_R": 30.0}, "hand_R", hp + Vector2(0, 20))
	check(near(both * (hp + Vector2(0, 20)), expect), "child then parent composition")
	check(near(both * hp, only_parent * hp), "child rotation leaves its own pivot fixed")
	# a part's pivot is unaffected by its own rotation but its children are not
	var ua: Transform2D = rig.part_transform("upperarm_R", {"upperarm_R": 40.0})
	check(near(ua * rig.parts.upperarm_R.pivot, rig.parts.upperarm_R.pivot), "own pivot fixed")


func test_layer_order() -> void:
	for f in DirAccess.get_files_at(rigs_dir):
		if not f.ends_with(".rig.v2.json"):
			continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(rigs_dir.path_join(f)))
		var rig = Rig.load_rig(rigs_dir, f.trim_suffix(".rig.v2.json"), true).rig
		check(rig.order == d.layer_manifest.rest_z_order_back_to_front, f + " uses manifest order")
	# order independent of z ties: manifest order is kept verbatim even if z disagrees
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(rigs_dir.path_join("iau.rig.v2.json")))
	var o: Array = d.layer_manifest.rest_z_order_back_to_front
	check(o.find("necklace") < o.find("head"), "iau necklace declared below head (post-audit kit order)")


func _mutated_rig(mutate: Callable) -> String:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(rigs_dir.path_join("iau.rig.v2.json")))
	mutate.call(d)
	var dir := work.path_join("rigs")
	DirAccess.make_dir_recursive_absolute(dir)
	var p := dir.path_join("mut.rig.v2.json")
	write_json(p, d)
	return p


func test_failures() -> void:
	var p := _mutated_rig(func(d): d.parts.hand_R.parent = "elbow_R")
	var r := Rig.load_rig("", p, true)
	check(not r.ok and "bad parent" in r.error, "bad parent fails: " + str(r.get("error")))
	p = _mutated_rig(func(d): d.parts.hand_R.parent = "forearm_R"; d.parts.forearm_R.parent = "hand_R")
	r = Rig.load_rig("", p, true)
	check(not r.ok and "cycle" in r.error, "parent cycle fails: " + str(r.get("error")))
	p = _mutated_rig(func(d): d.layer_manifest.rest_z_order_back_to_front.remove_at(0))
	r = Rig.load_rig("", p, true)
	check(not r.ok and "missing" in r.error, "incomplete order fails: " + str(r.get("error")))
	p = _mutated_rig(func(d): d.layer_manifest.rest_z_order_back_to_front[0] = d.layer_manifest.rest_z_order_back_to_front[1])
	r = Rig.load_rig("", p, true)
	check(not r.ok and "twice" in r.error, "duplicate in order fails: " + str(r.get("error")))
	p = _mutated_rig(func(d): d.parts.erase("tail"))
	r = Rig.load_rig("", p, true)
	check(not r.ok, "order naming a removed part fails: " + str(r.get("error")))


func _anim(d: Dictionary, fname: String) -> Dictionary:
	var p := work.path_join(fname)
	write_json(p, d)
	return Anim.load_anim(p, rigs_dir, true)


func test_animation() -> void:
	var r := _anim({"rig": "iau", "fps": 10, "keys": [
		{"t": 0, "pose": {}},
		{"t": 1, "pose": {"forearm_R": 100, "__dy": 10}},
		{"t": 2, "pose": {}, "ease": "linear"}]}, "a.json")
	check(r.ok, "basic anim loads: " + str(r.get("error")))
	if r.ok:
		var a = r.anim
		check(absf(a.channel("forearm_R", 0.5) - 50.0) < 1e-4, "smooth ease midpoint is halfway")
		check(a.channel("forearm_R", 0.25) < 25.0, "slow in: first quarter below linear")
		check(a.channel("forearm_R", 0.75) > 75.0, "slow out: third quarter above linear")
		check(absf(a.channel("__dy", 0.5) - 5.0) < 1e-4, "__dy interpolates")
		check(a.frame_count() == 21, "frame count includes both ends")
		check(a.order_at(0.3) == a.rig.order, "rest order used by default")
	r = _anim({"rig": "iau", "keys": [{"t": 0, "pose": {"wing_Q": 3}}]}, "bad.json")
	check(not r.ok and "unknown pose part" in r.error, "unknown pose part fails: " + str(r.get("error")))

	# follow-through: child lags parent
	r = _anim({"rig": "iau", "follow_through": {"lag": 0.2}, "keys": [
		{"t": 0, "pose": {}}, {"t": 1, "pose": {"upperarm_R": 40, "forearm_R": 40}, "ease": "linear"},
		{"t": 2, "pose": {"upperarm_R": 40, "forearm_R": 40}}]}, "lag.json")
	check(r.ok, "lag anim loads: " + str(r.get("error")))
	if r.ok:
		var a = r.anim
		var ang: Dictionary = a.angles_at(1.0)
		check(absf(ang.upperarm_R - 40.0 * 0.896) < 1e-3, "upper arm (child of torso) lags by one lag: %s" % ang.upperarm_R)
		check(ang.forearm_R < ang.upperarm_R, "forearm lags upper arm")
		check(ang.hand_R <= ang.forearm_R, "hand lags forearm")

	# prose override referenced by a key must fail loudly
	r = _anim({"rig": "zero", "keys": [{"t": 0, "name": "T1-01 grip", "pose": {}}]}, "prose.json")
	check(not r.ok and "not machine-readable" in r.error, "prose override refused: " + str(r.get("error")))
	r = _anim({"rig": "harmony", "keys": [{"t": 0, "layers": "uncross_R", "pose": {}}]}, "prose2.json")
	check(not r.ok and "not machine-readable" in r.error, "prose override via layers refused")
	r = _anim({"rig": "zero", "keys": [{"t": 0, "pose": {}}]}, "noprose.json")
	check(r.ok, "unreferenced prose override is fine")

	# machine-readable override with a prop inserted after a named part, parented
	var grip_order := ["tail", "thigh_L", "shin_L", "foot_L", "torso", "upperarm_L", "upperarm_R",
		"thigh_R", "shin_R", "foot_R", "shirt", "necklace", "forearm_R", "forearm_L",
		"page", "hand_R", "hand_L", "crest", "head", "beak"]
	r = _anim({"rig": "zero", "layer_states": {"T1-01 grip": {"order": grip_order,
		"props": [{"name": "page", "parent": "hand_R", "bbox_master": [230, 420, 470, 640]}]}},
		"keys": [{"t": 0, "pose": {}}, {"t": 1, "layers": "T1-01 grip", "pose": {"forearm_R": 90}}]}, "grip.json")
	check(r.ok, "machine-readable grip state loads: " + str(r.get("error")))
	if r.ok:
		var a = r.anim
		check(a.order_at(0.5) == a.rig.order, "rest before the override key")
		check(a.order_at(1.0) == grip_order, "override order from its key on")
		check(a.props.page.parent == "hand_R", "prop parent recorded")
	r = _anim({"rig": "zero", "layer_states": {"g": {"props": [{"name": "page", "after": "forearm_L",
		"bbox_master": [230, 420, 470, 640]}]}}, "keys": [{"t": 0, "layers": "g"}]}, "after.json")
	check(r.ok, "prop inserted after named part: " + str(r.get("error")))
	if r.ok:
		var o: Array = r.anim.order_at(0)
		check(o.find("page") == o.find("forearm_L") + 1 and o.size() == 20, "page sits right after forearm_L")
	var short := grip_order.duplicate()
	short.erase("beak")
	r = _anim({"rig": "zero", "layer_states": {"g": {"order": short, "props": [{"name": "page",
		"bbox_master": [0, 0, 10, 10]}]}}, "keys": [{"t": 0, "layers": "g"}]}, "short.json")
	check(not r.ok and "missing" in r.error, "override order missing a part fails: " + str(r.get("error")))
	r = _anim({"rig": "zero", "layer_states": {"g": {"props": [{"name": "page", "after": "forearm_L",
		"parent": "paw", "bbox_master": [0, 0, 10, 10]}]}}, "keys": [{"t": 0, "layers": "g"}]}, "bp.json")
	check(not r.ok and "bad parent" in r.error, "prop bad parent fails: " + str(r.get("error")))


func _shot(d: Dictionary, fname: String) -> Dictionary:
	var p := work.path_join(fname)
	write_json(p, d)
	return Shot.load_shot(p, rigs_dir, true)


func test_shot() -> void:
	# legacy single-rig files still load as a one-character shot
	var r := _shot({"rig": "iau", "fps": 10, "keys": [{"t": 0, "pose": {}}]}, "legacy.json")
	check(r.ok, "legacy single-rig shot loads: " + str(r.get("error")))
	if r.ok:
		check(r.shot.characters.size() == 1, "legacy shot has one character")
		check(r.shot.characters[0].anim.rig.order == r.shot.characters[0].anim.order_at(0),
			"legacy shot keeps manifest draw order")

	r = _shot({
		"fps": 12, "duration": 1.0, "framing": "two-shot", "placeholder": true,
		"characters": [
			{"id": "dig", "rig": "dig", "slot": "left",
				"keys": [{"t": 0, "pose": {}}, {"t": 1, "pose": {"forearm_R": 40}}]},
			{"id": "iau", "rig": "iau", "slot": "right",
				"keys": [{"t": 0, "pose": {}}, {"t": 1, "pose": {"head": 8}}]}
		]
	}, "two.json")
	check(r.ok, "two-character two-shot loads: " + str(r.get("error")))
	if r.ok:
		var s = r.shot
		check(s.characters.size() == 2, "two characters on stage")
		check(s.size == Vector2i(1280, 720), "two-shot framing sets 1280x720")
		check(s.frame_count() == 13, "shot frame count includes both ends")
		var left: Dictionary = s.characters[0].placement
		var right: Dictionary = s.characters[1].placement
		check(float(left.offset[0]) < float(right.offset[0]), "left slot is left of right slot")
		check(s.characters[0].anim.rig.order == s.characters[0].anim.order_at(0.5),
			"dig keeps its own layer manifest order")
		check(s.characters[1].anim.rig.order == s.characters[1].anim.order_at(0.5),
			"iau keeps its own layer manifest order")
		check(s.characters[0].anim.rig.order != s.characters[1].anim.rig.order,
			"the two rigs have distinct rest orders")

	r = _shot({
		"fps": 12, "framing": "two-shot",
		"characters": [{"id": "dig", "rig": "dig", "slot": "left", "keys": [{"t": 0, "pose": {}}]}]
	}, "slot-ok.json")
	check(r.ok, "one character may use a two-shot slot: " + str(r.get("error")))

	r = _shot({
		"fps": 12, "framing": "no-such-lens",
		"characters": [{"id": "dig", "rig": "dig", "slot": "left", "keys": [{"t": 0}]}]
	}, "bad-framing.json")
	check(not r.ok and "unknown framing" in r.error, "unknown framing fails: " + str(r.get("error")))

	r = _shot({
		"fps": 12, "framing": "two-shot",
		"characters": [{"id": "dig", "rig": "dig", "slot": "balcony", "keys": [{"t": 0}]}]
	}, "bad-slot.json")
	check(not r.ok and "no slot" in r.error, "unknown slot fails: " + str(r.get("error")))

	r = _shot({
		"fps": 12,
		"characters": [{"id": "dig", "rig": "dig", "slot": "left", "keys": [{"t": 0}]}]
	}, "slot-no-framing.json")
	check(not r.ok and "no framing" in r.error, "slot without framing fails: " + str(r.get("error")))

	r = _shot({
		"fps": 12, "duration": 1.0, "size": [1280, 720],
		"characters": [
			{"id": "a", "rig": "dig", "placement": {"scale": 0.5, "offset": [10, 20]},
				"keys": [{"t": 0, "pose": {}}]},
			{"id": "a", "rig": "iau", "keys": [{"t": 0, "pose": {}}]}
		]
	}, "dup.json")
	check(not r.ok and "duplicate" in r.error, "duplicate character id fails: " + str(r.get("error")))
