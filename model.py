import bpy as b,math,sys,os,random
from mathutils import Vector,Quaternion
from math import sin,cos,pi,radians
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=64
sc.cycles.use_denoising=False
sc.cycles.max_bounces=5
sc.render.film_transparent=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
sc.world=b.data.worlds.new('sky')
sc.world.color=(.34,.31,.27)
args=sys.argv[sys.argv.index('--')+1:]; mode=args[0]
random.seed(6)
def col(c):
 return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
mats={}
def paint(o,c):
 if c not in mats:
  m=b.data.materials.new(c);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=col(c);bs.inputs['Roughness'].default_value=.46
  if c in [eye,blush,led]:
   bs.inputs['Emission Color'].default_value=col(c);bs.inputs['Emission Strength'].default_value=1.6
  mats[c]=m
 o.data.materials.append(mats[c]);return o
def bevel(o,r):
 if r:
  be=o.modifiers.new('Bevel','BEVEL');be.width=r;be.segments=6 if r>.07 else 3;be.harden_normals=True
  no=o.modifiers.new('Normals','WEIGHTED_NORMAL');no.keep_sharp=True
def box(x,y,z,w,d,h,c,r=.04,rot=0):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=b.context.object
 o.dimensions=(w,d,h);b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=rot
 bevel(o,r);return paint(o,c)
def ball(x,y,z,w,d,h,c,rot=0):
 b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=18,radius=1,location=(x,y,z));o=b.context.object;o.scale=(w,d,h);o.rotation_euler.y=rot
 for f in o.data.polygons:f.use_smooth=True
 return paint(o,c)
def cyl(x,y,z,r,h,c,be=.015,rt=None):
 b.ops.mesh.primitive_cone_add(vertices=48,radius1=r,radius2=r if rt==None else rt,depth=h,location=(x,y,z));o=b.context.object
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 bevel(o,be);return paint(o,c)
def wire(pts,r,c,closed=False):
 cv=b.data.curves.new('pipe','CURVE');cv.dimensions='3D';cv.resolution_u=8;cv.bevel_resolution=3;cv.bevel_depth=r;cv.use_fill_caps=True
 sp=cv.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1);sp.use_cyclic_u=closed
 for p,v in zip(sp.bezier_points,pts):p.co=v;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 o=b.data.objects.new('pipe',cv);sc.collection.objects.link(o);return paint(o,c)
def outline(x,y,z,w,d,h,ra,c,rounding=.035):
 pts=[]
 for dx,dz,a in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
  for j in range(10):
   an=radians(a+j*10);pts.append((dx*(w/2-ra)+ra*cos(an),dz*(h/2-ra)+ra*sin(an)))
 return extrude(x,y,z,pts,d,c,rounding)
