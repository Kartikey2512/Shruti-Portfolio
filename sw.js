// CPU path for clients without WebGL2. Orthographic projection allows affine UV interpolation.
import {Matrix4} from 'three';
export function cpuRenderer(canvas,texture){
 const ctx=canvas.getContext('2d'),source=document.createElement('canvas');
 const size=source.width=source.height=texture.width,src=source.getContext('2d');
 src.drawImage(texture,0,0);
 const texels=new Uint32Array(src.getImageData(0,0,size,size).data.buffer);
 let width,height,frame,pix,depth;
 const m=new Matrix4(),view=new Matrix4(),p=new Float32Array(120000);
 function setSize(w,h){
  width=canvas.width=Math.min(Math.max(w,canvas.clientWidth*1.55),1150)|0;height=canvas.height=Math.round(h/w*width);
  frame=ctx.createImageData(width,height);pix=new Uint32Array(frame.data.buffer);depth=new Float32Array(pix.length)
 }
 function paint(obj){
  const g=obj.geometry,vs=g.attributes.position.array,uv=g.attributes.uv.array,idx=g.index.array;
  const e=m.multiplyMatrices(view,obj.matrixWorld).elements;
  for(let k=0;k<vs.length;k+=3){
   const x=vs[k],y=vs[k+1],z=vs[k+2];
   p[k]=(e[0]*x+e[4]*y+e[8]*z+e[12]+1)*width*.5;
   p[k+1]=(1-e[1]*x-e[5]*y-e[9]*z-e[13])*height*.5;
   p[k+2]=e[2]*x+e[6]*y+e[10]*z+e[14]
  }
  for(let i=0;i<idx.length;i+=3){
   const a=idx[i]*3,b=idx[i+1]*3,c=idx[i+2]*3;
   const x=p[a],y=p[a+1],z=p[a+2],dx=p[b]-x,dy=p[b+1]-y,ex=p[c]-x,ey=p[c+1]-y;
   const det=dx*ey-ex*dy;if(det>=-.001)continue;
   const xl=Math.max(0,Math.ceil(Math.min(x,p[b],p[c]))),xr=Math.min(width-1,Math.floor(Math.max(x,p[b],p[c]))),
   yl=Math.max(0,Math.ceil(Math.min(y,p[b+1],p[c+1]))),yr=Math.min(height-1,Math.floor(Math.max(y,p[b+1],p[c+1])));
   if(xl>xr||yl>yr)continue;
   const u=uv[idx[i]*2],v=uv[idx[i]*2+1],du=uv[idx[i+1]*2]-u,dv=uv[idx[i+1]*2+1]-v,eu=uv[idx[i+2]*2]-u,ev=uv[idx[i+2]*2+1]-v;
   const dz=p[b+2]-z,ez=p[c+2]-z,inv=1/det;
   for(let r=yl;r<=yr;r++){
    const oy=r-y;
    for(let l=xl;l<=xr;l++){
     const ox=l-x, s=(ox*ey-oy*ex)*inv,t=(oy*dx-ox*dy)*inv;
     if(s<-.0001||t<-.0001||s+t>1.0001)continue;
     const j=r*width+l,q=z+s*dz+t*ez;
     if(q>=depth[j])continue;
     depth[j]=q;
     const U=(u+du*s+eu*t)*size/65536,V=(65535-v-dv*s-ev*t)*size/65536;
     pix[j]=texels[(V|0)*size+(U|0)]
    }
   }
  }
 }
 return {setSize,render(scene,camera){
  scene.updateMatrixWorld();camera.updateMatrixWorld();view.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
  depth.fill(2);pix.fill(0);scene.children.forEach(paint);ctx.putImageData(frame,0,0)
 }}
}
