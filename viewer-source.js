import {cpuRenderer} from './sw.js';
import * as T from 'three';
const host=document.querySelector('#scene'),canvas=host.querySelector('canvas'),hint=document.querySelector('.hint span');
const reduced=matchMedia('(prefers-reduced-motion:reduce)');
const height=7.97*870/1100, camera=new T.OrthographicCamera(-3.985,3.985,height/2,-height/2,.1,40);
const world=new T.Scene(),home=.469,tau=2*Math.PI;
let az=home,target=home,el=.35,tilt=.35,drag=null,over=0,visible=false,raf=0,prev=0,spinTimer;
async function start(){
 const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,powerPreference:'low-power'});
 const [buf,map]=await Promise.all([
  fetch('desk.bin').then(r=>new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),
  new T.TextureLoader().loadAsync('studio.webp')]);
 const renderer=gl?new T.WebGLRenderer({canvas,context:gl,alpha:true,antialias:true}):cpuRenderer(canvas,map.image);
 map.colorSpace=T.SRGBColorSpace;map.anisotropy=gl?Math.min(4,renderer.capabilities.getMaxAnisotropy()):1;
 const mat=new T.MeshBasicMaterial({map,side:T.FrontSide});
 // Quantized XYZ and UV coordinates, followed by triangle indices for each group.
 let idle=0;let offset=0;
 function read(){
  const [n,m]=new Uint32Array(buf.slice(offset,offset+8));offset+=8;
  const a=new Int16Array(buf,offset,n*5);offset+=n*10;
  const xyz=new Float32Array(n*3),uv=new Uint16Array(n*2);
  for(let i=0;i<n;i++){for(let j=0;j<3;j++)xyz[i*3+j]=a[i*5+j]/6000;uv[i*2]=a[i*5+3];uv[i*2+1]=a[i*5+4]}
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.BufferAttribute(xyz,3));g.setAttribute('uv',new T.BufferAttribute(uv,2,true));
  g.setIndex(new T.BufferAttribute(new Uint16Array(buf,offset,m),1));offset+=m*2;
  const obj=new T.Mesh(g,mat);world.add(obj);return obj
 }
 const computer=read(),stars=read(),eyes=read();
 eyes.geometry.translate(0,-2.31,0);eyes.position.y=2.31;
 function resize(){
  const w=Math.min(1440,Math.round(host.clientWidth*Math.min(devicePixelRatio,2)));
  renderer.setSize(w,Math.round(w*870/1100),false);wake()
 }
 function wake(){if(!raf&&visible)raf=requestAnimationFrame(draw)}
 function draw(t){
  raf=0;if(!visible)return;
  const dt=Math.min((t-prev)/1000,.05);prev=t;
  const still=reduced.matches;
  const k=still?1:1-Math.exp(-dt*(drag?17:7.8));
  az+=(target+over-az)*k;el+=(tilt-el)*k;
  const blink=t%5200;
  eyes.scale.y=still?1:1-.92*Math.max(0,1-Math.abs(blink-2700)/115);
  stars.position.y=still?0:Math.sin(t*.0018)*.07;
  stars.rotation.y=still?0:Math.sin(t*.001)*.024;
  camera.position.set(Math.sin(az)*Math.cos(el)*16,1.84+Math.sin(el)*16,.05+Math.cos(az)*Math.cos(el)*16);
  camera.zoom=1/(1+Math.max(0,el-.36)*.65+Math.max(0,Math.abs(Math.sin(az))-.5)*.165);
  camera.updateProjectionMatrix();
  camera.lookAt(0,1.84,.05);
  renderer.render(world,camera);host.classList.add('ready');
  if(!still){
   if(gl||drag||Math.abs(az-target-over)>.001||Math.abs(el-tilt)>.001)wake();
   else if(!idle)idle=setTimeout(()=>{idle=0;wake()},98);
  }
 }
 new ResizeObserver(resize).observe(host);resize();
 new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;wake()}).observe(host);
 reduced.onchange=wake;
 function reset(){target=home+tau*Math.round((az-home)/tau);tilt=.35;over=0;wake()}
 function spin(){
  if(reduced.matches){target+=.55;wake();return}
  const dest=target+tau;let t0;
  function tick(t){t0??=t;const x=Math.min(1,(t-t0)/2100);target=dest-tau*(1-x*x*(3-2*x));wake();if(x<1)spinTimer=requestAnimationFrame(tick)}
  spinTimer=requestAnimationFrame(tick)
 }
 host.onpointerdown=e=>{if(!e.isPrimary||e.button!==0)return;cancelAnimationFrame(spinTimer);host.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,a:az,b:el,dist:0};over=0;wake()};
 host.onpointermove=e=>{
  if(!e.isPrimary)return;
  if(drag){
   const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
   drag.dist=Math.max(drag.dist,Math.hypot(dx,dy));
   target=drag.a-dx*5.2/host.clientWidth;tilt=T.MathUtils.clamp(drag.b+dy/host.clientHeight*.85,.14,.66)
  }else if(!reduced.matches&&e.pointerType==='mouse'){over=(e.clientX-host.getBoundingClientRect().left)/host.clientWidth*.16-.08}
  wake()
 };
 host.onpointerleave=()=>{over=0;wake()};
 host.onpointerup=e=>{if(!e.isPrimary||!drag)return;const tap=drag.dist<5;drag=null;if(tap)spin();wake()};
 host.onpointercancel=()=>{drag=null;wake()};
 host.ondblclick=()=>{cancelAnimationFrame(spinTimer);reset()};
 host.onkeydown=e=>{
  if(!['ArrowLeft','ArrowRight','Enter',' ','Home'].includes(e.key))return;
  e.preventDefault();cancelAnimationFrame(spinTimer);
  if(e.key==='Home')reset();else if(e.key.startsWith('Arrow'))target+=e.key==='ArrowLeft'?.36:-.36;else spin();wake()
 };
 canvas.onwebglcontextlost=()=>{visible=false;fallback()};
}
function fallback(){
 host.classList.remove('ready');host.removeAttribute('tabindex');host.removeAttribute('aria-label');host.style.cursor='default';hint.parentElement.hidden=true;hint.parentElement.style.display='none'
}
start().catch(e=>{console.warn(e.message);fallback()});
