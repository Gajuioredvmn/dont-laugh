import bpy,numpy as np,json,sys,math,time; from mathutils import Vector
B='/home/claude/game/build2/'; SP=int(sys.argv[1]) if len(sys.argv)>1 else 64; RES=int(sys.argv[2]) if len(sys.argv)>2 else 1024
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; d=np.load(B+'camp_raw.npz'); v,f,c,gm=d['v'],d['f'],d['c'],d['g']; Z=lambda p:(p[0],-p[2],p[1])
def mk(name,V,F,col=None,mat=None):
    m=bpy.data.meshes.new(name); m.from_pydata([Z(p) for p in V],[],[tuple(map(int,q)) for q in F]); m.update(); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o)
    if col is not None: a=m.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
    if mat: m.materials.append(mat)
    return o
mt=bpy.data.materials.new('M'); mt.use_nodes=True; nt=mt.node_tree; bs=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; nt.links.new(at.outputs['Color'],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.9
im=bpy.data.images.new('LM',RES,RES,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; tn=nt.nodes.new('ShaderNodeTexImage'); tn.image=im; nt.nodes.active=tn
# 展開時：地面縮小、遠的牆縮小
k=np.ones(len(v)); k[gm]=.30; k[(v[:,2]>18)&~gm]=.55; U=v*k[:,None]; U[gm,1]-=50; far=(v[:,2]>18)&~gm; U[far,1]+=80
room=mk('room',U,f,c,mt); bpy.context.view_layer.objects.active=room; room.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=.0015,area_weight=.6,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
room.data.vertices.foreach_set('co',np.array([Z(p) for p in v],np.float32).ravel()); room.data.update()
def diff(col): m=bpy.data.materials.new('D'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1); return m
fl=np.load(B+'flora_raw.npz'); mk('flora',fl['v'],fl['f'],None,diff((.10,.16,.05)))
l=bpy.data.lights.new('sun','SUN'); l.energy=5.2; l.angle=math.radians(.9); l.color=(1,.96,.88); o=bpy.data.objects.new('sun',l); sc.collection.objects.link(o); S=Vector(Z((-.50,.78,.38))); o.rotation_euler=(-S).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.75,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SP; sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=3; sc.cycles.sample_clamp_indirect=4; sc.render.bake.margin=5; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active=room; t=time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('bake',round(time.time()-t),flush=True)
a=np.array(im.pixels[:],np.float32).reshape(RES,RES,4)[::-1,:,:3]; l=a@np.array([.33,.56,.11],np.float32); print('lum pct',np.percentile(l[l>0],[1,10,50,90,99]).round(3))
m=room.data; uvl=m.uv_layers.active.data; uv=np.zeros(len(uvl)*2,np.float32); uvl.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',li)
sys.path.insert(0,'/home/claude/game/tools'); from chars import b64; import cv2
q=np.round(uv*65535).astype(np.int64); key=li.astype(np.int64)*(1<<34)+q[:,0]*(1<<17)+q[:,1]; u,first,inv=np.unique(key,return_index=True,return_inverse=True); P=v[li[first]]; C=c[li[first]]; UU=uv[first]; T=inv.reshape(-1,3); lo,hi=P.min(0),P.max(0)
json.dump(dict(n=len(P),lo=lo.tolist(),hi=hi.tolist(),p=b64(np.round((P-lo)/(hi-lo)*65535).astype(np.uint16)),i=b64(T.astype(np.uint16 if len(P)<65536 else np.uint32)),uv=b64(np.round(np.clip(UU,0,1)*65535).astype(np.uint16)),c=b64((np.clip(C,0,1)**.5*255).astype(np.uint8)),a=b64(np.full(len(P),255,np.uint8))),open(B+'camp.json','w'))
np.save('/tmp/lm2.npy',l); MX=2.6; l=cv2.bilateralFilter(l.astype(np.float32),0,.10,1.4); e=np.sqrt(np.clip(l/MX,0,1)); cv2.imwrite(B+'camp_lm.jpg',(e*255).astype(np.uint8),[1,90]); print('verts',len(P),'tris',len(T))
