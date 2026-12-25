import bpy,numpy as np,json,sys,math,time,cv2; sys.path.insert(0,'/home/claude/game/tools')
B='/home/claude/game/build/'; SP=int(sys.argv[1]) if len(sys.argv)>1 else 192; RES=1024
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; d=np.load(B+'hall_raw.npz'); v,f,c=d['v'],d['f'],d['c']
Z=lambda p:(p[0],-p[2],p[1])      # three → blender
def mk(name,V,F,col=None,mat=None):
    m=bpy.data.meshes.new(name); m.from_pydata([Z(p) for p in V],[],[tuple(map(int,q)) for q in F]); m.update(); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o)
    if col is not None: a=m.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
    if mat: m.materials.append(mat)
    return o
mt=bpy.data.materials.new('M'); mt.use_nodes=True; nt=mt.node_tree; bs=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; nt.links.new(at.outputs['Color'],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.8
im=bpy.data.images.new('LM',RES,RES,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; tn=nt.nodes.new('ShaderNodeTexImage'); tn.image=im; nt.nodes.active=tn
room=mk('room',v,f,c,mt); bpy.context.view_layer.objects.active=room; room.select_set(True)
# 分塊展開：大面積（地牆頂）給比較多格
t=time.time(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=.0025,area_weight=.6,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); print('unwrap',round(time.time()-t,1))
def emis(col,s): m=bpy.data.materials.new('E'); m.use_nodes=True; n=m.node_tree; e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=s; n.links.new(e.outputs[0],n.nodes['Material Output'].inputs[0]); return m
def diff(col): m=bpy.data.materials.new('D'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1); return m
def area(p,to,sx,sy,w,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=w; l.color=col; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); from mathutils import Vector; a=Vector(Z(p)); b=Vector(Z(to)); o.location=a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); return o
def spot(p,to,ang,w,soft=.12,col=(1,.95,.86)):
    l=bpy.data.lights.new('s','SPOT'); l.energy=w; l.spot_size=math.radians(ang); l.spot_blend=.6; l.shadow_soft_size=soft; l.color=col; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); from mathutils import Vector; a=Vector(Z(p)); b=Vector(Z(to)); o.location=a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler()
inst=json.load(open(B+'hall_inst.json'))
# 擋光替身：花、罐頭塔、家屬
def boxp(c,h,col): 
    x,y,z=h; V=[(c[0]+a*x,c[1]+b*y,c[2]+e*z) for a in(-1,1) for b in(-1,1) for e in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; mk('p',V,F,None,diff(col))
for s in(-1,1):
    boxp((s*3.05,.78,-3.35),(.27,.74,.27),(.5,.5,.5))
    for bx,bz in((3.55,-4.2),(4.25,-3.6)): boxp((s*bx,1.35,bz),(.22,.5,.22),(.7,.7,.65)); boxp((s*bx,.45,bz),(.03,.45,.03),(.1,.1,.1))
for i,(h,z,w) in enumerate(((.45,-4.55,3.2),(.80,-4.85,3.1),(1.15,-5.10,3.0),(1.50,-5.32,2.75))): boxp((0,h+.03,z-.12),(w,.04,.11),(.7,.7,.62))
rng=np.random.default_rng(3)
for i,(x,z) in enumerate(inst['chairs']):
    if i in (2,3) or rng.random()<.25: continue
    boxp((x,.86,z+.03),(.21,.36,.13),(.05,.05,.05)); boxp((x,1.33,z),(.09,.12,.10),(.4,.3,.25))
boxp((2.42,1.15,-3.62),(.21,.45,.13),(.04,.04,.04)); boxp((2.42,1.68,-3.6),(.09,.12,.1),(.4,.3,.25))
# 光
for z in(-1.0,2.0,5.0): area((0,4.46,z),(0,0,z),5.2,.35,20)
area((0,4.40,-3.4),(0,0,-3.7),6.0,.5,34)
spot((0,4.3,-1.2),(0,2.3,-5.2),44,760,.10); spot((-2.4,4.3,-1.6),(-1.4,1.0,-5.0),46,330,.15); spot((2.4,4.3,-1.6),(1.4,1.0,-5.0),46,330,.15); spot((1.5,4.35,-1.2),(2.35,1.1,-3.2),30,300,.08)
for x,y,z in inst['win']: area((x+.10,y,z),(x+3,y-1.3,z+.35),1.5,1.9,125,(.86,.93,1.))
for s in(-1,1): 
    l=bpy.data.lights.new('c','POINT'); l.energy=3.5; l.shadow_soft_size=.02; l.color=(1,.7,.4); o=bpy.data.objects.new('c',l); sc.collection.objects.link(o); o.location=Z((s*.55,1.36,-3.78))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0.0
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SP; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4; sc.cycles.sample_clamp_indirect=4; sc.render.bake.margin=6; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active=room; t=time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('bake',round(time.time()-t))
a=np.array(im.pixels[:],np.float32).reshape(RES,RES,4)[::-1,:,:3]; np.save(B+'lm_raw.npy',a.astype(np.float16)); l=a@np.array([.33,.56,.11],np.float32); print('lum pct',np.percentile(l[l>0],[1,10,50,90,99]).round(3))
m=room.data; uvl=m.uv_layers.active.data; uv=np.zeros(len(uvl)*2,np.float32); uvl.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',li); np.savez(B+'hall_uv.npz',uv=uv,li=li,v=v,c=c)
