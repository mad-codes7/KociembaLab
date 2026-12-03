import {useEffect,useRef,useState} from 'react';
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {colors,geometry,normals,faces,dot,V} from './cube';
export type Motion={from:string;move:string;duration:number;id:number};
type Rig={scene:THREE.Scene;root:THREE.Group;pieces:Map<string,THREE.Group>;stickers:THREE.Mesh<THREE.PlaneGeometry,THREE.MeshStandardMaterial>[];pivot:THREE.Group;motion?:{start:number;duration:number;angle:number;axis:THREE.Vector3};selected:THREE.Group[]};
function settle(r:Rig){r.pivot.updateMatrixWorld(true);for(const piece of r.selected)r.root.attach(piece);r.selected=[];r.pivot.quaternion.identity();r.motion=undefined}
function paint(r:Rig,state:string){settle(r);for(const [key,piece] of r.pieces){piece.position.set(...key.split(',').map(Number) as V);piece.quaternion.identity()}r.stickers.forEach((s,i)=>s.material.color.set(colors[state[i]]||'#333333'))}
export default function Cube3D({state,motion}:{state:string;motion:Motion|null}){
 const host=useRef<HTMLDivElement>(null),rig=useRef<Rig|null>(null),latest=useRef(state),last=useRef(-1);
 const [error,E]=useState('');
 useEffect(()=>{
  const el=host.current;if(!el)return;
  let renderer:THREE.WebGLRenderer;
  try{renderer=new THREE.WebGLRenderer({antialias:true,alpha:true})}catch{E('WebGL is unavailable. Use the facelet editor instead.');return}
  renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.4;el.appendChild(renderer.domElement);
  const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(35,1,.1,100);camera.position.set(6,5,7.5);
  const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.enablePan=false;controls.minDistance=5;controls.maxDistance=15;controls.target.set(0,0,0);
  scene.add(new THREE.HemisphereLight(0xffffff,0x666666,2));
  const keyLight=new THREE.DirectionalLight(0xffffff,3);keyLight.position.set(5,8,6);keyLight.castShadow=true;keyLight.shadow.mapSize.set(1024,1024);scene.add(keyLight);
  const fill=new THREE.DirectionalLight(0xffffff,1.2);fill.position.set(-5,2,-4);scene.add(fill);
  const root=new THREE.Group(),pivot=new THREE.Group();scene.add(root);root.add(pivot);
  const pieces=new Map<string,THREE.Group>();const bodyGeo=new RoundedBoxGeometry(.94,.94,.94,3,.055);const bodyMat=new THREE.MeshStandardMaterial({color:0x111110,roughness:.48,metalness:.12});
  for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){if(x===0&&y===0&&z===0)continue;const g=new THREE.Group();g.position.set(x,y,z);const body=new THREE.Mesh(bodyGeo,bodyMat);body.castShadow=true;g.add(body);root.add(g);pieces.set([x,y,z].join(','),g)}
  const stickerGeo=new THREE.PlaneGeometry(.82,.82);
  const stickers=geometry.map(({p,n},i)=>{const material=new THREE.MeshStandardMaterial({color:colors[latest.current[i]],roughness:.4});const mesh=new THREE.Mesh(stickerGeo,material);const normal=new THREE.Vector3(...n);mesh.position.copy(normal).multiplyScalar(.474);mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),normal);pieces.get(p.join(','))!.add(mesh);return mesh});
  const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),new THREE.ShadowMaterial({opacity:.25}));floor.rotation.x=-Math.PI/2;floor.position.y=-1.6;floor.receiveShadow=true;scene.add(floor);
  const r:Rig={scene,root,pieces,stickers,pivot,selected:[]};rig.current=r;
  const resize=()=>{const w=Math.max(1,el.clientWidth),h=Math.max(1,el.clientHeight);renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix()};const observer=new ResizeObserver(resize);observer.observe(el);resize();
  let frame=0;const draw=(now:number)=>{if(r.motion){const m=r.motion,t=Math.min(1,(now-m.start)/m.duration),ease=t*t*(3-2*t);pivot.quaternion.setFromAxisAngle(m.axis,m.angle*ease);if(t===1)paint(r,latest.current)}controls.update();renderer.render(scene,camera);frame=requestAnimationFrame(draw)};frame=requestAnimationFrame(draw);
  return()=>{cancelAnimationFrame(frame);observer.disconnect();controls.dispose();scene.traverse(o=>{if(o instanceof THREE.Mesh){o.geometry.dispose();if(Array.isArray(o.material))o.material.forEach(m=>m.dispose());else o.material.dispose()}});renderer.dispose();renderer.domElement.remove();rig.current=null;last.current=-1}
 },[]);
 useEffect(()=>{latest.current=state;const r=rig.current;if(!r)return;
  if(motion&&last.current!==motion.id){last.current=motion.id;paint(r,motion.from);const n=normals[faces.indexOf(motion.move[0])];r.selected=[...r.pieces.entries()].filter(([k])=>dot(k.split(',').map(Number) as V,n)===1).map(([,v])=>v);r.selected.forEach(p=>r.pivot.attach(p));r.motion={start:performance.now(),duration:Math.max(80,motion.duration),axis:new THREE.Vector3(...n),angle:motion.move.endsWith('2')?-Math.PI:motion.move.endsWith("'")?Math.PI/2:-Math.PI/2}}else if(!r.motion)paint(r,state)
 },[state,motion]);
 return <div className="cube-viewport" ref={host} aria-label="Interactive 3D Rubik's Cube">{error&&<p role="alert">{error}</p>}<div className="viewport-hint">Drag to orbit · Scroll or pinch to zoom</div></div>
}
