import {test,expect} from '@playwright/test';
import {solved,turn,moves} from '../src/cube';
test('all frontend moves match backend',async({request})=>{
 let state=solved;
 for(const move of moves){const r=await request.post('/api/turn',{data:{state,moves:[move]}});expect(r.ok()).toBeTruthy();state=turn(state,move);expect((await r.json()).state).toBe(state)}
});
test('3D studio turn and verified solver playback',async({page})=>{
 await page.goto('/#studio');
 await expect(page.locator('.cube-viewport canvas')).toBeVisible();
 await page.getByRole('button',{name:'R',exact:true}).click();
 await expect(page.locator('#inspector .state')).toHaveText(turn(solved,'R'));
 await page.getByRole('button',{name:'Generate solution'}).click();
 await expect(page.getByRole('status')).toContainText('Verified solution ready');
 await page.getByRole('button',{name:'Play',exact:true}).click();
 await expect(page.locator('#inspector .state')).toHaveText(solved,{timeout:30000});
});
test('research comparison and CSV',async({page})=>{
 await page.goto('/#compare');
 await page.getByRole('button',{name:'Start comparison'}).click();
 await expect(page.getByText('5 / 5 executions',{exact:true})).toBeVisible({timeout:45000});
 await expect(page.getByRole('link',{name:'Export CSV'})).toBeVisible();
});
test('scanner image input and navigation',async({page})=>{
 await page.goto('/#scanner');
 await expect(page.getByRole('heading',{name:'Camera Scanner.'})).toBeVisible();
 await expect(page.locator('input[type=file]')).toBeVisible();
 await expect(page.getByRole('button',{name:'Validate, solve & open in 3D'})).toBeDisabled();
 await page.goto('/#explore');
 await expect(page.getByRole('heading',{name:'Overview.'})).toBeVisible();
 await expect(page.getByRole('link',{name:'Advanced Research',exact:true})).toHaveCount(0);
 await expect(page.getByRole('link',{name:'Algorithm Academy',exact:true})).toHaveCount(0);
 await page.goto('/#settings');
 await expect(page.getByRole('heading',{name:'Overview.'})).toBeVisible();
 await expect(page.getByRole('link',{name:'Settings',exact:true})).toHaveCount(0);
});