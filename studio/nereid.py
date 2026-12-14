"""NEREID / 03. Static studio model and grouped browser mesh export.
Run with Blender 5.3 in background mode. Coordinates are metres, forward is -Y.
"""
import bpy as b, bmesh, os, sys, math, gzip, json, base64, struct, numpy as np
from mathutils import Vector as V, Matrix
from math import pi, cos, sin, tau
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
def group(name):
 global col
 col=b.data.collections.new(name);sc.collection.children.link(col)
def material(name,h,m=.25,r=.31,e=0):
 a=b.data.materials.new(name);a.use_nodes=True
 c=tuple(((i/255+.055)/1.055)**2.4 for i in bytes.fromhex(h))+(1,)
 a.diffuse_color=c;p=a.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',c),('Metallic',m),('Roughness',r),('Coat Weight',.28),('Coat Roughness',.18),('Emission Color',c),('Emission Strength',e)]:p.inputs[k].default_value=v
 return a
orange=material('Rescue orange','fa6815',.29,.26)
honey=material('Golden yellow','ffb51c')
ivory=material('Ceramic white','f3eedf',.32)
black=material('Vulcanised seals','111b24',.13,.51)
ink=material('Atlantic blue','203448',.56,.25)
steel=material('Anodised titanium','728895',.8,.27)
silver=material('Bright steel','ccd8df',.86,.19)
copper=material('Burnished bronze','d79953',.74)
glass=material('Pressure dome','063552',.58,.105)
cyan=material('Locator light','48f6ff',.06,.21,3.8)
warm=material('Dive lamp','fff0c0',.09,.16,4)
red=material('Port marker','f11b09',.12,.25,2)
def finish(o,m,n,r=0):
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.name=n;o.data.materials.append(m)
 if r:
  v=o.modifiers.new('Rolled edge','BEVEL');v.width=r;v.segments=3;v.harden_normals=True
  o.modifiers.new('Panel normals','WEIGHTED_NORMAL')
 return o
def mesh(m,n,v,f,r=0):
 data=b.data.meshes.new(n);data.from_pydata(v,[],f);data.update()
 bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(data);bm.free()
 return finish(b.data.objects.new(n,data),m,n,r)
def box(m,p,d,r=.032,n='Service panel',rot=None):
 x,y,z=[a/2 for a in d]
 o=mesh(m,n,[(i,j,k) for k in [-z,z] for i,j in [(-x,-y),(x,-y),(x,y),(-x,y)]],[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],r)
 o.location=p
 if rot:o.rotation_euler=rot
 return o
def link(m,a,c,w,d,r=.04):
 a=V(a);c=V(c);o=box(m,(a+c)/2,(w,d,(a-c).length),r,'Forged link');o.rotation_euler=(c-a).to_track_quat('Z','Y').to_euler();return o
def ball(m,p,d,n='Fairing',res=32):
 b.ops.mesh.primitive_uv_sphere_add(segments=res,ring_count=res//2,location=p);o=b.context.object;o.scale=d
 for q in o.data.polygons:q.use_smooth=True
 return finish(o,m,n)
def cyl(m,a,c,r,r2=None,n='Sleeve',seg=32,lip=.012):
 a=V(a);c=V(c);delta=c-a
 b.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2==None else r2,depth=delta.length,location=(a+c)/2)
 o=b.context.object;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
 if seg>8:
  for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return finish(o,m,n,min(lip,r*.17))
def ring(m,p,r,t,axis=(0,1,0),res=64):
 b.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=t,major_segments=res,minor_segments=10,location=p)
 o=b.context.object;o.rotation_euler=V(axis).to_track_quat('Z','Y').to_euler()
 for f in o.data.polygons:f.use_smooth=True
 return finish(o,m,'Rolled rim')
def pipe(m,pts,r,n='Umbilical'):
 cr=b.data.curves.new(n,'CURVE');cr.dimensions='3D';cr.resolution_u=6;cr.bevel_depth=r;cr.bevel_resolution=2;cr.use_fill_caps=True
 spl=cr.splines.new('BEZIER');spl.bezier_points.add(len(pts)-1)
 for pt,v in zip(spl.bezier_points,pts):pt.co=v;pt.handle_left_type=pt.handle_right_type='AUTO'
 return finish(b.data.objects.new(n,cr),m,n)
def bolt(p,axis=(0,-1,0),r=.041,m=silver):
 v=V(axis)*r*.51;cyl(m,V(p)-v*.33,V(p)+v,r,n='Hex bolt',seg=6,lip=.003)
