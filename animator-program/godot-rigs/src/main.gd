extends SceneTree
## Command-line entry point.
##   godot --path . --script src/main.gd -- --anim FILE [--rigs DIR] --frames DIR [options]
##   godot --path . --script src/main.gd -- --check-rigs DIR [--placeholder]
##   godot --path . --script src/main.gd -- --anim FILE --validate
## Rendering needs a GL context: run under xvfb-run with --rendering-driver opengl3
## (render.sh does this).
##
## --anim accepts a single-rig animation (legacy) or a multi-character shot.

const Rig := preload("res://src/rig.gd")
const Shot := preload("res://src/shot.gd")

var opts := {}
var vp: SubViewport
var shot
var frames_dir := ""
var next_pose := 0     # next frame index to pose
var pending := -1      # frame index posed and drawn, waiting to be saved
var warm := 0
var nframes := 0
# per character: {stage, sprites, anim}
var actors: Array = []
var parallax: Array = []


func _arg_opts() -> Dictionary:
	var o := {}
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		var k: String = a[i]
		if k.begins_with("--"):
			var key := k.substr(2)
			if i + 1 < a.size() and not String(a[i + 1]).begins_with("--"):
				o[key] = a[i + 1]
				i += 1
			else:
				o[key] = true
		i += 1
	return o


func _die(msg: String) -> void:
	printerr("ERROR: " + msg)
	quit(2)


func _initialize() -> void:
	opts = _arg_opts()
	if opts.has("check-rigs"):
		_check_rigs(String(opts["check-rigs"]))
		return
	if not opts.has("anim"):
		_die("need --anim FILE (or --check-rigs DIR)")
		return
	var anim_path := String(opts.anim)
	var default_rigs := ProjectSettings.globalize_path("res://../studio/rigs")
	var rigs_dir := String(opts.get("rigs", default_rigs))
	var kit := String(opts.get("camera-kit", ""))
	var r := Shot.load_shot(anim_path, rigs_dir, opts.has("placeholder"), kit)
	if not r.ok:
		_die(r.error)
		return
	shot = r.shot
	if opts.has("validate"):
		var nparts := 0
		var nkeys := 0
		for ch in shot.characters:
			nparts += ch.anim.rig.parts.size()
			nkeys += ch.anim.keys.size()
		print("OK %s: %d character(s), %d parts, %d keys, %s s @ %s fps, %d frames" % [
			str(anim_path.get_file()), shot.characters.size(), nparts, nkeys,
			str(shot.duration), str(shot.fps), shot.frame_count()])
		quit(0)
		return
	if not opts.has("frames"):
		_die("need --frames DIR for PNG output")
		return
	frames_dir = String(opts.frames)
	DirAccess.make_dir_recursive_absolute(frames_dir)
	nframes = shot.frame_count()
	_setup_stage()


func _check_rigs(dir: String) -> void:
	var names := []
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".rig.v2.json"):
			names.append(f)
	names.sort()
	var bad := 0
	for f in names:
		var r := Rig.load_rig(dir, dir.path_join(f), opts.has("placeholder"))
		if r.ok:
			var rig = r.rig
			print("OK   %s: %d parts" % [f, rig.parts.size()])
		else:
			bad += 1
			print("FAIL %s: %s" % [f, r.error])
	print("%d rigs, %d failed" % [names.size(), bad])
	quit(0 if bad == 0 and names.size() > 0 else 1)


