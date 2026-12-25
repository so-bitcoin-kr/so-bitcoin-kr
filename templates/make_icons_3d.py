#!/usr/bin/env python3
"""비교 편 표지와 릴스에 쓰는 3D 사물 그림(투명 배경 PNG). 회사 로고는 넣지 않는다.
사용: python3 templates/make_icons_3d.py <gold|hbm|ram|gpu> 출력.png [크기=720] [샘플=48]
 gold=금괴, hbm=적층 메모리 칩(SK하이닉스), ram=메모리 모듈(삼성전자), gpu=그래픽카드(엔비디아)"""
import bpy,bmesh,math,sys
from mathutils import Matrix,Vector
KIND,OUT=sys.argv[1],sys.argv[2]; RES=int(sys.argv[3]) if len(sys.argv)>3 else 720; SPP=int(sys.argv[4]) if len(sys.argv)>4 else 48
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,col,metal=0.0,rough=0.4,emit=0.0,coat=0.0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=0.08
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    return m
GOLD=mat('gold',(1.0,0.66,0.22),1,0.20); GOLD2=mat('gold2',(1.0,0.74,0.32),1,0.12)
link=lambda o:(sc.collection.objects.link(o),o)[1]
def mesh(n,bm,m,bev=0.0,seg=3,smooth=False):
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(n,me)); o.data.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
        for p in me.polygons: p.use_smooth=True
        e=o.modifiers.new('w','WEIGHTED_NORMAL'); e.keep_sharp=True
    return o
def box(n,c,s,m,bev=0.0,rot=None):
    bm=bmesh.new(); M=Matrix.Translation(c)
    if rot: M=M@rot
    bmesh.ops.create_cube(bm,size=1.0,matrix=M@Matrix.Diagonal((*s,1))); return mesh(n,bm,m,bev)
def boxes(n,lst,m,bev=0.0):
    bm=bmesh.new()
    for c,s in lst: bmesh.ops.create_cube(bm,size=1.0,matrix=Matrix.Translation(c)@Matrix.Diagonal((*s,1)))
    return mesh(n,bm,m,bev,2)
F=bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-Black.otf')
def text(s,loc,rot,size,m,ext=0.012,bev=0.004):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=F; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.align_x='CENTER'; c.align_y='CENTER'
    o=link(bpy.data.objects.new('t',c)); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); return o
cam_loc=(1.7,-4.2,2.5); lens=62; aim=(0,0,0)
if KIND=='gold':
    def bar(cx,cy,cz,rz=0.0):
        bm=bmesh.new(); L,W,l,w,h=2.05,0.92,1.78,0.62,0.50
        v=[bm.verts.new(p) for p in [(-L/2,-W/2,0),(L/2,-W/2,0),(L/2,W/2,0),(-L/2,W/2,0),(-l/2,-w/2,h),(l/2,-w/2,h),(l/2,w/2,h),(-l/2,w/2,h)]]
        for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]: bm.faces.new([v[i] for i in f])
        R=Matrix.Translation((cx,cy,cz))@Matrix.Rotation(rz,4,'Z'); bmesh.ops.transform(bm,matrix=R,verts=bm.verts); mesh('bar',bm,GOLD,0.045,4)
        for s,dy,sz in (('999.9',0.0,0.30),):
            p=R@Vector((0,dy,h+0.004)); text(s,p,(0,0,rz),sz,GOLD2,0.010,0.005)
        # 앞면 글자
        ang=math.atan2(h,(W-w)/2); p=R@Vector((0,-(W+w)/4-0.006,h/2)); text('GOLD',p,(ang,0,rz),0.27,GOLD2,0.008,0.004)
    bar(0,-0.50,-0.56); bar(0,0.50,-0.56); bar(0,0.0,-0.05,math.radians(-4)); cam_loc=(1.5,-4.3,2.4); lens=66
elif KIND=='hbm':
    SUB=mat('sub',(0.012,0.10,0.055),0.1,0.35,coat=0.6); DIE=mat('die',(0.045,0.05,0.075),0.75,0.24,coat=0.8); DK=mat('dk',(0.02,0.02,0.03),0.6,0.25,coat=1.0); WH=mat('wh',(0.92,0.94,1.0),0.2,0.35)
    box('sub',(0,0,-0.62),(2.5,2.1,0.13),SUB,0.03)
    boxes('pad',[((x*0.155-1.16,-1.052,-0.62),(0.085,0.012,0.075)) for x in range(16)]+[((1.252,y*0.155-0.94,-0.62),(0.012,0.085,0.075)) for y in range(13)],GOLD2)
    n=8; z=-0.54
    for k in range(n):
        box(f'd{k}',(0,0,z+0.055),(1.95,1.58,0.095),DIE if k<n-1 else DK,0.012)
        if k<n-1: boxes(f'g{k}',[((0,0,z+0.112),(1.88,1.51,0.022))],GOLD)
        z+=0.128
    text('HBM',(0,0.02,z-0.018),(0,0,0),0.72,GOLD2,0.012,0.006)
    cam_loc=(1.7,-4.0,3.0); lens=58; aim=(0,0,-0.12)
