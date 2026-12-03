export const faces='URFDLB';
export const solved=[...faces].map(f=>f.repeat(9)).join('');
export const colors:Record<string,string>={U:'#fafaf9',R:'#dc2626',F:'#16a34a',D:'#facc15',L:'#f97316',B:'#2563eb'};
export const moves=[...faces].flatMap(f=>[f,f+"'",f+'2']);
export type V=[number,number,number];
export const normals:V[]=[[0,1,0],[1,0,0],[0,0,1],[0,-1,0],[-1,0,0],[0,0,-1]];
const right:V[]=[[1,0,0],[0,0,-1],[1,0,0],[1,0,0],[0,0,1],[-1,0,0]];
const down:V[]=[[0,0,1],[0,-1,0],[0,-1,0],[0,0,-1],[0,-1,0],[0,-1,0]];
export const dot=(a:V,b:V)=>a.reduce((s,x,i)=>s+x*b[i],0);
function cross(a:V,b:V):V{return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]}
function rotate(v:V,n:V):V{const c=cross(n,v);return n.map((x,i)=>dot(v,n)*x-c[i]) as V}
export const geometry=normals.flatMap((n,f)=>Array.from({length:9},(_,i)=>({p:n.map((x,k)=>x+(i%3-1)*right[f][k]+(Math.floor(i/3)-1)*down[f][k]) as V,n})));
const key=(p:V,n:V)=>p.join(',')+'/'+n.join(',');
const lookup=new Map(geometry.map(({p,n},i)=>[key(p,n),i]));
export function turn(state:string,move:string){if(!moves.includes(move)||state.length!==54)throw Error('Invalid move or state');const axis=normals[faces.indexOf(move[0])];const count=move.endsWith('2')?2:move.endsWith("'")?3:1;const result=state.split('');geometry.forEach(({p,n},i)=>{if(dot(p,axis)!==1)return;for(let j=0;j<count;j++){p=rotate(p,axis);n=rotate(n,axis)}result[lookup.get(key(p,n))!]=state[i]});return result.join('')}
export const inverse=(m:string)=>m.endsWith('2')?m:m.endsWith("'")?m[0]:m+"'";
