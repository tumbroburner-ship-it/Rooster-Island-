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
var fin_screen_mat: ShaderMaterial = null
var fin_lights: Array = []
var fin_glows: Array = []
var fin_t0 := 0.0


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

	if typeof(d.get("finishing", null)) == TYPE_DICTIONARY:
		_setup_finishing(d["finishing"])


func _make_radial_tex(sz: int, power: float) -> ImageTexture:
	var img := Image.create(sz, sz, false, Image.FORMAT_RGBA8)
	var half := float(sz) * 0.5
	for y in sz:
		for x in sz:
			var dx := (float(x) + 0.5 - half) / half
			var dy := (float(y) + 0.5 - half) / half
			var dist := clampf(sqrt(dx * dx + dy * dy), 0.0, 1.0)
			var a := pow(1.0 - dist, power)
			img.set_pixel(x, y, Color(1.0, 1.0, 1.0, a))
	return ImageTexture.create_from_image(img)


func _setup_finishing(fin: Dictionary) -> void:
	fin_t0 = float(fin.get("t0", 0.0))

	# 1. WorldEnvironment color grade (Canvas mode for 2D)
	if bool(fin.get("grade_enabled", true)):
		var we := WorldEnvironment.new()
		var env := Environment.new()
		env.background_mode = Environment.BG_CANVAS
		env.adjustment_enabled = true
		env.adjustment_brightness = float(fin.get("brightness", 1.02))
		env.adjustment_contrast = float(fin.get("contrast", 1.08))
		env.adjustment_saturation = float(fin.get("saturation", 1.06))
		# Subtle warm 1D color correction ramp
		var grad := Gradient.new()
		grad.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
		grad.colors = PackedColorArray([
			Color(0.03, 0.015, 0.01),
			Color(0.51, 0.50, 0.48),
			Color(1.0, 0.98, 0.94),
		])
		var gtex := GradientTexture1D.new()
		gtex.gradient = grad
		env.adjustment_color_correction = gtex
		we.environment = env
		vp.add_child(we)

	# 2. CanvasModulate mood darkening
	if fin.has("ambient"):
		var cm := CanvasModulate.new()
		cm.color = Color(String(fin["ambient"]))
		vp.add_child(cm)

	# 3. Warm PointLight2D pools on performers
	var lights: Array = fin.get("lights", [])
	if lights.size() > 0:
		var ltex := _make_radial_tex(128, 1.8)
		for ld in lights:
			var pl := PointLight2D.new()
			pl.texture = ltex
			pl.position = Vector2(float(ld["x"]), float(ld["y"]))
			var rad := float(ld.get("radius", 260.0))
			pl.texture_scale = rad / 64.0
			pl.color = Color(String(ld.get("color", "#ffd49a")))
			pl.energy = float(ld.get("energy", 0.55))
			pl.blend_mode = Light2D.BLEND_MODE_ADD
			pl.set_meta("base_energy", pl.energy)
			pl.set_meta("phase", float(ld.get("phase", 0.0)))
			vp.add_child(pl)
			fin_lights.append(pl)

	# 4. Soft additive glow sprites on stage lights (gl_compatibility lacks HDR 2D bloom)
	var glows: Array = fin.get("glows", [])
	if glows.size() > 0:
		var gtex := _make_radial_tex(96, 2.4)
		var add_mat := CanvasItemMaterial.new()
		add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		add_mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
		for gd in glows:
			var sp := Sprite2D.new()
			sp.texture = gtex
			sp.material = add_mat
			sp.position = Vector2(float(gd["x"]), float(gd["y"]))
			var rad := float(gd.get("radius", 48.0))
			var sc := rad / 48.0
			sp.scale = Vector2(sc, sc)
			var col := Color(String(gd.get("color", "#ffcf86")))
			col.a = float(gd.get("alpha", 0.35))
			sp.modulate = col
			sp.z_as_relative = false
			sp.z_index = 250
			sp.set_meta("base_alpha", col.a)
			sp.set_meta("phase", float(gd.get("phase", 0.0)))
			vp.add_child(sp)
			fin_glows.append(sp)

	# 5. Subtle rim light shader on character sprites
	var rim_strength := float(fin.get("rim_strength", 0.0))
	if rim_strength > 0.0:
		var rim_shader := Shader.new()
		rim_shader.code = """
shader_type canvas_item;
uniform vec3 rim_color : source_color = vec3(1.0, 0.84, 0.56);
uniform float rim_strength = 0.28;
uniform vec2 rim_dir = vec2(-0.35, -1.0);
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (c.a > 0.35) {
		vec2 px = TEXTURE_PIXEL_SIZE * 2.5;
		float a1 = texture(TEXTURE, UV + rim_dir * px).a;
		float a2 = texture(TEXTURE, UV + rim_dir * px * 1.8).a;
		float edge = clamp(1.0 - min(a1, a2), 0.0, 1.0);
		c.rgb = mix(c.rgb, rim_color, edge * rim_strength);
	}
	COLOR = c;
}
"""
		var rim_col := Color(String(fin.get("rim_color", "#ffd68f")))
		for actor in actors:
			var mat := ShaderMaterial.new()
			mat.shader = rim_shader
			mat.set_shader_parameter("rim_color", Vector3(rim_col.r, rim_col.g, rim_col.b))
			mat.set_shader_parameter("rim_strength", rim_strength)
			for pn in actor.anim.rig.parts:
				actor.sprites[pn].material = mat

	# 6. Light vignette + subtle animated grain screen shader
	var vig := float(fin.get("vignette", 0.0))
	var grain := float(fin.get("grain", 0.0))
	if vig > 0.0 or grain > 0.0:
		var cl := CanvasLayer.new()
		cl.layer = 10
		vp.add_child(cl)
		var cr := ColorRect.new()
		cr.size = Vector2(shot.size)
		var sh := Shader.new()
		sh.code = """
shader_type canvas_item;
render_mode unshaded;
uniform float vignette_strength = 0.24;
uniform float grain_strength = 0.032;
uniform float u_time = 0.0;
float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}
void fragment() {
	vec2 d = (UV - vec2(0.5)) * vec2(1.42, 1.18);
	float v = smoothstep(0.38, 1.05, dot(d, d)) * vignette_strength;
	float n = hash12(floor(FRAGCOORD.xy) + vec2(floor(u_time * 24.0) * 17.3, floor(u_time * 24.0) * 9.7)) - 0.5;
	vec3 col = n > 0.0 ? vec3(1.0, 0.96, 0.90) : vec3(0.06, 0.03, 0.01);
	float ga = abs(n) * 2.0 * grain_strength;
	// combine dark vignette and subtle grain via alpha blend
	float a = clamp(v + ga, 0.0, 0.85);
	vec3 out_col = mix(vec3(0.04, 0.018, 0.008), col, ga / max(a, 0.0001));
	COLOR = vec4(out_col, a);
}
"""
		var sm := ShaderMaterial.new()
		sm.shader = sh
		sm.set_shader_parameter("vignette_strength", vig)
		sm.set_shader_parameter("grain_strength", grain)
		sm.set_shader_parameter("u_time", fin_t0)
		cr.material = sm
		cl.add_child(cr)
		fin_screen_mat = sm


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
	var tg := fin_t0 + t
	if fin_screen_mat != null:
		fin_screen_mat.set_shader_parameter("u_time", tg)
	for pl in fin_lights:
		var be := float(pl.get_meta("base_energy"))
		var ph := float(pl.get_meta("phase"))
		pl.energy = be * (1.0 + 0.06 * sin(tg * 1.4 + ph))
	for sp in fin_glows:
		var ba := float(sp.get_meta("base_alpha"))
		var ph := float(sp.get_meta("phase"))
		sp.modulate.a = ba * (1.0 + 0.10 * sin(tg * 2.1 + ph))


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
