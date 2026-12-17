import bpy
from mathutils import Vector
# Apply mesh scales so runtime dimensions are explicit.
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type=='MESH':
        o.select_set(True)
bpy.context.view_layer.objects.active=next((o for o in bpy.data.objects if o.type=='MESH'),None)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
# Parent each palm's trunk, crown, fronds and coconuts to a pivot at its base.
bases=[('PalmTree_Left',(-7.3,3.2,0.22)),('PalmTree_Right',(7.5,2.0,0.22)),('PalmTree_Shore',(-8.6,-1.7,0.22))]
empties=[]
for name,loc in bases:
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=loc; e.empty_display_type='SPHERE'; e.empty_display_size=.18
    empties.append((e,Vector(loc)))
prefixes=('Continuous palm trunk','Palm frond midrib','Broad palm leaflets','Palm crown heart','Hanging coconut')
for o in list(bpy.data.objects):
    if o.type!='MESH' or not o.name.startswith(prefixes): continue
    corners=[o.matrix_world @ Vector(c) for c in o.bound_box]
    center=sum(corners,Vector())/8
    e,pivot=min(empties,key=lambda item:(center.x-item[1].x)**2+(center.y-item[1].y)**2)
    before=o.matrix_world.copy()
    o.parent=e
    o.matrix_parent_inverse=e.matrix_world.inverted()
    # Preserve world transform exactly while allowing the parent to sway.
    o.matrix_world=before
print('Applied mesh scales and grouped palm trees:',[(e.name,sum(1 for o in bpy.data.objects if o.parent==e)) for e,_ in empties])
