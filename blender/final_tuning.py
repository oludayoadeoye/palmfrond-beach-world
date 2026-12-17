import bpy, math
from mathutils import Vector
sand=bpy.data.objects['Endless beach sand']
sand.dimensions=(30,12,.5); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); sand.location.y=1
water=bpy.data.objects['Lagoon water']
water.dimensions=(30,18,.22); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); water.location.y=-13
# Richer dry palm-thatch tone, with visible layered texture.
thatch=bpy.data.materials['Palm thatch']
thatch.diffuse_color=(.36,.24,.105,1)
thatch.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.36,.24,.105,1)
roof=bpy.data.objects['Thatched roof substrate']
roof.data.materials.clear(); roof.data.materials.append(thatch)
# Make the thatch ribs read clearly as overlapping frond bundles.
for o in bpy.data.objects:
    if o.name.startswith('Layered palm thatch'):
        o.data.materials.clear(); o.data.materials.append(thatch)
# Give the beach a clear shallow-water-to-lagoon transition.
sh=bpy.data.objects.get('Shallow turquoise shelf')
sh.location.y=-5.25
sh.dimensions=(30,2.5,.12); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
cam=bpy.data.objects['Beach hero camera']
cam.location=(14,-19,14.5)
target=Vector((0,0,1.2)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=23.5
# A few clear coconut shells on the counter front for an obvious product read.
for i,x in enumerate([-1.9,-1.5,1.55,1.95]):
    bpy.ops.mesh.primitive_torus_add(major_radius=.115,minor_radius=.025,major_segments=16,minor_segments=6,location=(x,.80,1.78))
    o=bpy.context.object; o.name='Coconut serving rim'; o.data.materials.append(bpy.data.materials['Coconut | mature husk'])
print('Adjusted shoreline and roof material for stronger beach/store read.')
