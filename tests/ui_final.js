async page => {
 const root='C:/Users/ASUS/OneDrive/Desktop/PHP/PHPLab04/docs/evidence/';
 const base='http://localhost/PHPLab04/clubhub';
 await page.goto(base+'/'); await page.screenshot({path:root+'clubhub-home.png',fullPage:true});
 await page.goto(base+'/events'); await page.screenshot({path:root+'clubhub-events.png',fullPage:true});
 await page.setViewportSize({width:390,height:844});
 if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth)) throw new Error('Overflow');
 await page.screenshot({path:root+'clubhub-mobile.png',fullPage:false});
 await page.setViewportSize({width:1366,height:900});
 await page.goto('http://127.0.0.1:8041/config/config.php'); await page.screenshot({path:root+'clubhub-php-server-blocked.png',fullPage:true});
 await page.goto(base+'/');
 return 'Final local screens and document-root evidence captured';
}
