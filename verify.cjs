// Run with Node 22+ against the checked-in offline page. No dependencies.
const assert=require('node:assert/strict');
const fs=require('node:fs'),zlib=require('node:zlib');
const html=fs.readFileSync('index.html','utf8'), chunks=html.split('<script>');
const vendor=chunks[1].split('</script>')[0], game=chunks[2].split('</script>')[0];
const assets=JSON.parse(game.slice('const assets='.length,game.indexOf(';'))), code=game.slice(game.indexOf(';')+1);
function unpack(s){const b=zlib.gunzipSync(Buffer.from(s,'base64'));return new DataView(b.buffer,b.byteOffset,b.length)}
(async ()=>{
let T={};new Function('exports','module',vendor)(T,{exports:T});
let nodes={},win={},cv={},get=id=>nodes[id]??={id,children:[],style:{},classList:{add(){},remove(){}},setAttribute(k,v){this[k]=v},dataset:{},replaceChildren(){this.children=[]},append(e){this.children.push(e)},getBoundingClientRect(){return {bottom:94,top:id==='foot'?790:665}}},fr,now=0,rendered=0,results=[];
T.WebGLRenderer=class{domElement=cv;setPixelRatio(){}setSize(){}render(s,c){c.updateMatrixWorld();rendered++}};
const doc={documentElement:{},getElementById:get,body:{append(){}},createElement:()=>get(Math.random())};
let s=code.replace(/const raw=Uint8Array[^]*?\.arrayBuffer\(\)\),len=/,'const d=unpack(s),len=').replace("})().catch(e=>{document.getElementById('title').textContent='Open in a current WebGL browser';console.error(e)})",'return {models,pose,spans,select,drive,scene,cam,get:()=>[model,time,playing,id]}})()')
let api=await new Function('THREE','window','document','innerHeight','innerWidth','devicePixelRatio','performance','requestAnimationFrame','cancelAnimationFrame','location','assets','unpack','return '+s.trim())(T,win,doc,844,390,1,{now:()=>now},f=>{fr=f;return 1},()=>fr=null,{hash:''},assets,unpack)
let tick=()=>{now+=40;let f=fr;fr=null;f?.(now)};
for(let i=0;i<3;i++){
 api.select(i);get('actions').onclick();let root=api.models[i]
 const p=root.userData.parts;
 for(let j=0;j<api.spans[i].length;j++){
 get('row').children[j].onclick();let n=0,min=Infinity,peak=0,closed=false,rotated=false;
 while(fr&&n++<310){tick();
 if(i===2){
  peak=Math.max(peak,root.position.y);
  for(let side of [-1,1]){
   const rotor=p['rotor'+side];
   const center=new T.Vector3(side*2.478,3.021,0);
   assert(center.clone().applyMatrix4(rotor.matrix).distanceTo(center)<1e-5);
   if(Math.abs(rotor.quaternion.z)>.4)rotated=true;
   for(let jaw of [-1,1]){
    const piece=p['jaw'+side+'_'+jaw],axis=new T.Vector3(side*1.764+jaw*.247,1.415,3.087);
    assert(axis.clone().applyMatrix4(piece.matrix).distanceTo(axis)<1e-5);
    if(piece.quaternion.y*jaw<-.01)closed=true
   }
  }
 }
 for(let o of Object.values(p)){if(!o.matrixWorld.elements.every(Number.isFinite))throw Error(o.name);if(o.name.endsWith('Foot')){let v=new T.Vector3().applyMatrix4(o.matrixWorld);min=Math.min(min,v.y)}}}
 if(api.get()[2]||Math.abs(api.get()[1]-api.spans[i][j])>.001)throw Error('timing')
 if(i===2){
  assert(peak>.35 && rotated);
  assert.equal(closed,j===2);
  assert(root.position.y<.0001 && Math.abs(root.position.x)<.0001);
  assert(Math.abs(root.position.z-(j===1?12:0))<.001)
 }
 results.push([i,j,n,i===2?'n/a':min.toFixed(3),root.position.z.toFixed(2),root.rotation.y.toFixed(2)])
 get('lang').onclick();assert.equal(doc.documentElement.lang,'zh-Hant');get('lang').onclick();get('replay').onclick();tick();get('play').onclick();get('rate').onclick();get('seek').oninput({target:{value:500}});get('rate').onclick();get('rate').onclick()
 }
 get('drive').onclick();for(let key of ['KeyW','KeyA','KeyS','KeyD']){win.onkeydown({code:key,key:'x',preventDefault(){}});for(let k=0;k<21;k++)tick();win.onkeyup({code:key});for(let k=0;k<12;k++)tick()}
 get('inspect').onclick();if(root.position.length()>1e-5)throw Error("reset")
}
if(rendered<1000||results.length!==11||results.some(r=>Number(r[3])<-.01))throw Error('Invalid pose');
console.table(results);console.log('Passed',rendered,'mock renders')
})().catch(err=>{console.error(err); process.exitCode=1});