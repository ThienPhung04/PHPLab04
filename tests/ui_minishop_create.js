async page => {
 const root='C:/Users/ASUS/OneDrive/Desktop/PHP/PHPLab04/';
 const base='http://localhost/PHPLab04/minishop-mvc';
 await page.goto(base+'/');
 const logout=page.getByRole('button',{name:'Đăng xuất',exact:true}); if(await logout.count()) await logout.click();
 await page.goto(base+'/login');
 await page.locator('input[name=username]').fill('admin');
 await page.locator('input[name=password]').fill('Admin@123');
 await page.getByRole('button',{name:'Đăng nhập',exact:true}).click();
 await page.goto(base+'/products/create');
 await page.locator('input[name=name]').fill('Bàn phím minh chứng MVC');
 await page.locator('input[name=price]').fill('890000');
 await page.locator('input[name=qty]').fill('10');
 await page.locator('input[name=image]').setInputFiles(root+'minishop-mvc/sample-images/keyboard.jpg');
 await page.getByRole('button',{name:'Thêm sản phẩm',exact:true}).click();
 await page.screenshot({path:root+'docs/evidence/minishop-created.png',fullPage:true});
 await page.getByRole('button',{name:'Đăng xuất',exact:true}).click();
 await page.goto('http://localhost/PHPLab04/clubhub/');
 return 'MiniShop admin product with uploaded image created';
}
