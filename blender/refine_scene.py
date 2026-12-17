import bpy, math, random
from mathutils import Vector
random.seed(31)
def mat(name):
    return bpy.data.materials[name]
def remove_named(prefixes):
    for o in list(bpy.data.objects):
        if any(o.name.startswith(p) for p in prefixes):
            bpy.data.objects.remove(o, do_unlink=True)
# Replace segmented trunks and thin palm leaflets with continuous trunks and broad blades.
remove_named(['Palm trunk segment','Palm frond rachis','Palm leaflet fan','Palm crown heart'])
leaf_a=mat('Palm leaf | deep green'); leaf_b=mat('Palm leaf | sun green'); leaf_c=mat('Palm leaf | fresh tips')
wood_light=mat('Sun-washed timber')
def make_mesh(name, verts, faces, material, smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(material); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return ob
def make_curve(name, pts, bevel, material):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=bevel; c.bevel_resolution=2
    s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,co in zip(s.points,pts): p.co=(*co,1)
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); c.materials.append(material); return o
def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=1,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    return o
def palm(cx,cy,height,spread,seed):
    random.seed(seed); crown=(cx+.34*math.sin(1.25),cy+.12*math.sin(1.8),.22+height)
    # Continuous gently curved tapering trunk.
    verts=[]; faces=[]; rings=12; sides=14
    for j in range(rings+1):
        t=j/rings; z=.22+height*t
        px=cx+.34*math.sin(t*1.25); py=cy+.12*math.sin(t*1.8)
        radius=.27*(1-t)+.105
        for k in range(sides):
            a=2*math.pi*k/sides
            verts.append((px+radius*math.cos(a),py+radius*math.sin(a),z))
    for j in range(rings):
        for k in range(sides):
            a=j*sides+k; b=j*sides+(k+1)%sides
            faces.append((a,b,b+sides,a+sides))
    make_mesh('Continuous palm trunk',verts,faces,wood_light,True)
    # Twelve radial fronds, with broad, individually separated leaflets.
    for f in range(10):
        ang=2*math.pi*f/10+random.uniform(-.1,.1)
        length=spread*random.uniform(.9,1.12); dx,dy=math.cos(ang),math.sin(ang); sx,sy=-dy,dx
        spine=[]
        for k in range(11):
            t=k/10
            spine.append((crown[0]+dx*length*t,crown[1]+dy*length*t,crown[2]+.35*math.sin(math.pi*t)-.9*t))
        make_curve('Palm frond midrib',spine,.035,leaf_b)
        verts=[]; faces=[]
        for k in range(2,10):
            t=k/11
            px=crown[0]+dx*length*t; py=crown[1]+dy*length*t
            pz=crown[2]+.35*math.sin(math.pi*t)-.9*t
            blade=length*(.23*(1-t)+.075)
            for sign in (-1,1):
                bx=px; by=py; bz=pz
                ex=px+sx*blade*sign+dx*.08; ey=py+sy*blade*sign+dy*.08; ez=pz-.20
                wx=dx*.20; wy=dy*.20
                idx=len(verts)
                verts.extend([(bx,by,bz),(ex,ey,ez),(ex+wx,ey+wy,ez-.025),(px+dx*.20,py+dy*.20,pz-.14)])
                faces.append((idx,idx+1,idx+2,idx+3))
        make_mesh('Broad palm leaflets',verts,faces,leaf_a if f%2 else leaf_c)
    sphere('Palm crown heart',crown,(.29,.29,.24),leaf_b)
    # A small visible hanging coconut cluster under two crowns.
    if seed in (3,8):
        for n in range(3):
            a=2*math.pi*n/3
            sphere('Hanging coconut',(crown[0]+.28*math.cos(a),crown[1]+.28*math.sin(a),crown[2]-.38),(.16,.15,.22),mat('Coconut | green husk'))
palm(-7.3,3.2,5.6,3.2,3)
palm(7.5,2.0,6.0,3.5,8)
palm(-8.6,-1.7,4.8,2.8,13)

# Replace the thin green roof lines with dense overlapping palm-thatch strips.
remove_named(['Roof palm-thatch strand'])
thatch=mat('Palm thatch'); wood=mat('Weathered teak')
for side in (-1,1):
    for col in range(25):
        x=-2.78+col*.232
        verts=[]; faces=[]
        for t in (0,.34,.68,1.08):
            y=2.75+side*(1.97*t)
            z=4.15-1.10*t-.08*math.sin(math.pi*t)
            xx=x+.035*math.sin(t*4+col)
            verts.extend([(xx-.105,y,z+.035),(xx+.105,y,z+.035),(xx+.09,y+side*.025,z-.035),(xx-.09,y+side*.025,z-.035)])
        for k in range(3): faces.append((k*4,k*4+1,k*4+5,k*4+4))
        make_mesh('Layered palm thatch',verts,faces,thatch if col%3 else wood,False)
# Make the lagoon a major foreground element and add a shallow turquoise shelf.
water=mat('Lagoon | turquoise')
water_shallow=bpy.data.materials.get('Lagoon | shallow turquoise') or bpy.data.materials.new('Lagoon | shallow turquoise')
water_shallow.diffuse_color=(.08,.56,.57,1); water_shallow.use_nodes=True
water_shallow.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.08,.56,.57,1)
water_shallow.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.28
o=bpy.data.objects.get('Lagoon water'); o.dimensions=(30,16,.22); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.location.y=-12
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-5.15,-.31))
sh=bpy.context.object; sh.name='Shallow turquoise shelf'; sh.dimensions=(30,2.2,.12); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); sh.data.materials.append(water_shallow)
# More visible surf bands.
remove_named(['Foam ribbon','Lagoon ripple'])
foam=mat('Sea foam')
for j in range(4):
    y=-4.15-j*.32; pts=[]
    for i in range(61):
        x=-15+i*.5; yy=y+.15*math.sin(x*.48+j*.7)+.05*math.sin(x*1.25+j)
        pts.append((x,yy,-.18+j*.012))
    make_curve('Foam ribbon',pts,.052 if j==0 else .03,foam)
for i in range(12):
    x=-13+i*2.35; y=-7.0-random.random()*8
    pts=[(x+k*.25,y+.11*math.sin(k*.65+i),-.24) for k in range(12)]
    make_curve('Lagoon ripple',pts,.026,foam)
# Camera: bring the shop and lagoon closer into a balanced, cinematic composition.
cam=bpy.data.objects['Beach hero camera']
cam.location=(13.5,-18.5,14.2)
target=Vector((0,.15,1.15)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=22.5
scene=bpy.context.scene
scene.render.resolution_x=1600; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
# Warm bounce and richer but still natural contrast.
world=scene.world; world.node_tree.nodes['Background'].inputs['Strength'].default_value=.62
sun=bpy.data.objects.get('Golden-hour sun'); sun.data.energy=2.6; sun.data.angle=math.radians(22)
fill=bpy.data.objects.get('Soft ocean fill'); fill.data.energy=1550; fill.data.size=11
print('Refined palm canopy, thatch roof, lagoon and camera.')
