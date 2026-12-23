extends SceneTree
## Render the calibrated views and a full turn of one imported static Godot 4 asset.
## godot --path PROJECT --xr-mode off --fixed-fps 60 --script FULL_PATH/capture.gd -- FULL_OUTPUT_DIR

var studio := SubViewport.new()
var camera := Camera3D.new()
var instances: Array[MeshInstance3D] = []
var original_materials: Array[Material] = []
var clay := StandardMaterial3D.new()
var out_dir: String
var vertices := 0
var triangles := 0
var draft_info := {}

func _initialize() -> void:
	run.call_deferred()

func fail(reason: String) -> void:
	printerr(reason)
	quit(1)

func track_resource(path: String, files: Dictionary) -> void:
	if path.is_empty() or files.has(path) or not FileAccess.file_exists(path):
		return
	files[path] = FileAccess.get_sha256(path)
	# Godot can omit script bases and shader includes from get_dependencies.
	# Track literal local dependencies too. Dynamic loads still need a host check.
	var ext := path.get_extension()
	if ext in ["gd", "gdshader", "gdshaderinc"]:
		var pattern := RegEx.new()
		var prefix := "(?m)^[ \\t]*(?:extends\\s+|(?:[^#\\n]*?\\bpreload\\s*\\(\\s*))" if ext == "gd" else "(?m)^[ \\t]*#include\\s+"
		pattern.compile(prefix + "[\"']([^\"'\\n]+)[\"']")
		for match_ in pattern.search_all(FileAccess.get_file_as_string(path)):
			var child: String = match_.get_string(1)
			if child.is_relative_path():
				child = path.get_base_dir().path_join(child).simplify_path()
			if child.begins_with("res://") and not ".." in child.split("/"):
				track_resource(child, files)
	for dependency in ResourceLoader.get_dependencies(path):
		var child := dependency.get_slice("::", 0)
		if child.begins_with("uid://"):
			var uid := ResourceUID.text_to_id(child)
			child = ResourceUID.get_id_path(uid) if ResourceUID.has_id(uid) else dependency.rsplit("::", true, 1)[-1]
		if child.begins_with("res://"):
			track_resource(child, files)

func vec(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])

func add_light(angles: Vector3, tint: Color, power: float) -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = angles
	sun.light_color = tint
	sun.light_energy = power
	camera.add_child(sun)

func setup() -> void:
	studio.own_world_3d = true
	studio.transparent_bg = true
	studio.msaa_3d = Viewport.MSAA_4X
	studio.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(studio)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("e7e3f6")
	env.ambient_light_energy = 0.44
	camera.environment = env
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	studio.add_child(camera)
	add_light(Vector3(-29, 32, 0), Color("ffe4c7"), 1.11)
	add_light(Vector3(-35, -135, 0), Color("cdd9ff"), 1.2)
	add_light(Vector3(-12, -52, 0), Color("ecdbf4"), 0.35)
	clay.albedo_color = Color("a7a4a2")
	clay.roughness = 0.88

func matching_geometry(a: Mesh, b: Mesh) -> bool:
	if a.get_surface_count() != b.get_surface_count():
		return false
	for i in a.get_surface_count():
		var first := a.surface_get_arrays(i)
		var second := b.surface_get_arrays(i)
		for channel in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_INDEX]:
			if first[channel] != second[channel]:
				return false
	return true

func preview_mesh(path: String, prior: String) -> Mesh:
	# Only for trusted sculpt scripts whose bake(0) skips visibility rays.
	var script := ResourceLoader.load(path) as GDScript
	if not script or not script.can_instantiate():
		return null
	var start := Time.get_ticks_msec()
	var figure = script.new()
	if not figure.has_method("sculpt") or not figure.has_method("bake"):
		return null
	figure.sculpt()
	var mesh := figure.bake(0) as Mesh
	if not mesh:
		return null
	draft_info = {"sculpt": path, "script_sha": FileAccess.get_sha256(path),
		"rays": 0, "build_ms": Time.get_ticks_msec() - start}
	if not prior.is_empty() and ResourceLoader.exists(prior):
		var old := ResourceLoader.load(prior) as Mesh
		if old:
			draft_info["positions_and_indices_equal"] = matching_geometry(mesh, old)
	print("Unshaded preview ", draft_info)
	return mesh

