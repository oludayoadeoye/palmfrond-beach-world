import bpy, math, random
from mathutils import Vector

random.seed(24)
# Reset to a clean authored scene.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.meshes, bpy.data.cameras, bpy.data.lights):
    for datablock in list(datablocks):
        if datablock.users == 0:
            datablocks.remove(datablock)

def material(name, color, roughness=0.72, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = roughness
    p.inputs['Metallic'].default_value = metallic
    return m

sand = material('Sand | warm ivory', (0.78,0.61,0.39), .92)
sand_hi = material('Sand | sunlit', (0.92,0.76,0.53), .9)
wood = material('Weathered teak', (0.28,0.13,0.065), .68)
wood_light = material('Sun-washed timber', (0.56,0.32,0.15), .72)
wood_dark = material('Deep timber', (0.12,0.065,0.035), .8)
thatch = material('Palm thatch', (0.42,0.29,0.12), .95)
leaf_a = material('Palm leaf | deep green', (0.075,0.24,0.105), .82)
leaf_b = material('Palm leaf | sun green', (0.16,0.36,0.13), .8)
leaf_c = material('Palm leaf | fresh tips', (0.29,0.47,0.17), .82)
water = material('Lagoon | turquoise', (0.025,0.32,0.36), .22, .08)
foam = material('Sea foam', (0.72,0.91,0.83), .38)
coconut_green = material('Coconut | green husk', (0.27,0.35,0.12), .78)
coconut_brown = material('Coconut | mature husk', (0.31,0.17,0.075), .9)
cream = material('Canvas | warm cream', (0.94,0.83,0.62), .85)
coral = material('Coral accent', (0.9,0.28,0.16), .58)
stone = material('Beach stone', (0.34,0.32,0.26), .95)
white = material('Sign lettering', (0.98,0.91,0.74), .6)

def cube(name, loc, scale, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new('Soft worn edges','BEVEL'); mod.width=bevel; mod.segments=2
        o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return o

def uv(name, loc, scale, mat, seg=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    if mat: o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=True
    return o

def cyl(name, a, b, r1, r2, mat, vertices=12):
    mid=(Vector(a)+Vector(b))/2
    d=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=d.length, location=mid)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
    if mat: o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=True
    return o

def curve(name, points, bevel, mat, resolution=2):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.resolution_u=resolution
    c.bevel_depth=bevel; c.bevel_resolution=2
    s=c.splines.new('POLY'); s.points.add(len(points)-1)
    for p,co in zip(s.points,points): p.co=(*co,1)
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o)
    if mat: c.materials.append(mat)
    return o

def mesh_obj(name, verts, faces, mat, smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o

def text_obj(body, name, loc, size, mat, rotation=(math.pi/2,0,0), align='CENTER'):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.align_x=align; cu.extrude=.003; cu.bevel_depth=.001
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); ob.location=loc; ob.rotation_euler=rotation
    cu.materials.append(mat)
    return ob

# Sand and lagoon base.
cube('Endless beach sand',(0,1,-.28),(30,24,.5),sand,.12)
cube('Lagoon water',(0,-10,-.43),(30,9,.22),water,.08)
# Subtle layered surf bands with a soft irregular shoreline.
for j in range(3):
    y=-4.15-j*.34
    pts=[]
    for i in range(41):
        x=-14+i*.7
        yy=y + .13*math.sin(x*.48+j*.7)+.05*math.sin(x*1.25+j)
        pts.append((x,yy,-.25+j*.012))
    curve('Foam ribbon %02d'%j,pts,.035 if j==0 else .022,foam)
# Low shallow wave crests.
for i in range(9):
    x=-12+i*3.0
    y=-6.1-random.random()*4
    pts=[(x+k*.22,y+.07*math.sin(k*.7+i),-.29) for k in range(12)]
    curve('Lagoon ripple %02d'%i,pts,.018,foam)

# Timber shop deck and plank detailing.
cube('Store raised deck',(0,2.7,.06),(5.4,4.0,.22),wood,.09)
for x in [-2.35,-1.55,-.75,.05,.85,1.65,2.35]:
    cube('Deck plank seam',(x,2.7,.178),(.025,3.75,.012),wood_dark,0)
# Front steps.
for i in range(3):
    cube('Deck step %d'%i,(0,.42-i*.34,-.03-i*.035),(1.8,.4,.12),wood_light,.035)

# Store structure: open-front timber kiosk.
for x in [-2.25,2.25]:
    for y in [1.05,4.45]:
        cube('Store support post',(x,y,1.62),(.18,.18,2.9),wood_light,.035)
        cube('Post foot',(x,y,.34),(.26,.26,.18),wood_dark,.025)
# Back wall with horizontal boards.
for z in [0.72,1.03,1.34,1.65,1.96,2.27]:
    cube('Back wall timber',(0,4.42,z),(4.42,.12,.27),wood,.025)
# Half-height side rails.
for x in [-2.18,2.18]:
    for z in [.72,1.05,1.38]:
        cube('Side wall slat',(x,2.72,z),(.12,3.15,.22),wood_light,.025)
# Front service counter.
cube('Shop counter',(0,1.16,1.12),(4.15,.55,.95),wood_light,.06)
cube('Counter top',(0,1.12,1.63),(4.35,.72,.13),wood_dark,.035)
cube('Counter front inset',(0,.875,1.12),(3.75,.025,.55),wood,.025)
# Counter shelves and fruit display.
cube('Rear shelf',(0,3.98,1.8),(3.5,.28,.12),wood_light,.025)
for x in [-1.45,-.5,.5,1.45]:
    cube('Shelf bracket',(x,3.93,1.55),(.08,.12,.42),wood_dark,.015)
# Roof gable, timber ridge and thatch base.
cyl('Roof ridge beam',(-2.8,2.75,4.15),(2.8,2.75,4.15),.12,.12,wood_dark,10)
for x in [-2.65,2.65]:
    cyl('Gable tie beam',(x,1.0,3.08),(x,2.75,4.08),.09,.09,wood_light,8)
    cyl('Gable tie beam',(x,2.75,4.08),(x,4.5,3.08),.09,.09,wood_light,8)
# Roof surfaces.
verts=[(-2.85,.78,3.05),(2.85,.78,3.05),(2.85,2.75,4.12),(-2.85,2.75,4.12),
       (-2.85,2.75,4.12),(2.85,2.75,4.12),(2.85,4.72,3.05),(-2.85,4.72,3.05)]
mesh_obj('Thatched roof substrate',verts,[(0,1,2,3),(4,5,6,7)],thatch)
# Palm-frond roof thatch: repeated narrow leaf bundles on both slopes.
for side in [-1,1]:
    for row in range(8):
        t=(row+.25)/8
        y=2.75+side*(.18+t*1.82)
        z=4.10-t*1.02
        for col in range(17):
            x=-2.7+col*.337
            end=(x+random.uniform(-.06,.06), y+side*.22, z-.20-random.random()*.06)
            start=(x,y,z+.08)
            curve('Roof palm-thatch strand',[start,((x+end[0])/2,y+side*.12,z-.05),end],.026,leaf_a if (row+col)%3 else leaf_b)
# Fascia and decorative roof edge.
cube('Front roof fascia',(0,.77,3.02),(5.8,.16,.18),wood_dark,.025)
cube('Rear roof fascia',(0,4.73,3.02),(5.8,.16,.18),wood_dark,.025)

# Sign board and lettering facing the beach.
cube('Store signboard',(0,.64,2.72),(3.55,.14,.62),wood_dark,.055)
text_obj('PALMFROND STORE','Store sign',(0,.548,2.66),.34,white)
text_obj('FRESH COCONUTS  •  COLD DRINKS','Store sub-sign',(0,.545,2.42),.105,cream)

# Palm tree builder with curved segmented trunk and individual leaflets.
def palm_tree(cx,cy,height,spread,seed):
    random.seed(seed)
    n=9
    for i in range(n):
        t=i/n; z=.22+height*t
        x=cx+.34*math.sin(t*1.25)
        y=cy+.12*math.sin(t*1.8)
        r=.27*(1-t)+.11
        cyl('Palm trunk segment',(x,y,z),(cx+.34*math.sin((t+1/n)*1.25),cy+.12*math.sin((t+1/n)*1.8),.22+height*(t+1/n)),r,r*.94,wood_light,10)
    crown=(cx+.34*math.sin(1.25),cy+.12*math.sin(1.8),.22+height)
    for f in range(9):
        ang=2*math.pi*f/9+random.uniform(-.12,.12)
        length=spread*random.uniform(.86,1.12)
        dx,dy=math.cos(ang),math.sin(ang)
        side=(-dy,dx)
        spine=[]
        for k in range(9):
            t=k/8
            spine.append((crown[0]+dx*length*t,crown[1]+dy*length*t,crown[2]+.32*math.sin(math.pi*t)-.85*t))
        curve('Palm frond rachis',spine,.025,leaf_b)
        verts=[]; faces=[]
        for k in range(2,8):
            t=k/9
            px=crown[0]+dx*length*t; py=crown[1]+dy*length*t
            pz=crown[2]+.32*math.sin(math.pi*t)-.85*t
            leaf_len=length*(.20*(1-t)+.065)
            for sign in [-1,1]:
                ex=px+side[0]*leaf_len*sign+dx*.05
                ey=py+side[1]*leaf_len*sign+dy*.05
                ez=pz-.16
                idx=len(verts); verts.extend([(px,py,pz),(ex,ey,ez),(px+dx*.08,py+dy*.08,pz-.11)])
                faces.append((idx,idx+1,idx+2))
        mesh_obj('Palm leaflet fan',verts,faces,leaf_a if f%2 else leaf_c)
    uv('Palm crown heart',crown,(.26,.26,.22),leaf_b,12,8)

palm_tree(-7.3,3.2,5.6,3.2,3)
palm_tree(7.5,2.0,6.0,3.5,8)
palm_tree(-8.6,-1.7,4.8,2.8,13)

# Coconuts: fresh green display on counter and a few on the sand.
for i,(x,y,z) in enumerate([(-1.35,1.0,1.93),(-.95,1.0,1.96),(-.55,1.02,1.93),(-1.12,1.0,2.25),(-.72,1.02,2.28),(.95,1.0,1.93),(1.35,1.02,1.95)]):
    o=uv('Fresh coconut %02d'%i,(x,y,z),(.23,.2,.29),coconut_green,16,12)
    o.rotation_euler[1]=random.uniform(-.3,.3)
    uv('Coconut stem',(x,y,z+.26),(.055,.055,.06),wood_dark,8,6)
for i in range(3):
    uv('Fallen coconut',(5.6+i*.38,-1.5+i*.12,.02),(.25,.22,.29),coconut_brown,14,10)

# Coconut display crate and chilled drinks.
cube('Coconut crate',(-1.65,2.0,.52),(.75,.72,.62),wood_light,.04)
for i in range(3):
    cube('Crate slat',(-1.65,1.62,.45+i*.16),(.72,.04,.055),wood_dark,.012)
for i in range(4):
    uv('Spare coconut',(-1.88+(i%2)*.34,1.95+(i//2)*.24,.94),(.17,.16,.2),coconut_brown,12,8)

# Beach umbrella and loungers.
cyl('Umbrella pole',(5.0,-.2,0),(5.0,-.2,2.7),.055,.055,wood_dark,10)
uv('Umbrella canopy',(5.0,-.2,2.65),(1.35,1.35,.28),coral,24,12)
for i in range(8):
    a=2*math.pi*i/8
    cyl('Umbrella rib',(5,-.2,2.67),(5+1.22*math.cos(a),-.2+1.22*math.sin(a),2.52),.018,.01,cream,6)
for x in [3.7,6.2]:
    cube('Sun lounger frame',(x,-1.25,.25),(.78,1.85,.16),wood_light,.06)
    cube('Lounger canvas',(x,-1.25,.36),(.7,1.65,.07),cream,.035)
    cube('Lounger headrest',(x,-.55,.55),(.72,.48,.12),coral,.04)

# Beach path and a few planted tufts / rocks.
for i in range(8):
    y=-1.1-i*.62
    cube('Boardwalk plank',(0,y,.02),(1.6,.5,.1),wood_light,.025)
for i in range(16):
    x=random.uniform(-13,13); y=random.uniform(-3.2,7.0)
    if abs(x)<3.2 and y>0 and y<5.2: continue
    if random.random()<.55:
        uv('Rounded beach stone',(x,y,.0),(.18+random.random()*.16,.13,.09),stone,10,6)
    else:
        for k in range(3):
            a=random.uniform(-.5,.5)
            curve('Beach grass blade',[(x,y,.0),(x+.18*math.cos(a),y+.14*math.sin(a),.28+random.random()*.12)],.018,leaf_a)

# A small driftwood log near the high-tide line.
cyl('Driftwood',(-5.4,-3.3,.08),(-3.7,-3.0,.12),.12,.09,wood_light,10)

# Lighting and camera: warm late-afternoon sun, soft sky fill, and gentle rim.
world=bpy.data.worlds.new('Golden beach sky') if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.46,0.62,0.72,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
bpy.ops.object.light_add(type='SUN', location=(-8,-10,12))
sun=bpy.context.object; sun.name='Golden-hour sun'; sun.rotation_euler=(math.radians(28),math.radians(-24),math.radians(-32)); sun.data.energy=2.2; sun.data.angle=math.radians(18)
bpy.ops.object.light_add(type='AREA', location=(1,-8,10))
fill=bpy.context.object; fill.name='Soft ocean fill'; fill.data.energy=1250; fill.data.shape='DISK'; fill.data.size=9; fill.rotation_euler=(math.radians(22),0,math.radians(12))
bpy.ops.object.camera_add(location=(16,-21,17))
cam=bpy.context.object; cam.name='Beach hero camera'
target=Vector((0,.7,1.25)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'; cam.data.ortho_scale=25.5; cam.data.lens=50
scene=bpy.context.scene; scene.camera=cam
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1600; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath='/home/champion/Projects/palmfrond-beach-world/blender/beach-hero.png'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.film_transparent=False
# Select nothing for a clean opening state.
bpy.ops.object.select_all(action='DESELECT')
print('Beach scene built:',len(bpy.context.scene.objects),'objects')