func _setup_stage() -> void:
	vp = SubViewport.new()
	vp.size = shot.size
	vp.transparent_bg = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)

	var d: Dictionary = shot.data
	var bg_col := String(opts.get("background-color", d.get("background_color", "")))
	if bg_col != "":
		var cr := ColorRect.new()
		cr.color = Color(bg_col)
		cr.size = Vector2(shot.size)
		cr.z_index = -4096
		vp.add_child(cr)
	var bg_path := String(opts.get("background", d.get("background", "")))
	if bg_path != "":
		if not bg_path.is_absolute_path():
			bg_path = shot.base_dir.path_join(bg_path)
		var img := Image.new()
		if not FileAccess.file_exists(bg_path) or img.load(bg_path) != OK:
			_die("cannot load background " + bg_path)
			return
		var bgs := Sprite2D.new()
		bgs.centered = false
		bgs.texture = ImageTexture.create_from_image(img)
		bgs.scale = Vector2(shot.size) / Vector2(img.get_size())
		bgs.z_index = -4095
		vp.add_child(bgs)
	var layers: Array = []
	if typeof(d.get("background_layers", [])) == TYPE_ARRAY:
		layers = d.get("background_layers", [])
	for li in layers.size():
		var layer: Dictionary = layers[li]
		var lp := String(layer.get("file", ""))
		if lp == "":
			continue
		if not lp.is_absolute_path():
			lp = shot.base_dir.path_join(lp)
		var limg := Image.new()
		if not FileAccess.file_exists(lp) or limg.load(lp) != OK:
			_die("cannot load background layer " + lp)
			return
		var ls := Sprite2D.new()
		ls.centered = false
		ls.texture = ImageTexture.create_from_image(limg)
		ls.scale = Vector2(shot.size) / Vector2(limg.get_size())
		ls.z_index = -4090 + li
		ls.set_meta("rate", float(layer.get("rate", 1.0)))
		vp.add_child(ls)
		parallax.append(ls)

	for ci in shot.characters.size():
		var ch: Dictionary = shot.characters[ci]
		var anim = ch.anim
		var stage := Node2D.new()
		var pl: Dictionary = ch.placement
		var sc := float(pl.get("scale", 1.0))
		var off: Array = pl.get("offset", [0, 0])
		var mirror := bool(pl.get("mirror", false))
		stage.scale = Vector2(-sc if mirror else sc, sc)
		stage.position = Vector2(float(off[0]) + (anim.rig.canvas.x * sc if mirror else 0.0), float(off[1]))
		vp.add_child(stage)

		var sprites := {}
		for pn in anim.rig.parts:
			var s := Sprite2D.new()
			s.centered = false
			s.texture = anim.rig.textures[pn]
			stage.add_child(s)
			sprites[pn] = s
		for pn in anim.props:
			var s := Sprite2D.new()
			s.centered = false
			s.texture = anim.props[pn].texture
			s.visible = false
			stage.add_child(s)
			sprites[pn] = s
		var tint := String(ch.get("tint", ""))
		if tint != "":
			var col := Color(tint)
			for s in sprites.values():
				s.modulate = col
		actors.append({"stage": stage, "sprites": sprites, "anim": anim, "zbase": ci * 256})

	# Stage pieces that sit in front of the performers: mic stands, drums, keys.
	var fronts: Array = []
	if typeof(d.get("foreground_layers", [])) == TYPE_ARRAY:
		fronts = d.get("foreground_layers", [])
	for fi in fronts.size():
		var front: Dictionary = fronts[fi]
		var fp := String(front.get("file", ""))
		if fp == "":
			continue
		if not fp.is_absolute_path():
			fp = shot.base_dir.path_join(fp)
		var fimg := Image.new()
		if not FileAccess.file_exists(fp) or fimg.load(fp) != OK:
			_die("cannot load foreground layer " + fp)
			return
		var fs := Sprite2D.new()
		fs.centered = false
		fs.texture = ImageTexture.create_from_image(fimg)
		fs.scale = Vector2(shot.size) / Vector2(fimg.get_size())
		fs.z_as_relative = false
		fs.z_index = 100 + fi
		vp.add_child(fs)


func _pose_actor(actor: Dictionary, t: float) -> void:
	var anim = actor.anim
	var sprites: Dictionary = actor.sprites
	var zbase: int = actor.zbase
	var angles: Dictionary = anim.angles_at(t)
	var shift := Transform2D(0.0, anim.offset_at(t))
	for pn in anim.rig.parts:
		var bb: Rect2 = anim.rig.parts[pn].bbox
		sprites[pn].transform = shift * anim.rig.part_transform(pn, angles) \
			* Transform2D(0.0, bb.position)
	var order: Array = anim.order_at(t)
	for pn in anim.props:
		sprites[pn].visible = pn in order
		if pn in order:
			var bb: Rect2 = anim.props[pn].bbox
			var tr: Transform2D = anim.rig.attached_transform(anim.props[pn].parent, angles)
			var own := float(angles.get("prop:" + pn, 0.0))
			if own != 0.0:
				tr = tr * Rig.rot_about(bb.get_center(), own)
			sprites[pn].transform = shift * tr * Transform2D(0.0, bb.position)
	for i in order.size():
		var s: Sprite2D = sprites[order[i]]
		s.z_as_relative = false
		s.z_index = zbase + i - 2048


func _pose_frame(t: float) -> void:
	var travel := 0.0
	if shot != null:
		var travel_px = shot.data.get("travel_px", 0.0)
		if travel_px != null:
			travel = float(travel_px) * (t / max(shot.duration, 0.001))
	for layer in parallax:
		layer.position.x = -travel * float(layer.get_meta("rate", 1.0))
	for actor in actors:
		_pose_actor(actor, t)


func _save(i: int) -> void:
	var img := vp.get_texture().get_image()
	var p := frames_dir.path_join("frame_%05d.png" % i)
	if img == null or img.save_png(p) != OK:
		_die("could not save " + p + " (is there a GL context? use xvfb + opengl3)")


func _process(_dt: float) -> bool:
	if shot == null or vp == null:
		return false
	if warm < 2:
		warm += 1
		_pose_frame(0.0)
		return false
	if pending >= 0:
		_save(pending)
		pending = -1
		if next_pose >= nframes:
			print("rendered %d frames (%dx%d) to %s" % [nframes, shot.size.x, shot.size.y, frames_dir])
			quit(0)
			return false
	_pose_frame(float(next_pose) / shot.fps)
	pending = next_pose
	next_pose += 1
	return false