func part_report(tags: Dictionary) -> Dictionary:
	# Hash triangle positions per owner, independent of global vertex numbering.
	var parts := {}
	for id in tags.labels:
		parts[id] = PackedVector3Array()
	for model in instances:
		var mesh := model.mesh
		for surface in mesh.get_surface_count():
			var arrays := mesh.surface_get_arrays(surface)
			if arrays[Mesh.ARRAY_TEX_UV] == null or arrays[Mesh.ARRAY_INDEX] == null:
				return {}
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			if indices.size() % 3 or uv.size() != points.size():
				return {}
			for face in range(0,indices.size(),3):
				var tag := str(floori(uv[indices[face]].x / float(tags.stride)))
				if not parts.has(tag):
					printerr("Unknown region ", tag)
					return {}
				for j in 3:
					var i := indices[face + j]
					if tag != str(floori(uv[i].x / float(tags.stride))):
						printerr("Mixed triangle ownership at index ", face)
						return {}
					parts[tag].append(model.global_transform * points[i])
	var result := {}
	for id in parts:
		var positions: PackedVector3Array = parts[id]
		if positions.is_empty():
			printerr("Missing region ", tags.labels[id])
			return {}
		var digest := HashingContext.new()
		digest.start(HashingContext.HASH_SHA256)
		digest.update(positions.to_byte_array())
		result[tags.labels[id]] = {"tag": id, "triangles": int(positions.size()/3),
			"geometry_sha": digest.finish().hex_encode()}
	return result

func attach(rig: Dictionary, draft: String) -> bool:
	var asset: Resource
	if draft.is_empty():
		asset = ResourceLoader.load(rig.asset)
	else:
		asset = preview_mesh(draft, rig.asset)
	var root3d: Node3D
	if asset is Mesh:
		var part := MeshInstance3D.new()
		part.mesh = asset
		root3d = part
	elif asset is PackedScene:
		root3d = asset.instantiate() as Node3D
	if not root3d:
		return false
	root3d.process_mode = Node.PROCESS_MODE_DISABLED
	for node in root3d.find_children("*", "Light3D", true, false):
		node.visible = false
	studio.add_child(root3d)
	camera.make_current()
	var paint: Material
	if not rig.material.is_empty():
		paint = ResourceLoader.load(rig.material) as Material
		if not paint:
			return false
	var nodes := root3d.find_children("*", "MeshInstance3D", true, false)
	if root3d is MeshInstance3D:
		nodes.push_front(root3d)
	for node in nodes:
		var part := node as MeshInstance3D
		if not part.mesh or not part.is_visible_in_tree():
			continue
		if paint:
			part.material_override = paint
		instances.append(part)
		original_materials.append(part.material_override)
		# Count the stored base geometry, including repeated instances.
		for i in part.mesh.get_surface_count():
			var arrays := part.mesh.surface_get_arrays(i)
			if arrays.size() and arrays[Mesh.ARRAY_VERTEX] != null:
				vertices += arrays[Mesh.ARRAY_VERTEX].size()
		triangles += int(part.mesh.get_faces().size() / 3)
	return not instances.is_empty() and vertices > 0 and triangles > 0

func set_view(view: Dictionary, factor: int) -> void:
	studio.size = Vector2i(int(view.size[0]), int(view.size[1])) * factor
	var axes: Array = view.basis
	camera.transform = Transform3D(Basis(vec(axes[0]), vec(axes[1]), vec(axes[2])), vec(view.eye))
	if view.has("height"):
		camera.set_orthogonal(view.height, view.near, view.far)
	else:
		camera.set_perspective(view.fov, view.near, view.far)

func save_view(path: String, spin := false) -> String:
	await process_frame
	await RenderingServer.frame_post_draw
	var pixels := studio.get_texture().get_image()
	if not pixels or pixels.get_size() != studio.size:
		return ""
	var bounds := pixels.get_used_rect()
	if not bounds.has_area():
		return ""
	if spin and not Rect2i(Vector2i.ONE, studio.size - 2 * Vector2i.ONE).encloses(bounds):
		printerr("Clipped spin frame ", path)
		return ""
	var result := pixels.save_webp(path, true, 0.9) if spin else pixels.save_png(path)
	if result != OK:
		return ""
	return FileAccess.get_sha256(path)

