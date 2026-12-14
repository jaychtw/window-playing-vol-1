"""Export evaluated Nereid meshes in sandbox triangle order."""
import bpy as b,gzip,base64,json,numpy as np,os
b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
runs=[];data=bytearray()
for col in b.context.scene.collection.children:
 if col.name=='Studio':continue
 name='body'
 if col.name.startswith('Rotor'):name='rotor'+col.name.split()[-1]
 if col.name.startswith('Jaw'):name='jaw'+col.name[4:].replace(' ','_')
 start=len(data)
 for o in col.objects:
  e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();mat=o.active_material
  if not me.loop_triangles:continue
  M=o.matrix_world;N=M.to_3x3().inverted().transposed()
  idx=np.empty(len(me.loop_triangles)*3,dtype=np.int32);me.loop_triangles.foreach_get('loops',idx)
  coords=np.array([M@v.co for v in me.vertices]);norm=np.array([(N@a.vector).normalized() for a in me.corner_normals])
  vertices=np.array([loop.vertex_index for loop in me.loops])
  block=np.zeros(len(idx),dtype=[('p','<i2',3),('n','i1',3),('c','u1',4)])
  block['p']=np.round(coords[vertices[idx]]*3200)
  block['n']=np.round(norm[idx]*127)
  block['c'][:,:3]=np.round(np.array(mat.diffuse_color[:3])**(1/2.2)*255)
  block['c'][:,3]=round(mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value*255)
  data.extend(block.tobytes());e.to_mesh_clear()
 runs.append([name,(len(data)-start)//39])
assert sum(x[1] for x in runs)*39==len(data)
print(runs,flush=True)
bundle=[base64.b64encode(gzip.compress(data,6,mtime=0)).decode(),runs]
open('bundle.json','w').write(json.dumps(bundle))