def band(m,x,y,z,levels,n='Annular housing',res=72):
 # Closed profile revolved around the longitudinal axis
 v=[];f=[]
 for i,(d,r) in enumerate(levels):
  for j in range(res):
   u=j*tau/res;v.append((x+r*cos(u),y+d,z+r*sin(u)))
   k=i*res;h=((i+1)%len(levels))*res;q=(j+1)%res;f.append((k+j,k+q,h+q,h+j))
 o=mesh(m,n,v,f,.009)
 return o
font=b.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Bold.ttf');font.pack()
def label(m,t,p,size,ang=0):
 f=b.data.curves.new('Enamel marking','FONT');f.body=t;f.font=font;f.size=size;f.align_x='CENTER';f.align_y='CENTER';f.extrude=.0015
 o=finish(b.data.objects.new(t,f),m,'Marking '+t);o.location=p;o.rotation_euler=(pi/2,0,ang)
group('01 • Pressure capsule')
ball(orange,(0,0,2.58),(1.62,1.71,1.55),'Pressure hull',64)
cyl(ink,(0,.15,2.58),(0,1.96,2.58),1.524,1.244,seg=72)
for y,r,m in [(.14,1.58,ink),(.24,1.548,silver),(.34,1.53,black),(1.12,1.402,steel),(1.25,1.386,orange),(1.89,1.268,black)]:
 ring(m,(0,y,2.58),r,.055)
cyl(ivory,(0,.42,2.58),(0,1.064,2.58),1.513,1.432,seg=72)
for m,y,r,d in [(black,1.92,1.114,.112),(steel,2.026,.961,.087),(ink,2.091,.881,.075),(orange,2.143,.731,.061)]:
 cyl(m,(0,y,2.58),(0,y+d,2.58),r,seg=56)
for j in range(9):box(ink,(0,2.219,2.58+(j-4)*.121),(1.06-.025*(j-4)**2,.058,.075),.015)
for j in range(16):
 a=tau*j/16;bolt((1.015*cos(a),2.044,2.58+1.015*sin(a)),(0,1,0))
# Deep glass and concentric collars
for m,y,r,d in [(ink,-1.04,1.304,.29),(ivory,-1.277,1.237,.153),(black,-1.391,1.105,.123),(steel,-1.485,1.059,.095),(ink,-1.555,.967,.086)]:
 cyl(m,(0,y,2.56),(0,y-d,2.56),r,seg=80,lip=.033)
ball(glass,(0,-1.562,2.56),(.881,.554,.881),'Smoked hemispherical glass',64)
ring(copper,(0,-1.651,2.56),.896,.034)
ring(black,(0,-1.643,2.56),.955,.023)
for j in range(24):
 a=tau*j/24;bolt((1.013*cos(a),-1.583,2.56+1.013*sin(a)),r=.036)
for j in range(12):
 a=tau*(j+.5)/12
 box(ink,(1.166*cos(a),-1.436,2.56+1.166*sin(a)),(.087,.05,.158),.014,rot=(0,-a,0))
for s in [-1,1]:
 pipe(ink,[(s*.762,-1.29,3.481),(s*.91,-1.63,3.504),(s*1.19,-1.74,3.032),(s*1.238,-1.734,2.588),(s*1.164,-1.619,2.018),(s*.932,-1.357,1.824)],.052,'Dome guard')
 for x in [.76,1.09]:
  z=3.927-(x-.76)*.47
  for m,y,r in [(ink,-.828,.207),(steel,-1.071,.184),(black,-1.129,.154),(warm,-1.156,.127)]:
   cyl(m,(s*x,y,z),(s*x,y-(.288 if m==ink else .038),z),r)
  link(steel,(s*x,-.872,z),(s*.66,-.531,3.62),.157,.151)
 box(ink,(s*1.555,.713,2.638),(.157,.923,.75),.053)
 box(orange,(s*1.656,.713,2.638),(.098,.844,.661),.037)
 label(ivory,'03',(s*1.708,.713,2.658),.444,s*pi/2)
 box(black,(s*1.511,.768,2.09),(.138,.982,.187),.021)
 for k in range(6):box(steel,(s*1.592,.41+.143*k,2.09),(.042,.083,.144),.009)
box(ink,(0,-1.238,1.397),(1.297,.441,.326),.08)
label(ivory,'N E R E I D',(0,-1.463,1.404),.172)
for s in [-1,1]:bolt((s*.558,-1.465,1.398),r=.026)
group('02 • Dorsal equipment')
for z,r,m in [(4.014,.729,ink),(4.137,.679,ivory),(4.212,.57,orange)]:
 cyl(m,(0,0,z-.087),(0,0,z+.074),r,seg=56)