func spin_views(rig: Dictionary) -> Dictionary:
	var folder := out_dir.path_join("spin")
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		return {}
	var axis := vec(rig.spin.axis).normalized()
	var axes: Array = rig.cameras[rig.spin.start].basis
	var front := Basis(vec(axes[0]), vec(axes[1]), vec(axes[2]))
	var bounds := instances[0].global_transform * instances[0].get_aabb()
	for i in instances.size():
		instances[i].material_override = original_materials[i]
		bounds = bounds.merge(instances[i].global_transform * instances[i].get_aabb())
	var center := bounds.get_center() if rig.spin.pivot == null else vec(rig.spin.pivot)
	# Bound each vertex's complete circle once. Keep framing constant even for
	# off-center accessories and a pitched camera.
	var pitch := absf(front.z.dot(axis))
	var upright := front.z.cross(axis).length()
	var radius := 0.0
	var half_height := 0.0
	var depth := 0.0
	for part in instances:
		for surface in part.mesh.get_surface_count():
			var points: PackedVector3Array = part.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
			for point in points:
				var offset: Vector3 = part.global_transform * point - center
				var elevation := offset.dot(axis)
				var reach := (offset - elevation * axis).length()
				radius = maxf(radius, reach)
				half_height = maxf(half_height, absf(elevation) * upright + reach * pitch)
				depth = maxf(depth, offset.length())
	if depth <= 0.0:
		return {}
	# Preserve all angles on the first working sculpt of a new asset.
	var count := 180 if draft_info.is_empty() or out_dir.get_file() == "baseline" else 36
	var pixels := 1280 if draft_info.is_empty() else 720
	var aspect := clampf(radius / maxf(half_height, depth * 0.01), 0.55, 1.8)
	studio.size = Vector2i(roundi(pixels * minf(1, aspect)), roundi(pixels / maxf(1, aspect)))
	var span := 2.12 * maxf(half_height, radius * studio.size.y / studio.size.x)
	camera.set_orthogonal(span, depth, 5.0 * depth)
	var frames := []
	for i in count:
		var turn := Basis(axis, -TAU * i / count) * front
		camera.transform = Transform3D(turn, center + turn.z * (3.0 * depth))
		var digest: String = await save_view(folder.path_join("%03d.webp" % i), true)
		if digest.is_empty():
			return {}
		frames.append(digest)
	print("Spin ", count, " views at ", studio.size)
	return {"frames": frames, "size": [studio.size.x, studio.size.y],
		"pivot": [center.x, center.y, center.z], "height": span, "start": rig.spin.start,
		"axis": rig.spin.axis, "step": 360.0 / count}

