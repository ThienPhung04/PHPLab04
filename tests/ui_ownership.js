async page => {
 const base='http://localhost/PHPLab04/clubhub';
 const login=async user=>{
  await page.goto(base+'/login');
  await page.locator('input[name=username]').fill(user); await page.locator('input[name=password]').fill('Student@123');
  await page.getByRole('button',{name:'Đăng nhập',exact:true}).click();
 };
 await page.goto(base+'/');
 const logout=page.getByRole('button',{name:'Đăng xuất',exact:true}); if(await logout.count()) await logout.click();
 await login('student'); await page.goto(base+'/my-events');
 const cancelUrl=await page.locator('form[action$="/cancel"]').first().getAttribute('action');
 await page.getByRole('button',{name:'Đăng xuất',exact:true}).click();
 await login('binh');
 await page.locator('form[action$="/logout"]').evaluate((node,url)=>{node.action=url;},cancelUrl);
 await page.getByRole('button',{name:'Đăng xuất',exact:true}).click();
 if(!await page.getByText('Bạn không thể huỷ đăng ký của người khác.',{exact:true}).isVisible()) throw new Error('Expected owner 403');
 await page.screenshot({path:'C:/Users/ASUS/OneDrive/Desktop/PHP/PHPLab04/docs/evidence/clubhub-cancel-403.png',fullPage:true});
 await page.goto(base+'/'); await page.getByRole('button',{name:'Đăng xuất',exact:true}).click();
 return 'Real POST from user B to user A registration returned 403';
}