ring(ink,(0,0,4.298),.461,.033,(0,0,1))
pipe(orange,[(-.256,0,4.287),(-.234,0,4.51),(0,0,4.553),(.234,0,4.51),(.256,0,4.287)],.052)
for s in [-1,1]:
 x=s*.727
 cyl(orange,(x,.354,3.819),(x,1.95,3.819),.344)
 for y in [.354,1.95]:ball(orange,(x,y,3.819),(.344,.348,.344))
 for y in [.733,1.613]:
  cyl(ink,(x,y-.068,3.819),(x,y+.068,3.819),.371)
  box(steel,(x,y,3.56),(.762,.13,.141))
 pipe(ivory,[(s*1.222,.337,3.16),(s*1.258,.5,4.088),(s*1.166,1.273,4.288),(s*1.074,2.228,4.078),(s*.997,2.281,3.129)],.05)
 cyl(ink,(s*1.134,.531,3.51),(s*1.134,.531,4.433),.075)
 cyl(steel,(s*1.134,.531,4.433),(s*1.134,.531,4.504),.103)
 ball(red if s<0 else cyan,(s*1.134,.531,4.555),(.089,.089,.107))
group('03 • Landing frame')
for s in [-1,1]:
 x=s*1.03
 for y in [-.5,1.22]:
  link(ink,(x,y,.229),(s*.831,y,1.721),.229,.224)
  link(orange,(x,y,.454),(s*.815,y,1.364),.266,.25)
 pipe(ink,[(x,-1.366,.481),(x,-1.254,.177),(x,-.841,.12),(x,.731,.121),(x,1.886,.142),(x,2.21,.38)],.102,'Landing skid')
 for y in [-.745,1.407]:box(black,(x,y,.098),(.281,.55,.196),.046)
 box(orange,(x,.398,.347),(.171,2.474,.159),.049)