# Reuse the saved camera basis. Render opaque skin IDs with geometry in front
# still writing depth. The original materials stay on the imported asset.
func skin_views(rig: Dictionary, audit: Dictionary) -> Dictionary:
	var options: Dictionary = rig.get("skin", {})
	if options.has("absent"):
		return {"absent": options.absent}
	var pattern := RegEx.new()
	if pattern.compile(options.get("pattern", "(?i)(skin|complexion|flesh|(^|[ ._-])(face|hand|foot|ear|scalp)([ ._-]|$))")) != OK:
		return {}
	var surfaces := []
	var selected := 0
	for i in instances.size():
		var part := instances[i]
		for j in part.mesh.get_surface_count():
			var mat := part.get_active_material(j)
			var title := "%s %s %s" % [part.name, part.mesh.resource_name, mat.resource_name if mat else ""]
			var skin := pattern.search(title) != null
			if skin:
				selected += 1
			surfaces.append({"node": part, "surface": j, "skin": skin, "paint": mat,
				"saved": part.get_surface_override_material(j)})
	if selected == 0:
		if options.get("required", false):
			printerr("Specify skin.pattern for the visible surfaces, or explain skin.absent.")
			return {}
		return {"detected": false}
	var folder := out_dir.path_join("skin")
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		return {}
	for s in surfaces:
		if s.skin and not s.paint is BaseMaterial3D:
			printerr("Skin needs a BaseMaterial3D or registered unlit passes from the custom shader.")
			return {}
		s.raw = s.paint
		if s.paint is BaseMaterial3D:
			s.raw = s.paint.duplicate()
			s.raw.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			s.raw.emission_enabled = false
			s.raw.next_pass = null
		s.mask = StandardMaterial3D.new()
		s.mask.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		s.mask.albedo_color = Color.WHITE if s.skin else Color.BLACK
		if s.paint is BaseMaterial3D:
			s.mask.cull_mode = s.paint.cull_mode
		s.clay = clay
	var axis := vec(rig.spin.axis).normalized()
	var axes: Array = rig.cameras[rig.spin.start].basis
	var front := Basis(vec(axes[0]), vec(axes[1]), vec(axes[2]))
	var center := vec(audit.spin.pivot)
	var distance := 3.0 * camera.near
	studio.size = Vector2i(768, 768)
	camera.set_orthogonal(2.12 * camera.near, camera.near, camera.far)
	var frames := []
	for pitch in [0, -35, 35]:
		for yaw in range(0, 360, 15 if pitch == 0 else 90):
			var turn := Basis(axis, -deg_to_rad(yaw)) * front * Basis(Vector3.RIGHT, -deg_to_rad(pitch))
			camera.transform = Transform3D(turn, center + turn.z * distance)
			var frame := {"yaw": yaw, "pitch": pitch}
			for mode in ["paint", "raw", "clay", "mask"]:
				for s in surfaces:
					s.node.material_override = null
					s.node.set_surface_override_material(s.surface, s[mode])
				var name := "%03d-%s.png" % [frames.size(), mode]
				var hash_: String = await save_view(folder.path_join(name))
				if hash_.is_empty():
					return {}
				frame[mode] = [name, hash_]
			frames.append(frame)
	for s in surfaces:
		s.node.set_surface_override_material(s.surface, s.saved)
	for i in instances.size():
		instances[i].material_override = original_materials[i]
	return {"asset_sha": draft_info.get("script_sha", audit.get("asset_sha", "")), "frames": frames}

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 1 or args.size() > 2 or not args[0].is_absolute_path() or DisplayServer.get_name() == "headless":
		fail("Use a graphical renderer and pass the absolute fit output folder and optional sculpt path after --")
		return
	var draft := args[1] if args.size() == 2 else ""
	out_dir = args[0]
	var file := out_dir.path_join("rig.json")
	var rig = JSON.parse_string(FileAccess.get_file_as_string(file))
	if not rig is Dictionary or not rig.has("spin") or not rig.has("asset") or (draft.is_empty() and not rig.asset.begins_with("res://")):
		fail("Fit the study with an asset path first.")
		return
	if not draft.is_empty() and (not draft.begins_with("res://") or not draft.ends_with(".gd")):
		fail("Pass a local sculpt resource path for the draft.")
		return
	setup()
	if not attach(rig, draft):
		fail("Expected an imported triangle mesh or a static 3D scene and a valid optional material.")
		return
	var audit := {"asset": rig.asset, "draft": draft_info,
		"project_version": ProjectSettings.get_setting("application/config/version", ""),
		"material": rig.material, "rig_sha": FileAccess.get_sha256(file),
		"engine": Engine.get_version_info().string, "vertices": vertices, "triangles": triangles,
		"instances": instances.size(), "files": {}, "resources": {}}
	track_resource(rig.asset if draft.is_empty() else draft, audit.resources)
	track_resource(rig.material, audit.resources)
	if FileAccess.file_exists(rig.asset):
		audit["asset_sha"] = FileAccess.get_sha256(rig.asset)
	if not rig.material.is_empty():
		audit["material_sha"] = FileAccess.get_sha256(rig.material)
	if not rig.get("uv_x_tags", {}).is_empty():
		audit["parts"] = part_report(rig.uv_x_tags)
		if audit.parts.is_empty():
			fail("Expected an indexed mesh with every specified part and a single UV tag per triangle.")
			return
		print("Checked part ownership: ",audit.parts.keys())
	var sampler
	for id in rig.cameras:
		if not id.is_valid_filename() or id.contains(".."):
			fail("Invalid view ID")
			return
		set_view(rig.cameras[id], int(rig.render_scale))
		var checks: Dictionary = rig.cameras[id].get("surface_checks", {})
		if not checks.is_empty():
			if not sampler:
				var path := get_script().resource_path.get_base_dir().path_join("surfaces.gd") as String
				sampler = load(path).new()
				if not sampler.build(instances, rig.uv_x_tags):
					fail("Surface checks require static triangle meshes.")
					return
				audit["surfaces"] = {}
			audit.surfaces[id] = {}
			for name in checks:
				audit.surfaces[id][name] = sampler.sample(camera, checks[name], int(rig.render_scale))
		for mode in ["paint", "clay"]:
			for i in instances.size():
				instances[i].material_override = clay if mode == "clay" else original_materials[i]
			var digest: String = await save_view(out_dir.path_join(id + "-" + mode + ".png"))
			if digest.is_empty():
				fail("Missing, empty or unsaved render for " + id + " " + mode)
				return
			audit.files[id + "-" + mode + ".png"] = digest
		print(id, " ", studio.size)
	audit["spin"] = await spin_views(rig)
	if audit.spin.is_empty():
		fail("Unable to capture a complete turn. Check the spin pivot, geometry and output folder.")
		return
	audit["skin"] = await skin_views(rig, audit)
	if audit.skin.is_empty():
		fail("Skin capture incomplete. Check the selected surfaces and camera.")
		return
	var report := FileAccess.open(out_dir.path_join("capture.json"), FileAccess.WRITE)
	if not report:
		fail("Cannot save capture record")
		return
	report.store_string(JSON.stringify(audit, "  ") + "\n")
	report.close()
	print(vertices, " vertices, ", triangles, " triangles, ", instances.size(), " mesh instances")
	quit(0)
