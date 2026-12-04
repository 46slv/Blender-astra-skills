"""Editable GN box case; source-backed example, not yet executed in Blender.

Adds one object to the active target scene, measures its evaluated geometry,
changes a semantic control, and saves a copy under the runner's output directory.
Uses the skill's existing gn helpers. Dimensions are in Blender units.
"""


def run(bpy, scene, out, check):
    from gn import input_socket, set_input, socket

    check("target scene is active", bpy.context.scene == scene, True)
    source_path = bpy.data.filepath
    obj = bpy.data.objects.new("CodeMode Box", bpy.data.meshes.new("CodeMode Box Host"))
    scene.collection.objects.link(obj)
    group = bpy.data.node_groups.new("CodeMode Box Dimensions", "GeometryNodeTree")
    controls = {"Width": 1.25, "Depth": 0.5, "Height": 2.0}
    for name, value in controls.items():
        control = group.interface.new_socket(
            name=name, in_out="INPUT", socket_type="NodeSocketFloat"
        )
        control.default_value = value
        control.min_value = 0.001
    group.interface.new_socket(
        name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"
    )

    inputs = group.nodes.new("NodeGroupInput")
    size = group.nodes.new("ShaderNodeCombineXYZ")
    cube = group.nodes.new("GeometryNodeMeshCube")
    output = group.nodes.new("NodeGroupOutput")
    for name, axis in zip(controls, ("X", "Y", "Z")):
        group.links.new(socket(inputs.outputs, name=name), socket(size.inputs, name=axis))
        socket(cube.inputs, name="Vertices " + axis).default_value = 2
    group.links.new(socket(size.outputs, name="Vector"), socket(cube.inputs, name="Size"))
    group.links.new(socket(cube.outputs, name="Mesh"), socket(output.inputs, name="Geometry"))
    for index, node in enumerate((inputs, size, cube, output)):
        node.location = (index * 220, 0)

    modifier = obj.modifiers.new("Dimensions", "NODES")
    modifier.node_group = group
    for name, value in controls.items():
        check(name + " input readback", float(set_input(modifier, name, value)), value)

    def measured_dimensions():
        # Reacquire after every edit: graph updates invalidate evaluated references.
        depsgraph = bpy.context.evaluated_depsgraph_get()
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        try:
            check("evaluated mesh is nonempty", bool(mesh and len(mesh.vertices)), True)
            return [
                max(vertex.co[axis] for vertex in mesh.vertices)
                - min(vertex.co[axis] for vertex in mesh.vertices)
                for axis in range(3)
            ]
        finally:
            evaluated.to_mesh_clear()

    # Binary-exact sample values keep this equality-based example easy to inspect.
    # Use a documented tolerance for arbitrary floating-point production measures.
    check("initial evaluated dimensions", measured_dimensions(), [1.25, 0.5, 2.0])
    check("width control readback", float(set_input(modifier, "Width", 2.5)), 2.5)
    check("changed evaluated dimensions", measured_dimensions(), [2.5, 0.5, 2.0])
    check("editable modifier retained", modifier.node_group == group, True)
    check("semantic inputs retained", [input_socket(modifier, name).name for name in controls],
          list(controls))

    candidate = out / "candidate.blend"
    saved = bpy.ops.wm.save_as_mainfile(filepath=str(candidate), copy=True, check_existing=False)
    check("candidate saved", "FINISHED" in saved, True)
    check("source filepath preserved", bpy.data.filepath, source_path)
    return [candidate]
