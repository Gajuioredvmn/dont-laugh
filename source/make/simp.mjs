import fs from 'fs';import {MeshoptSimplifier as S} from 'meshoptimizer';
const [,,d,t,e,b]=process.argv;await S.ready;
const rd=p=>{const x=fs.readFileSync(p);return x.buffer.slice(x.byteOffset,x.byteOffset+x.length)};
const v=new Float32Array(rd(d+'/v')),f=new Uint32Array(rd(d+'/f'));
const [o]=S.simplify(f,v,3,Math.min(+t,f.length),+e,b==='1'?['LockBorder']:[]);fs.writeFileSync(d+'/o',Buffer.from(o.buffer,o.byteOffset,o.byteLength));
