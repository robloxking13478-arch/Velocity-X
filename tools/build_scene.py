import bpy, math, os
from mathutils import Vector

# Velocity X procedural showcase scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def material(name, color, metallic=0.0, roughness=0.4):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metallic
    p.inputs["Roughness"].default_value=roughness
    return m

red=material("VX Racing Red",(0.72,0.012,0.025),0.72,0.23)
dark=material("Carbon Graphite",(0.018,0.025,0.035),0.45,0.3)
glass=material("Smoked Glass",(0.018,0.075,0.105),0.55,0.16)
rubber=material("Performance Rubber",(0.009,0.011,0.014),0.05,0.82)
rim=material("Forged Alloy",(0.42,0.48,0.55),0.85,0.2)
white=material("Track White",(0.9,0.92,0.96),0.1,0.4)
blue=material("Neon Cyan",(0.015,0.55,0.95),0.45,0.2)

def cube(name, loc, scale, mat, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new("Precision bevel","BEVEL"); mod.width=bevel; mod.segments=3
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

def cyl(name, loc, radius, depth, mat, rot=(math.pi/2,0,0), vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object;o.name=name
    if mat:o.data.materials.append(mat)
    bevel=o.modifiers.new("Machined edges","BEVEL");bevel.width=0.025;bevel.segments=2
    o.modifiers.new("Wheel normals","WEIGHTED_NORMAL")
    return o

# Track: broad asphalt loop with a start/finish straight
cube("Circuit asphalt",(0,0,-0.22),(18,42,0.35),dark,0.25)
cube("Start finish stripe",(0,-15,-0.025),(17,0.28,0.035),white,0.01)
for x in [-8.2,8.2]:
    cube("Track boundary",(x,0,0.02),(0.18,41,0.12),blue,0.04)
for y in range(-18,20,4):
    cube("Lane dash",(0,y,0.0),(0.12,1.8,0.025),white,0.01)
# pit-side details
for x in [-10,10]:
    cube("Pit barrier",(x,0,0.25),(0.55,40,0.7),red,0.12)

# Player car root, forward is -Y
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,-10,0.2))
car=bpy.context.object;car.name="PLAYER_CAR"
def parent(o):
    o.parent=car
    o.matrix_parent_inverse=car.matrix_world.inverted()
body=cube("VX body",(0,0,0.28),(2.05,4.25,0.72),red,0.28);parent(body)
hood=cube("Sculpted bonnet",(0,-1.45,0.62),(1.92,1.15,0.22),red,0.12);parent(hood)
roof=cube("Panoramic roof",(0,0.15,1.0),(1.55,1.75,0.62),dark,0.22);parent(roof)
wind=cube("Front windshield",(0,-0.72,1.02),(1.48,0.08,0.48),glass,0.035);wind.rotation_euler[0]=math.radians(-22);parent(wind)
rear=cube("Rear glass",(0,1.02,1.02),(1.42,0.08,0.4),glass,0.035);rear.rotation_euler[0]=math.radians(22);parent(rear)
for x in [-0.78,0.78]:
    for y in [-1.35,1.35]:
        w=cyl("Sport tire",(x,y,0.0),0.48,0.32,rubber);parent(w)
        r=cyl("Alloy wheel",(x,y-0.01,0.0),0.29,0.34,rim);parent(r)
for x in [-0.72,0.72]:
    lamp=cube("LED headlight",(x,-2.12,0.43),(0.42,0.06,0.16),white,0.06);parent(lamp)
    tail=cube("Tail light",(x,2.12,0.42),(0.42,0.06,0.15),red,0.04);parent(tail)
spoiler=cube("Rear aero wing",(0,1.92,1.12),(2.0,0.22,0.12),dark,0.04);parent(spoiler)

# lighting and camera for the exported scene
world=bpy.context.scene.world
world.color=(0.035,0.045,0.065)
bpy.ops.object.light_add(type='AREA', location=(0,-5,14))
light=bpy.context.object;light.name="Studio softbox";light.data.energy=2200;light.data.shape='DISK';light.data.size=12
bpy.ops.object.camera_add(location=(0,-23,17))
cam=bpy.context.object;cam.name="Showcase camera"
direction=Vector((0,-1,0))-cam.location;cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
cam.data.lens=42;bpy.context.scene.camera=cam

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath=os.path.abspath("public/assets/velocity-x-preview.png")
bpy.ops.render.render(write_still=True)

# Export scene GLB. Keep camera/lights out of the game asset.
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
    if o.type not in {'CAMERA','LIGHT'}:
        o.select_set(True)
bpy.context.view_layer.objects.active=car
bpy.ops.export_scene.gltf(filepath=os.path.abspath("public/assets/velocity-x-scene.glb"),export_format='GLB',use_selection=True)
print("Velocity X scene exported.")
