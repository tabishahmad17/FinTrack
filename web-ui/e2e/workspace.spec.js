import {test,expect} from '@playwright/test';
import {demoSeed,calculateDemo,monthName} from '../src/data.js';
test('demo: dashboard, CRUD, duplicate detection, filter, budget, analytics, reset',async({page})=>{
 let errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/');await page.getByRole('button',{name:'Explore demo'}).click();
 await expect(page.getByRole('heading',{name:'Financial overview'})).toBeVisible();
 await expect(page.getByText('32',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Add expense',exact:true}).click();
 const modal=page.getByRole('dialog');await modal.getByLabel('Category').fill('QA test');await modal.getByLabel('Description').fill('Fictional expense');await modal.getByLabel('Amount (₹)').fill('12.50');await modal.getByRole('button',{name:'Save expense'}).click();await expect(modal).not.toBeVisible();
 await page.getByRole('button',{name:'Transactions',exact:true}).click();await page.getByRole('textbox',{name:'Search expenses'}).fill('Fictional expense');await expect(page.getByText('Fictional expense',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Edit Fictional expense'}).click();await modal.getByLabel('Amount (₹)').fill('14.50');await modal.getByRole('button',{name:'Save changes'}).click();await expect(modal).not.toBeVisible();await expect(page.getByRole('cell',{name:'₹14.50',exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Delete Fictional expense'}).click();await modal.getByRole('checkbox').check();await modal.getByRole('button',{name:'Delete expense',exact:true}).click();await expect(modal).not.toBeVisible();await expect(page.getByText('Fictional expense',{exact:true})).not.toBeVisible();
 await page.getByRole('button',{name:'Budgets',exact:true}).click();await page.getByLabel('Amount (₹)').fill('25000');await page.getByRole('button',{name:'Save budget'}).click();await expect(page.getByText('Monthly budget saved',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Analytics',exact:true}).click();await expect(page.getByRole('heading',{name:'Month-over-month growth'})).toBeVisible();
 await page.getByRole('button',{name:'Reset demo'}).click();await page.getByRole('button',{name:'Dashboard',exact:true}).click();await expect(page.getByText('32',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Toggle color theme'}).click();await expect(page.locator('html')).toHaveAttribute('data-theme','dark');expect(errors).toEqual([]);
});
test('authentication and personal workspace use existing API contract (mocked)',async({page})=>{
 const d=calculateDemo(demoSeed(new Date(2026,11,19)));const calls=[],deleted=[];
 await page.route('**/api/**',async route=>{
  const req=route.request(),path=new URL(req.url()).pathname.replace('/api','');calls.push(path);
  const respond=(value,status=200)=>route.fulfill({status,json:value});
  if(path==='/auth/send-code')return respond({message:'Verification code sent.'});
  if(path==='/auth/register'){expect(req.postDataJSON()).toEqual({email:'demo@example.com',password:'test-password-123',otp:'123456'});return respond({message:'Account created',user_id:1},201);}
  if(path==='/auth/login')return respond({access_token:'mock-token',user:{email:'demo@example.com',user_id:1}});
  expect(req.headers().authorization).toBe('Bearer mock-token');
  if(path.startsWith('/budgets/')&&req.method()==='DELETE'){
   const month=path.split('/').pop();deleted.push(month);
   if(deleted.length===1)return respond({detail:'Database unavailable'},503);
   delete d.budgets[month];return respond({message:'Budget deleted successfully',month});
  }
  const map={'/expenses':d.expenses,'/budgets':d.budgets,'/analytics/statistics':d.stats,'/analytics/category':d.category,'/analytics/monthly':d.monthly,'/analytics/median':{median:d.median},'/analytics/growth':d.growth,'/auth/logout':{message:'Logout successful'}};
  if(path in map)return respond(map[path]);return respond({detail:'Not found'},404);
 });
 await page.goto('/');await page.getByRole('button',{name:'Personal workspace'}).click();await page.getByRole('button',{name:'Create account',exact:true}).click();
 await page.getByLabel('Email address').fill('demo@example.com');await page.getByRole('button',{name:'Send verification code'}).click();await page.getByLabel('Verification code').fill('123456');await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByLabel('Confirm password',{exact:true}).fill('test-password-123');await page.getByRole('button',{name:'Create account',exact:true}).last().click();
 await page.getByText('Account created. Sign in using your new password.').waitFor();await page.getByLabel('Password',{exact:true}).fill('test-password-123');await page.getByRole('button',{name:'Sign in',exact:true}).last().click();
 await expect(page.getByRole('heading',{name:'Spending trend'})).toBeVisible();expect(calls).toContain('/analytics/growth');
 await page.getByLabel('Chart date range').selectOption('3');await expect(page.getByText('Selected months',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Next transaction page'}).click();await expect(page.getByText('6–10 of 32 transactions')).toBeVisible();
 await page.getByRole('textbox',{name:'Filter recent transactions'}).fill('Metro pass');await expect(page.getByText('1–4 of 4 transactions')).toBeVisible();
 await page.getByRole('textbox',{name:'Search workspace'}).fill('Groceries');await page.getByRole('textbox',{name:'Search workspace'}).press('Enter');await expect(page.getByText('4 matching expenses')).toBeVisible();
 await page.getByRole('button',{name:'Budgets',exact:true}).click();
 const dec=page.getByRole('button',{name:'Delete budget for '+monthName('2026-12'),exact:true});
 await dec.click();const dialog=page.getByRole('dialog');await dialog.getByRole('button',{name:'Delete budget',exact:true}).click();
 await expect(dialog.getByText('Database unavailable',{exact:true})).toBeVisible();await dialog.getByRole('button',{name:'Cancel',exact:true}).click();await expect(dec).toBeVisible();
 await dec.click();await dialog.getByRole('button',{name:'Delete budget',exact:true}).click();
 await expect(dialog).not.toBeVisible();await expect(dec).not.toBeVisible();expect(deleted).toEqual(['2026-12','2026-12']);
 await expect(page.getByRole('button',{name:'Delete budget for '+monthName('2026-11'),exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Dashboard',exact:true}).click();await expect(page.getByText('32',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Sign out'}).click();await expect(page.getByRole('button',{name:'Explore demo'})).toBeVisible();
});
test('mobile dashboard fits viewport and menu works',async({page})=>{await page.setViewportSize({width:390,height:844});await page.goto('/');await page.getByRole('button',{name:'Explore demo'}).click();await expect(page.getByRole('heading',{name:'Financial overview'})).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);await page.getByRole('button',{name:'Open navigation'}).click();await page.getByRole('button',{name:'Budgets',exact:true}).click();await expect(page.getByRole('heading',{name:'Set a monthly budget'})).toBeVisible();});

test('password visibility toggles independently and resets across auth modes',async({page})=>{
 await page.goto('/');await page.getByRole('button',{name:'Personal workspace'}).click();
 const password=page.getByLabel('Password',{exact:true});
 await password.fill('example-password');await expect(password).toHaveAttribute('type','password');
 await page.getByRole('button',{name:'Show password',exact:true}).click();
 await expect(password).toHaveAttribute('type','text');await expect(password).toHaveValue('example-password');
 await page.getByRole('button',{name:'Hide password',exact:true}).click();await expect(password).toHaveAttribute('type','password');
 await page.getByRole('button',{name:'Create account',exact:true}).click();
 await password.fill('example-password');const confirm=page.getByLabel('Confirm password',{exact:true});await confirm.fill('example-password');
 await page.getByRole('button',{name:'Show confirm password',exact:true}).click();await expect(confirm).toHaveAttribute('type','text');await expect(password).toHaveAttribute('type','password');
 await page.getByRole('button',{name:'Show password',exact:true}).click();await expect(password).toHaveAttribute('type','text');
 await page.getByRole('button',{name:'Sign in',exact:true}).click();await expect(password).toHaveAttribute('type','password');await expect(password).toHaveValue('');
});

test('demo budget deletion can be cancelled and preserves other budgets and expenses',async({page})=>{
 await page.goto('/');await page.getByRole('button',{name:'Explore demo'}).click();
 await page.getByRole('button',{name:'Budgets',exact:true}).click();
 const buttons=page.getByRole('button',{name:/Delete budget for /});
 await expect(buttons).toHaveCount(4);
 const name=await buttons.first().getAttribute('aria-label'),target=page.getByRole('button',{name,exact:true});
 await target.click();const dialog=page.getByRole('dialog');
 await expect(dialog.getByText(/Your recorded expenses will not be deleted/)).toBeVisible();
 await dialog.getByRole('button',{name:'Cancel',exact:true}).click();await expect(target).toBeVisible();
 await target.click();await dialog.getByRole('button',{name:'Delete budget',exact:true}).click();
 await expect(dialog).not.toBeVisible();await expect(target).not.toBeVisible();await expect(buttons).toHaveCount(3);
 await page.getByRole('button',{name:'Dashboard',exact:true}).click();await expect(page.getByText('32',{exact:true})).toBeVisible();
});