def extrude(x,y,z,pts,d,c,ro):
 n=len(pts);vs=[(a,q,b) for q in (-d/2,d/2) for a,b in pts]
 fs=[list(range(n)),list(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
 me=b.data.meshes.new('shell');me.from_pydata(vs,[],fs);me.update();o=b.data.objects.new('shell',me);sc.collection.objects.link(o);o.location=(x,y,z);bevel(o,ro);return paint(o,c)
cream='FFE9CA';ivory='FFF3DE';bis='D7AA83';sage='87A682';pine='456F5B';orange='F38E51';gold='FFB73F';ink='353135';screen='263137';blush='FF6661';eye='FFF0CA';led='6BEF9B'
def sprout(x,y,z,scale=1):
 s=scale
 wire([(x,y,z),(x+.01,y,z+.26*s),(x-.05*s,y,z+.46*s)],.045*s,pine)
 for f,w,h,ang,c in [(1,.38,.56,1.01,'789F4D'),(-1,.34,.47,-1.1,'A2C453')]:
  o=ball(x+f*w*s,y,z+h*s,.245*s,.14*s,.51*s,c,ang);o.rotation_euler.z=.36
def plant(x,y,z,s=1):
 cyl(x,y,z+.355*s,.39*s,.71*s,'DA744C',.07*s,.49*s);cyl(x,y,z+.67*s,.51*s,.15*s,'EF8B5D',.04*s);cyl(x,y,z+.746*s,.437*s,.02*s,'5B3723')
 for i,(a,h,w) in enumerate([(0,1.1,.75),(2,1.6,.55),(3.7,.88,.8),(5,.84,.53),(3,1.4,.67),(.8,1.32,.62),(4.4,1.22,.28)]):
  dx,dy=w*cos(a),w*sin(a)
  wire([(x,y,z+.74*s),(x+dx*s*.28,y+dy*s*.28,z+(.68+h*.52)*s),(x+.81*dx*s,y+.81*dy*s,z+(.68+h*.90)*s)],s*.026,pine)
  v=Vector((dx,dy,h*.48));o=ball(x+.82*dx*s,y+.82*dy*s,z+(.68+h*.9)*s,.24*s,.12*s,.475*s,['64934D','79A351','99BF57','92BC5E','49865B','608A39','709E4D'][i])
  o.rotation_euler=(v.to_track_quat('Z','Y')@Quaternion((0,0,1),.42)).to_euler()
def desk():
 # Computer shell and inset CRT
 box(0,.35,.185,2.85,1.92,.37,'C99777',.14)
 box(0,.35,.32,2.95,2.04,.34,'E3BC92',.11)
 box(0,.36,1.96,3.23,2.19,3.18,cream,.27)
 box(0,.68,1.97,3.251,.041,2.99,'D8B097',.019)
 outline(0,-.734,2.21,2.86,.15,2.28,.43,'D4AA85',.066)
 outline(0,-.81,2.21,2.72,.16,2.14,.385,'845F4F',.06)
 outline(0,-.881,2.21,2.62,.20,2.045,.365,screen,.089)
 for i in [-1,1]:
  ball(i*.55,-.983,2.31,.077,.027,.149,eye)
  ball(i*.84,-.982,2.06,.143,.016,.067,blush)
 pts=[(-.22,-.99,2.115),(0,-.99,1.954),(.22,-.99,2.115)]
 wire(pts,.036,eye)
 for p in pts[::2]:ball(*p,.036,.036,.036,eye)
 outline(.72,-.75,.8,1.235,.09,.139,.068,'AB7961')
 outline(.72,-.8,.8,1.129,.035,.078,.039,ink,.014)
 outline(-1.088,-.772,.8,.366,.14,.258,.082,'EA8951')
 ball(-.667,-.753,.797,.061,.035,.061,led)
 for i in range(7):
  box(1.614,-.22+.115*i,1.01,.024,.059,.62,'AA8064',.011)
 # small daisy sticker
 for i in range(6):
  a=i*pi/3;ball(1.613,.12+.174*cos(a),2.75+.174*sin(a),.025,.116,.114,ivory)
 ball(1.631,.12,2.75,.032,.118,.118,gold)
 sprout(-.23,.25,3.52,1.14)
 # keyboard
 box(0,-1.79,.105,3.08,1.085,.205,cream,.098)
 box(0,-1.79,.196,2.93,.967,.045,'B68E75',.022)
 for j in range(4):
  for i in range(12):
   if j==3 and i in [4,5,6,7,8]:continue
   wide=j==3 and i==3
   x=(i-5.5)*.24+(.60 if wide else 0)
   c=orange if (i==0 and j==0) or (i==11 and j==2) else sage if wide or i in [0,11] or j==3 and i in (9,10) else ivory
   box(x,-1.445-.23*j,.268,1.41 if wide else .214,.204,.15,c,.045)
 wire([(-1.04,-1.4,.114),(-1.34,-1.04,.09),(-1.22,-.48,.13)],.04,'C39877')
 wire([(2.08,-1.45,.11),(1.9,-.88,.059),(1.86,.24,.06),(1.32,.7,.089)],.033,bis)
 ball(2.08,-1.72,.113,.27,.427,.186,cream)
 ball(2.08,-1.9,.285,.034,.077,.049,sage)
 # books and plant
 for i,(w,d,h,c,a) in enumerate([(1.63,1.25,.33,'588473',.04),(1.52,1.11,.263,'F4AE57',-.09)]):
  x=-2.5;y=-.04;z=i*.33
  box(x,y,z+h/2,w-.062,d-.06,h-.045,'FFE6C1',.037,a)
  for l in [.032,h-.032]:box(x,y,z+l,w,d,.064,c,.031,a)
  box(x-.74*cos(a)+(1.63-w)/2,y-.74*sin(a),z+h/2,.145,d,h,c,.06,a)
  box(x-.472,y-d/2,z+.107,.142,.14,.031,'CF5741',.012)
 plant(-2.52,.037,.6,.95)
 # coffee
 x=2.69;y=-.12
 cyl(x,y,.488,.507,.975,'6D9B7B',.11,.553);cyl(x,y,.976,.5,.015,ivory,.006);cyl(x,y,.986,.452,.018,'653725',.008)
 wire([(x+.41,y,.8),(x+.865,y,.766),(x+.86,y,.372),(x+.46,y,.277)],.091,'6D9B7B')
 for i in [-1,1]:ball(x+.137+i*.071,y-.509+i*.018,.515,.092,.028,.162,ivory,.69*i)
 for x,y,z,r,ang in [(-2.82,.32,3.62,.315,-.29),(2.48,.37,4.22,.401,.21),(3.45,-.15,2.21,.225,-.26)]:
  pts=[(cos(pi/2+i*pi/5)*r*(.58 if i%2 else 1),sin(pi/2+i*pi/5)*r*(.58 if i%2 else 1)) for i in range(10)]
  o=extrude(x,y,z,pts,r*.46,gold,r*.19);o.rotation_euler=(.1,ang,.34)
 for x,y,z,r,c in [(-3.4,-.23,3.09,.09,orange),(-1.69,-.12,4.35,.088,sage),(2.95,.28,3.23,.127,orange),(1.13,.47,4.4,.07,gold)]:ball(x,y,z,r,r,r,c)
def light(loc,p,size,c):
 l=b.data.lights.new('soft','AREA');l.energy=p*.66;l.shape='DISK';l.size=size;l.color=col(c)[:3]
 obj=b.data.objects.new('soft',l);sc.collection.objects.link(obj);obj.location=loc;obj.rotation_euler=(Vector((0,0,1))-obj.location).to_track_quat('-Z','Y').to_euler()
light((-4,-5,8),820,5.5,'FFF3E4');light((5,-2,5),310,4,'FFE5CF');light((1,4,7),980,4,'FFF4D9')
def camera(s,target=(0,-.05,1.84),az=.469,el=.35,w=1100,h=870):
 b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=s
 dv=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 cam.location=Vector(target)+dv*16;cam.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler()
 sc.render.resolution_x=w;sc.render.resolution_y=h
def save(name):
 sc.render.filepath=os.path.abspath(name+'.png');b.ops.render.render(write_still=True)
if mode=='desk':
 desk();camera(7.97);save('desk')
if mode=='bake':
 import struct
 desk();b.ops.object.select_all(action='SELECT');b.context.view_layer.objects.active=list(sc.objects)[0];b.ops.object.convert(target='MESH')
 for o in sc.objects:
  if o.type!="MESH":o.select_set(False);continue
  o.name='main'
  if o.location.z>2 and abs(o.location.x)>1.65 and o.dimensions.z<.85 and o.data.materials[0].name in [gold,orange,sage]:o.name='float'
  if abs(o.location.z-2.31)<.0001:o.name='eyes'
 b.context.view_layer.objects.active=b.context.selected_objects[0]
 b.ops.object.transform_apply(location=True,rotation=True,scale=True)
 b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.remove_doubles(threshold=.00001);b.ops.uv.smart_project(angle_limit=1.39,island_margin=.00155,margin_method='FRACTION')
 b.ops.object.mode_set(mode='OBJECT')
 with open('model.bin','wb') as f:
  for key in ['main','float','eyes']:
   verts={};ids=[]
   for o in sc.objects:
    if not o.name.startswith(key):continue
    me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active.data
    for t in me.loop_triangles:
     for k in t.loops:
      x,y,z=me.vertices[me.loops[k].vertex_index].co;u,v=uv[k].uv
      item=tuple(round(a*6000) for a in (x,z,-y))+tuple(min(65535,max(0,round(a*65535))) for a in (u,v))
      ids.append(verts.setdefault(item,len(verts)))
   print('MESH',key,len(verts),len(ids),flush=True)
   f.write(struct.pack('<II',len(verts),len(ids)))
   for item in verts:f.write(struct.pack('<hhhHH',*item))
   f.write(struct.pack('<'+('H' if len(verts)<65536 else 'I')*len(ids),*ids))
 b.ops.object.join()
 img=b.data.images.new('illum',2048,2048,alpha=False)
 for m in mats.values():
  nd=m.node_tree.nodes.new('ShaderNodeTexImage');nd.image=img;m.node_tree.nodes.active=nd
 sc.cycles.samples=65;sc.render.bake.margin=3;sc.render.bake.margin_type='EXTEND'
 b.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','EMIT','DIFFUSE','GLOSSY'})
 img.filepath_raw=os.path.abspath('bake.png');img.file_format='PNG';img.save()
if mode in ['emg','air','chip']:
 sc.cycles.samples=24
 camera(5.92,(0,0,1.12),.44,.39,800,516)
 if mode=='emg':
  box(0,.1,1.16,3.45,1.69,2.16,cream,.22)
  outline(-.42,-.74,1.22,2.18,.22,1.63,.23,pine,.08)
  outline(-.42,-.862,1.22,1.99,.17,1.42,.18,screen,.06)
  for i in range(4):
   x=.97+.31*(i%2);z=.64+.36*(i//2);cyl(x,-.791,z,.11,.185,orange if i==1 else sage,.033).rotation_euler.x=pi/2
  cyl(1.12,-.81,1.65,.311,.22,bis,.05).rotation_euler.x=pi/2
  cyl(1.12,-.91,1.65,.257,.19,ivory,.04).rotation_euler.x=pi/2
  for i in range(5):box(1.721,-.33+i*.19,1.39,.04,.078,.89,bis,.018)
  for i in range(-3,4):box(-.42+i*.24,-.949,1.22,.009,.007,1.24,'455D5C',0)
  for i in range(-2,3):box(-.42,-.949,1.22+i*.24,1.85,.007,.009,'455D5C',0)
  pts=[(-.42+x,-.964,1.22+z) for x,z in [(-.88,0),(-.61,0),(-.46,.087),(-.35,0),(-.24,-.091),(-.08,.49),(.08,-.398),(.2,.044),(.33,.011),(.54,.136),(.7,.016),(.88,.01)]]
  wire(pts,.028,led)
  for i in (-1,1):box(i*1.2,.1,.124,.52,1.25,.24,pine,.084)
 if mode=='air':
  camera(6.2,(0,0,1.43),.44,.39,800,516)
  box(-.3,0,1.03,2.14,1.46,1.98,ivory,.24)
  outline(-.31,-.71,1.27,1.64,.15,.89,.15,'354646',.074)
  for i in range(11):
   h=.23+.13*cos(i*1.25)+i*.023
   outline(-.923+.122*i,-.8,1+h/2,.078,.028,h,.037,led if i<7 else gold,.012)
  for i in range(6):box(.767,-.424+.167*i,1.1,.053,.091,1.05,bis,.021)
  for i in range(3):ball(-.83+.222*i,-.738,.48,.073,.043,.073,[sage,gold,orange][i])
  cyl(.41,.49,2.07,.13,.21,pine);cyl(.41,.49,2.44,.082,.78,pine,.074)
  ball(-1.33,.45,2.21,.58,.53,.58,gold)
  for i in range(3):ball(.89+i*.44,-.32,1.95+[.02,.16,0][i],.428,.385,[.35,.53,.33][i],ivory)
  for i in range(3):ball(1.15+i*.308,-.3,1.235-.219*(i%2),.092,.092,.179,'60A0CD',.39)
 if mode=='chip':
  camera(5.83,(0,0,.25),.55,.706,800,516)
  box(0,0,.05,3.17,2.97,.24,'546783',.109)
  box(0,0,.31,2.06,2.06,.308,'34333F',.107)
  box(0,0,.474,1.8,1.8,.106,'524964',.067)
  for i in range(9):
   t=(i-4)*.21
   for s in [-1,1]:
    box(s*1.166,t,.263,.435,.111,.155,gold,.031);box(t,s*1.166,.263,.111,.416,.155,gold,.031)
  for x in [-1.349,1.349]:
   for y in [-1.267,1.267]:cyl(x,y,.184,.113,.04,cream)
  for j,row in enumerate(['0110110','1111111','1111111','0111110','0011100','0001000']):
   for i,d in enumerate(row):
    if int(d):box((i-3)*.201,(2.5-j)*.201,.568,.188,.188,.109,orange if j>2 else 'FFB269',.034)
 save(mode)
