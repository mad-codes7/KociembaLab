import React,{useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
const faces='URFDLB', solved=[...faces].map(f=>f.repeat(9)).join('');
const colors:Record<string,string>={U:'#fafaf9',R:'#dc2626',F:'#16a34a',D:'#facc15',L:'#f97316',B:'#2563eb'};
const moves=[...faces].flatMap(f=>[f,f+"'",f+'2']);
function App(){
 const [history,H]=useState([solved]),[index,I]=useState(0),[depth,D]=useState(20),[message,M]=useState('Ready'),[busy,B]=useState(false),[notation,N]=useState('');
 const state=history[index];
 const record=(s:string)=>{H([...history.slice(0,index+1),s]);I(index+1)};
 async function run(kind:string,move?:string){B(true);try{
 const res=await fetch(kind==='scramble'?'/api/scramble?depth='+depth:kind==='validate'?'/api/validate':'/api/turn',kind==='scramble'?undefined:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({state,moves:move?[move]:[]})});
 const data=await res.json();if(!res.ok)throw Error(JSON.stringify(data.detail));
 if(data.state)record(data.state);
 if(data.moves)N(data.moves.join(' '));else if(move)N(move);
 M(kind==='validate'?(data.valid?'Valid physical cube':data.reason):'State updated');
 }catch(e){M(String(e))}finally{B(false)}}
 return <div className="layout"><aside><strong>◈ KociembaLab</strong><small>RESEARCH WORKSPACE</small><a href="#studio">Cube engine</a><a href="#inspector">State inspector</a><small>Phase 1 / 4</small></aside><main><header><small>ALGORITHMIC RESEARCH / FOUNDATION</small><h1>Cube workspace</h1><p>Manipulate and validate a real cube state.</p></header><div className="grid"><section id="studio"><h2>Facelet studio</h2><div className="net">{[0,4,2,1,5,3].map((f,i)=><div key={f} className={'face face'+i}><small>{faces[f]}</small><div className="stickers">{state.slice(f*9,f*9+9).split('').map((c,j)=><span key={j} style={{background:colors[c]}}/>)}</div></div>)}</div><div className="actions"><button disabled={busy||index===0} onClick={()=>I(index-1)}>Undo</button><button disabled={busy||index===history.length-1} onClick={()=>I(index+1)}>Redo</button><button disabled={busy} onClick={()=>{record(solved);N('');M('Reset')}}>Reset</button></div></section><section><h2>Move controls</h2><div className="moves">{moves.map(m=><button disabled={busy} key={m} onClick={()=>run('turn',m)}>{m}</button>)}</div><label>Scramble length <input type="number" min="1" max="100" value={depth} onChange={e=>D(Number(e.target.value))}/></label><button className="primary" disabled={busy} onClick={()=>run('scramble')}>Generate scramble</button><button disabled={busy} onClick={()=>run('validate')}>Validate state</button><p role="status">{message}</p><code>{notation}</code></section><section id="inspector"><h2>State inspector</h2><code className="state">{state}</code><button onClick={()=>navigator.clipboard.writeText(state).catch(()=>M('Clipboard unavailable'))}>Copy state</button></section></div></main></div>
}
createRoot(document.getElementById('root')!).render(<App/>);