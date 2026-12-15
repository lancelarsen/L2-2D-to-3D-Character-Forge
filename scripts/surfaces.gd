extends RefCounted
## First visible triangle of a static opaque assembly. Coordinates are pixel centers.
## Use the mesh's actual index order, with millimetres for miniature features.
var tree := TriangleMesh.new()
var surfaces := []
var owners := PackedInt32Array()
var tags: Dictionary

func build(instances: Array, part_tags: Dictionary) -> bool:
	tags = part_tags
	var faces := PackedVector3Array()
	for node: MeshInstance3D in instances:
		var mesh := node.mesh
		for s in mesh.get_surface_count():
			if mesh is ArrayMesh:
				if mesh.surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES:
					return false
			elif not mesh is PrimitiveMesh or mesh is PointMesh:
				return false
			var data := mesh.surface_get_arrays(s)
			var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
			var indices = data[Mesh.ARRAY_INDEX]
			var n: int = points.size() if indices == null else indices.size()
			if n == 0 or n % 3:
				return false
			var first := faces.size()
			var transform := node.global_transform
			faces.resize(first + n)
			for j in n:
				faces[first + j] = (transform * points[j if indices == null else indices[j]]) * 1000.
			for j in range(0, n, 3):
				owners.append(surfaces.size())
			surfaces.append({"node":str(node.name), "surface":mesh.surface_get_name(s) if mesh is ArrayMesh else "",
				"first":first, "data":data})
	return not faces.is_empty() and tree.create_from_faces(faces)

# Legacy classifiers for an older merged mesh. New studies can use node, surface or part.
func wizard_label(data: Array, indices, j: int, mode: String) -> String:
	if indices == null or data[Mesh.ARRAY_COLOR] == null or data[Mesh.ARRAY_TEX_UV] == null:
		return ""
	var i: int = indices[j]
	var tint: Color = data[Mesh.ARRAY_COLOR][i]
	var material: float = data[Mesh.ARRAY_TEX_UV][i].x
	if mode == "wizard_boot":
		if material > 2.05 and material < 3. and tint.r > tint.b:
			return "leather"
		if tint.b > tint.g and tint.r > tint.g and tint.b > tint.r * .85:
			return "violet"
		return ""
	if material < 3.75:
		return "hat"
	if material >= 8. or data[Mesh.ARRAY_TEX_UV2] == null:
		return ""
	tint = Color.TRANSPARENT
	var brush := 0.
	for k in 3:
		var v: int = indices[j+k]
		tint += data[Mesh.ARRAY_COLOR][v]
		brush = maxf(brush, data[Mesh.ARRAY_TEX_UV2][v].y)
	tint /= 3.
	if tint.b > tint.r + .015:
		return "iris"
	if brush > .001 or (tint.b >= tint.r*.74 and tint.g >= tint.r*.78):
		return "hair"
	return "skin"

func visible_label(camera: Camera3D, point: Vector2, mode: String) -> String:
	var hit := tree.intersect_segment(camera.project_position(point, camera.near)*1000.,
		camera.project_position(point, camera.far)*1000.)
	if hit.is_empty():
		return ""
	var surface: Dictionary = surfaces[owners[hit.face_index]]
	if mode == "node" or mode == "surface":
		return surface[mode]
	var j: int = hit.face_index*3 - surface.first
	var data: Array = surface.data
	var indices = data[Mesh.ARRAY_INDEX]
	if mode == "part":
		var uv: Vector2 = data[Mesh.ARRAY_TEX_UV][indices[j]]
		return tags.labels.get(str(floori(uv.x / float(tags.stride))), "")
	return wizard_label(data, indices, j, mode)

func sample(camera: Camera3D, spec: Dictionary, scale: int) -> Dictionary:
	var factor := 1. if spec.get("grid", "view") == "render" else float(scale)
	var box: Array = spec.box
	var origin := Vector2(box[0]+.5, box[1]+.5)
	var width := int(box[2])
	var height := int(box[3])
	var mode: String = spec.get("by", "node")
	if not spec.has("after"):
		var hits := 0
		for x in width:
			for y in height:
				if visible_label(camera, (origin + Vector2(x,y))*factor, mode) == spec.target:
					hits += 1
		return {"hits":hits}
	# Follow the edge independently on each scan line. Missing layers
	# invalidate that line even if every other column shows contact.
	var edge: String = spec.get("edge", "top")
	var vertical := edge == "top" or edge == "bottom"
	var across := Vector2.RIGHT if vertical else Vector2.DOWN
	var along := Vector2.DOWN if vertical else Vector2.RIGHT
	var length := height if vertical else width
	if edge == "bottom" or edge == "right":
		origin += along * (length-1)
		along = -along
	var gaps := []
	for i in (width if vertical else height):
		var p := origin + across*i
		var start := -1
		var gap := -1
		for k in length:
			var label := visible_label(camera, (p + along*k)*factor, mode)
			if start < 0:
				if label == spec.after:
					continue
				if k == 0:
					break
				start = k
			if label == spec.target:
				gap = k-start
				break
		gaps.append(gap)
	return {"gaps":gaps}