elif KIND=='ram':
    PCB=mat('pcb',(0.010,0.20,0.075),0.05,0.30,coat=0.7); CH=mat('ch',(0.022,0.022,0.026),0.3,0.32,coat=0.5); GR=mat('gr',(0.5,0.52,0.55),0.7,0.3)
    box('pcb',(0,0,0),(3.5,0.075,1.18),PCB,0.012)
    boxes('chips',[((-1.44+i*0.36+(0.0 if i<4 else 0.36),-0.075,0.14),(0.285,0.085,0.50)) for i in range(4)]+[((0.36+i*0.36,-0.075,0.14),(0.285,0.085,0.50)) for i in range(4)],CH,0.012)
    box('ctl',(-0.02,-0.065,0.12),(0.24,0.06,0.24),CH,0.01)
    boxes('cap',[((-1.60+i*0.20,-0.05,-0.24),(0.07,0.035,0.04)) for i in range(17)],GR)
    boxes('pins',[((-1.62+i*0.0745,-0.041,-0.48),(0.050,0.010,0.20)) for i in range(44) if not (20<=i<=21)],mat('pin',(1.0,0.70,0.25),0.55,0.35,emit=0.18))
    box('lab',(1.52,-0.045,0.14),(0.10,0.01,0.55),GR)
    # 뒤에 한 장 더
    box('pcb2',(0.16,0.42,0.13),(3.5,0.075,1.18),PCB,0.012); boxes('chips2',[((-1.28+i*0.37,0.345,0.27),(0.285,0.085,0.50)) for i in range(9)],CH,0.012)
    cam_loc=(1.5,-4.9,1.9); lens=47
elif KIND=='gpu':
    BK=mat('bk',(0.035,0.036,0.042),0.4,0.30,coat=0.6); SV=mat('sv',(0.62,0.65,0.70),1,0.22); FN=mat('fn',(0.10,0.105,0.12),0.3,0.28,coat=0.7); FI=mat('fi',(0.70,0.72,0.76),1,0.30); LED=mat('led',(0.75,0.90,1.0),0,0.4,emit=4.0)
    box('body',(0,0.05,0),(3.4,0.42,1.42),BK,0.07)
    boxes('fins',[((-1.55+i*0.10,0.05,0.735),(0.035,0.34,0.07)) for i in range(32)],FI)
    box('br',(-1.78,0.05,-0.05),(0.05,0.55,1.62),SV,0.01); boxes('ports',[((-1.812,0.05,0.42-i*0.28),(0.02,0.16,0.20)) for i in range(4)],BK)
    boxes('pcie',[((-0.95+i*0.055,0.10,-0.76),(0.035,0.05,0.12)) for i in range(26)],GOLD2)
    box('led',(0,-0.168,0.655),(3.05,0.012,0.030),LED)
    for cx in (-0.86,0.86):
        bm=bmesh.new(); N=64
        for rr,rq,y0,y1 in ((0.655,0.60,-0.235,-0.13),):
            R=[[bm.verts.new((cx+r*math.cos(2*math.pi*i/N),y,r*math.sin(2*math.pi*i/N))) for r,y in ((rr,y1),(rr,y0),(rq,y0),(rq,y1))] for i in range(N)]
            for i in range(N):
                A,B=R[i],R[(i+1)%N]
                for j in range(3): bm.faces.new((A[j],B[j],B[j+1],A[j+1]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); mesh('ring',bm,SV,0,1,True)
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=0.60,radius2=0.60,depth=0.02,matrix=Matrix.Translation((cx,-0.155,0))@Matrix.Rotation(math.pi/2,4,'X')); mesh('disc',bm,mat('dd',(0.01,0.01,0.012),0,0.5))
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=0.19,radius2=0.17,depth=0.09,matrix=Matrix.Translation((cx,-0.215,0))@Matrix.Rotation(math.pi/2,4,'X')); mesh('hub',bm,SV,0.015,3)
        NB=11
        for k in range(NB):
            a0=2*math.pi*k/NB; bm=bmesh.new(); prev=None
            for s in range(9):
                u=s/8; r=0.17+0.41*u; a=a0+0.55*u; w=0.20+0.10*u; row=[]
                for e in (-1,1):
                    aa=a+e*w*0.5/ max(r,0.25)*0.55; row.append(bm.verts.new((cx+r*math.cos(aa),-0.195+e*0.035,r*math.sin(aa))))
                if prev: bm.faces.new((prev[0],prev[1],row[1],row[0]))
                prev=row
            o=mesh('bl',bm,FN,0,1,True); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=0.014
    cam_loc=(1.35,-4.9,1.7); lens=46
tgt=bpy.data.objects.new('tgt',None); link(tgt); tgt.location=aim
cd=bpy.data.cameras.new('c'); cd.lens=lens; cam=link(bpy.data.objects.new('c',cd)); cam.location=cam_loc
def track(o):
    t=o.constraints.new('TRACK_TO'); t.target=tgt; t.track_axis='TRACK_NEGATIVE_Z'; t.up_axis='UP_Y'
track(cam); sc.camera=cam
def area(loc,size,e,col=(1,0.96,0.90),sy=None):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=col; l.shape='RECTANGLE'; l.size=size; l.size_y=sy or size; o=link(bpy.data.objects.new('l',l)); o.location=loc; track(o)
k=1.0 if KIND=='gold' else 1.9
area((-3.2,-3.0,3.6),2.4,330*k); area((3.6,-1.4,2.2),0.6,360*k,(1,0.93,0.82),3.6); area((0,-1.0,5.2),4.0,150*k); area((-1.0,-4.6,0.2),1.6,95*k,(1,0.88,0.72)); area((0.5,3.6,2.6),2.5,260*k,(1,0.82,0.55))
w=bpy.data.worlds.new('w'); w.use_nodes=True; bg=w.node_tree.nodes['Background']; sc.world=w
nt=w.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],rp.inputs['Fac']); nt.links.new(rp.outputs['Color'],bg.inputs['Color'])
e=rp.color_ramp.elements; e[0].color=(0.02,0.016,0.012,1); e[1].color=(0.75,0.66,0.52,1); m=e.new(0.55); m.color=(0.10,0.085,0.065,1); bg.inputs['Strength'].default_value=0.9
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6
sc.render.resolution_x=RES; sc.render.resolution_y=RES; sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-0.25
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
