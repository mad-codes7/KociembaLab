import {describe,it,expect} from 'vitest';
import {faces,solved,moves,turn,inverse} from './cube';
import {classify,rotateFace,assemble,scanOrder,hsv,RGB,Face} from './scanColors';
describe('cube geometry',()=>{
 for(const m of moves)it('inverts '+m,()=>expect(turn(turn(solved,m),inverse(m))).toBe(solved));
 for(const f of faces)it('four turns '+f,()=>expect([f,f,f,f].reduce(turn,solved)).toBe(solved));
 it('preserves sticker counts',()=>{const s=moves.reduce(turn,solved);for(const f of faces)expect(s.split(f).length-1).toBe(9)});
});
describe('scanner',()=>{
 const refs:Record<Face,RGB>={U:[245,245,245],R:[215,30,25],F:[20,165,45],D:[240,210,20],L:[245,110,20],B:[25,65,210]};
 for(const f of scanOrder)it('classifies '+f,()=>expect(classify(refs[f],refs).face).toBe(f));
 it('rotates clockwise',()=>expect(rotateFace([0,1,2,3,4,5,6,7,8])).toEqual([6,3,0,7,4,1,8,5,2]));
 it('assembles canonical face order',()=>expect(assemble(Object.fromEntries(scanOrder.map(f=>[f,Array(9).fill(f)])))).toBe(solved));
 it('rejects missing faces',()=>expect(()=>assemble({})).toThrow());
 it('converts red hue',()=>expect(hsv([255,0,0])).toEqual([0,1,1]));
});