for y in [-.584,1.383]:box(ink,(0,y,.451),(2.118,.188,.187))
box(steel,(0,.42,.913),(1.45,1.99,.676),.174)
for k in range(8):box(black,(0,-.568,.745+.054*k),(1.07,.065,.031),.009)
for s in [-1,1]:
 group('04 • Thruster '+str(s))
 x=s*2.478;z=3.021
 for y in [-.258,.661]:
  link(ink,(s*1.107,y,2.9),(s*2.024,y,3.132),.379,.407)
  pipe(steel,[(s*.72,y,3.724),(s*1.408,y,3.994),(s*2.01,y,3.901),(x,y,3.552)],.063)
 band(orange,x,0,z,[(-.551,.895),(-.496,.983),(-.337,1.044),(.696,1.044),(.924,.954),(.914,.827),(-.464,.811)])
 band(ink,x,0,z,[(-.592,.889),(-.513,.972),(-.472,.966),(-.435,.799),(.929,.801),(.952,.72),(-.502,.729)])
 for y,r,m,t in [(-.59,.881,ivory,.048),(-.535,.75,steel,.032),(-.32,1.04,ink,.038),(.731,1.036,steel,.036),(.942,.857,black,.063)]:
  ring(m,(x,y,z),r,t)
 band(ivory,x,0,z,[(.303,1.048),(.53,1.048),(.53,1.032),(.303,1.032)])
 for j in range(16):
  a=tau*j/16;bolt((x+.816*cos(a),-.564,z+.816*sin(a)),r=.028)
 for j in range(3):
  a=tau*j/3+pi/2;link(steel,(x,.728,z),(x+.764*cos(a),.72,z+.764*sin(a)),.09,.089,.014)
 for j in range(5):
  a=pi*.174*j-.35
  box(ink,(x+s*1.048*cos(a),-.028,z+1.048*sin(a)),(.034,.328,.092),.012,rot=(0,-s*a,0))
 group('Rotor '+str(s))
 cyl(steel,(x,-.363,z),(x,.844,z),.208)
 ball(orange,(x,-.369,z),(.199,.135,.199))
 for j in range(7):
  v=[];faces=[]
  for i in range(9):
   u=i/8;r=.174+.53*u
   for l in [-1,1]:
    for w in [-1,1]:
     a=tau*j/7+s*(.52*u**2+w*(.322-.135*u))
     v.append((x+r*cos(a),.051+w*.113*(1-u*.54)+l*.024,z+r*sin(a)))
   if i:
    q=4*i
    for h,k in [(0,1),(1,3),(3,2),(2,0)]:faces.append((q-4+h,q-4+k,q+k,q+h))
  mesh(steel,'Swept impeller',v,faces+[(0,1,3,2),(32,33,35,34)],.008)
 group('05 • Shoulder '+str(s))
 def axle(p,r):
  x,y,z=p
  for m,l,R in [(ink,.328,1),(steel,.354,.84),(black,.39,.67),(orange,.433,.558),(ink,.453,.29)]:
   cyl(m,(x-s*.302,y,z),(x+s*l,y,z),r*R)
  for j in range(6):
   a=j*pi/3;bolt((x+s*.36,y+.737*r*cos(a),z+.737*r*sin(a)),(s,0,0),.024)
 a=(s*1.409,-.35,1.853);k=(s*2.183,-1.328,.868);w=(s*1.764,-2.767,1.415)
 axle(a,.428)
 link(orange,a,k,.573,.586,.112)
 link(ink,(s*1.616,-.242,1.788),(s*2.26,-1.201,.743),.234,.254)
 axle(k,.348)
 link(ink,k,w,.368,.364,.068)
 link(ivory,(s*2.107,-1.654,.955),(s*1.826,-2.58,1.34),.508,.5,.108)
 cyl(silver,(s*2.446,-1.416,.933),(s*2.093,-2.455,1.451),.075)
 cyl(orange,(s*2.446,-1.416,.933),(s*2.265,-1.957,1.193),.114)
 for i in range(2):
  pipe(black if i==0 else honey,[(s*1.37,-.494,1.972),(s*(2.094+i*.121),-.609,1.854),(s*(2.193+i*.111),-1.176,1.422),(s*(2.041+i*.121),-1.967,1.446),(s*1.806,-2.634,1.55)],.05 if i==0 else .032)
 for y,r,m in [(-2.608,.301,ink),(-2.748,.307,orange),(-2.872,.244,steel)]:
  cyl(m,(w[0],y,1.415),(w[0],y-.137,1.415),r)
 box(ink,(w[0],-3.067,1.415),(.73,.296,.364),.071)
 for j in [-1,1]:
  group('Jaw '+str(s)+' '+str(j))
  x=w[0]+j*.247
  cyl(steel,(x,-3.087,1.178),(x,-3.087,1.641),.112)
  bolt((x,-3.087,1.645),(0,0,1),.058)
  path=[(x,-3.083),(x+j*.258,-3.432),(x+j*.217,-3.72),(x-j*.045,-4.082),(x-j*.146,-4.016),(x+j*.043,-3.634),(x+j*.05,-3.513),(x-j*.104,-3.229)]
  mesh(orange,'Grab finger',[(px,py,z) for z in [1.281,1.549] for px,py in path],[tuple(range(8)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)],.031)
  link(black,(x-j*.02,-3.746,1.415),(x-j*.168,-4.018,1.415),.114,.263,.023)
  for i in range(3):box(steel,(x-j*(.087+.044*i),-3.794-i*.081,1.415),(.078,.04,.23),.006,rot=(0,0,-j*.51))
group('Studio')
floor=material('Matte slate','526471',0,.79)
box(floor,(0,0,-.106),(200,200,.2),0,'Deck')
sc.world=b.data.worlds.new('Sky');sc.world.color=(.396,.481,.594)
def light(p,energy,w,c,h=None):
 a=b.data.lights.new('Softbox','AREA');a.energy=energy;a.shape='RECTANGLE';a.size=w;a.size_y=h or w;a.color=c
 o=b.data.objects.new('Softbox',a);col.objects.link(o);o.location=p;o.rotation_euler=(V((0,0,2))-V(p)).to_track_quat('-Z','Y').to_euler()
light((-5,-6,9),1700,5,(1,.92,.79),2.7)
light((7,-3,6),1250,4,(.65,.862,1),6)
light((-1,5,9),2900,6,(.81,.95,1),2)
light((-6,1,3),580,1,(.571,.814,1),4)
cam=b.data.cameras.new('Inspection');o=b.data.objects.new('Three quarter',cam);col.objects.link(o);sc.camera=o;cam.lens=59
target=V((0,-.632,2.16));o.location=(7.28,-13.74,6.879);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=26;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
sc.render.resolution_x=1800;sc.render.resolution_y=1350;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
b.context.view_layer.update()
for obj in sc.objects:
 if obj.type=='MESH' and obj.location.length==0:
  center=sum((V(a) for a in obj.bound_box),V())/8;obj.data.transform(Matrix.Translation(-center));obj.location=center
for ar in b.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_rotation=o.rotation_euler.to_quaternion();sp.region_3d.view_distance=12;sp.region_3d.view_location=target;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
b.context.preferences.filepaths.save_version=0
sc.render.filepath='//C-Nereid.png'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('C-Nereid.blend'),compress=True)