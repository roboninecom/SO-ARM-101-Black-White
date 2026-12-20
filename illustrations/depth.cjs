// Orthographic depth test. Each input record is 3 projected vertices and a face id.
const fs=require('fs'), [w,h]=process.argv.slice(2).map(Number);
const z=new Float32Array(w*h).fill(-Infinity), out=new Int32Array(w*h);
const buf=fs.readFileSync(0), m=new Float32Array(buf.buffer,buf.byteOffset,buf.byteLength/4);
for(let i=0;i<m.length;i+=10){
 const x=m[i],y=m[i+1],d=m[i+2],u=m[i+3],v=m[i+4],p=m[i+6],q=m[i+7];
 const ax=u-x,ay=v-y,bx=p-x,by=q-y,det=ax*by-ay*bx;
 if(Math.abs(det)<1e-7)continue;
 const l=Math.max(0,Math.ceil(Math.min(x,u,p))),r=Math.min(w-1,Math.max(x,u,p));
 const b=Math.min(h-1,Math.max(y,v,q));
 for(let j=Math.max(0,Math.ceil(Math.min(y,v,q)));j<=b;j++){
  for(let k=l;k<=r;k++){
   const s=((k-x)*by-(j-y)*bx)/det,t=((j-y)*ax-(k-x)*ay)/det;
   if(s< -1e-6||t< -1e-6||s+t>1.000001)continue;
   const a=j*w+k,f=d+s*(m[i+5]-d)+t*(m[i+8]-d);
   if(f>z[a]){z[a]=f;out[a]=m[i+9]}
  }
 }
}
process.stdout.write(Buffer.from(out.buffer));
