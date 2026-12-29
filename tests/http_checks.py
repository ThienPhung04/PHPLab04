"""Integration checks. Uses throwaway qa users/events and cleans only those records."""
from pathlib import Path
import concurrent.futures, html, http.cookiejar, json, os, re, subprocess, urllib.error, urllib.parse, urllib.request, uuid

ROOT=Path(__file__).resolve().parents[1]
PHP=os.environ.get('LAB_PHP','C:/xampp/php/php.exe')
BASE=os.environ.get('LAB_BASE','http://localhost/PHPLab04/').rstrip('/')+'/'
RUN='qa'+uuid.uuid4().hex[:9]
RESULTS=[]; USERS=[]; EVENTS=[]; PRODUCTS=[]; ORDERS=[]

def check(name,expected,actual):
    assert actual==expected,(name,expected,actual)
    RESULTS.append(dict(test=name,expected=expected,actual=actual,result='PASS'))
    print('PASS '+name,flush=True)

def db(app,sql,params=()):
    env={**os.environ,'LAB04_APP':app}
    p=subprocess.run([PHP,str(ROOT/'tests/db_probe.php')],input=json.dumps(dict(sql=sql,params=list(params))),text=True,encoding='utf-8',capture_output=True,env=env,check=True)
    return json.loads(p.stdout)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args): return None

class Client:
    def __init__(self,app='clubhub'):
        self.app=app; self.jar=http.cookiejar.CookieJar()
        self.opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar),NoRedirect())
    def req(self,path='',data=None,files=None,method=None):
        headers={}; body=None
        if files:
            boundary='lab04'+uuid.uuid4().hex; chunks=[]
            for k,v in (data or {}).items(): chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
            for k,(name,content,mime) in files.items(): chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\nContent-Type: {mime}\r\n\r\n'.encode()+content+b'\r\n')
            chunks.append(f'--{boundary}--\r\n'.encode()); body=b''.join(chunks); headers['Content-Type']='multipart/form-data; boundary='+boundary
        elif data is not None: body=urllib.parse.urlencode(data).encode()
        request=urllib.request.Request(BASE+self.app+'/'+path.lstrip('/'),data=body,headers=headers,method=method)
        try: r=self.opener.open(request,timeout=20)
        except urllib.error.HTTPError as ex: r=ex
        text=r.read().decode('utf-8',errors='replace')
        assert not any(t in text for t in ['Warning:','Fatal error:','Notice:','Uncaught ']),(path,text[:500])
        return r.code,r.headers,text
    def token(self,path='login'):
        m=re.search(r'name="csrf_token" value="([^"]+)"',self.req(path)[2]); assert m,path
        return html.unescape(m[1])
    def login(self,user,password='Student@123'):
        token=self.token(); before=[c.value for c in self.jar]
        check(self.app+' login',303,self.req('login',dict(csrf_token=token,username=user,password=password))[0])
        check(self.app+' session rotated',True,before!=[c.value for c in self.jar])

def account(app,suffix):
    c=Client(app); name=RUN+suffix
    data=dict(csrf_token=c.token('register'),username=name,email=name+'@example.test',full_name='Sinh viên kiểm thử '+suffix,password='Student@123',password_confirm='Student@123',role='admin')
    check(app+' register',303,c.req('register',data)[0]); row=db(app,'SELECT * FROM users WHERE username=?',[name])['rows'][0]; USERS.append((app,row['id']))
    check(app+' ignores posted role','user',row['role']); check(app+' hash stored',True,row['password_hash'].startswith('$2y$')); c.login(name)
    return c,row['id']

def event_fixture(title,days=30,capacity=30,price=100000):
    row=db('clubhub','INSERT INTO events(title,description,category,location,start_at,capacity,price,created_by) VALUES(?,?,?,?,DATE_ADD(NOW(),INTERVAL ? DAY),?,?,1)',[RUN+' '+title,'Mô tả sự kiện kiểm thử hợp lệ.','academic','Hội trường thử nghiệm',days,capacity,price])
    eid=int(row['id']); EVENTS.append(eid); return eid

try:
    guest=Client(); listing=guest.req('events')[2]
    check('T01 upcoming six cards',6,listing.count('class="card"'))
    check('T01 past event absent',False,'Talkshow định hướng' in listing)
    check('T02 sport all filter',2,guest.req('events?category=sport&when=all')[2].count('class="card"'))
    check('T03 unknown category safe',6,guest.req('events?category=x%27%20OR%201=1')[2].count('class="card"'))
    check('array query safe',200,guest.req('events?category[]=x&sort[]=x&q[]=x')[0])
    check('literal injection finds zero',0,guest.req('events?q=%27%20OR%201=1')[2].count('class="card"'))
    check('search location',True,'Thư viện tầng 2' in guest.req('events?q=Th%C6%B0%20vi%E1%BB%87n')[2])
    check('paging retains params',True,'category=&amp;when=all&amp;sort=soonest&amp;page=2' in guest.req('events?when=all')[2])
    for bad in ['abc','999999','-1','1%20OR%201=1']:
        check('T04 bad event '+bad,404,guest.req('events/'+bad)[0])
    r=guest.req('events/1/delete'); check('T05 GET delete',405,r[0]); check('T05 Allow','POST',r[1]['Allow'])
    check('guest create login redirect',303,guest.req('events/create')[0])
    for path in ['config/config.php','database/schema.sql','app/models/Event.php','.git/config']:
        check('T16 XAMPP private '+path,True,guest.req(path)[0] in [403,404])
    a,aid=account('clubhub','a'); b,bid=account('clubhub','b')
    check('T06 student create 403',403,a.req('events/create')[0]); check('T06 student attendees 403',403,a.req('events/1/attendees')[0])
    check('missing CSRF 403',403,a.req('events/1/register',dict(ticket='standard'))[0])
    check('GET logout 405',405,a.req('logout')[0]); check('GET cancel 405',405,a.req('registrations/1/cancel')[0])
    admin=Client(); admin.login('admin','Admin@123')
    token=admin.token('events/create')
    bad=dict(csrf_token=token,title='ab',description='x',category='bad',location='x',start_at='2020-01-01T08:00',capacity='0',price='-5')
    r=admin.req('events',bad); check('T07 invalid form 422',422,r[0]); check('T07 seven errors',7,r[2].count('class="err"'))
    future=db('clubhub',"SELECT DATE_FORMAT(DATE_ADD(NOW(),INTERVAL 30 DAY),'%Y-%m-%dT%H:%i') AS date")['rows'][0]['date']
    data={**bad,'title':RUN+' uploaded','description':'Mô tả kiểm thử hợp lệ cho sự kiện.','category':'academic','location':'Hội trường A','start_at':future,'capacity':'30','price':'100000'}
    fake=(ROOT/'clubhub/sample-images/fake-image.jpg').read_bytes()
    check('T08 fake image rejected',422,admin.req('events',data,dict(image=('fake.jpg',fake,'image/jpeg')))[0])
    photo=(ROOT/'clubhub/sample-images/hackathon.jpg').read_bytes()
    check('oversize image rejected',422,admin.req('events',data,dict(image=('big.jpg',photo+b'0'*(3*1024*1024),'image/jpeg')))[0])
    r=admin.req('events',data,dict(image=('real.jpg',photo,'image/jpeg'))); check('create 303',303,r[0]); eid=int(r[1]['Location'].split('/')[-1]); EVENTS.append(eid)
    image=db('clubhub','SELECT image FROM events WHERE id=?',[eid])['rows'][0]['image']; check('random upload filename',True,bool(re.fullmatch('[a-f0-9]{32}\.jpg',image)))
    check('T09 early registration',303,a.req(f'events/{eid}/register',dict(csrf_token=a.token(),ticket='early',user_id=bid))[0])
    reg=db('clubhub','SELECT * FROM registrations WHERE event_id=?',[eid])['rows'][0]; check('T09 price_paid 80000',80000,reg['price_paid']); check('owner from session',aid,reg['user_id'])
    a.req(f'events/{eid}/register',dict(csrf_token=a.token(),ticket='early'))
    check('T11 duplicate no row',1,len(db('clubhub','SELECT * FROM registrations WHERE event_id=?',[eid])['rows']))
    check('T13 other user cancel 403',403,b.req(f'registrations/{reg["id"]}/cancel',dict(csrf_token=b.token()))[0])
    near=event_fixture('near',3); b.req(f'events/{near}/register',dict(csrf_token=b.token(),ticket='early'))
    check('T10 early unavailable no insert',0,len(db('clubhub','SELECT * FROM registrations WHERE event_id=?',[near])['rows']))
    unavailable=b.req(f'events/{near}')
    if 'không áp dụng' not in unavailable[2]: (ROOT/'docs/debug-response.html').write_text(unavailable[2],encoding='utf-8')
    check('T10 unavailable message',True,'không áp dụng' in unavailable[2])
    for target in [5,7]:
        before=len(db('clubhub','SELECT * FROM registrations WHERE event_id=?',[target])['rows']); b.req(f'events/{target}/register',dict(csrf_token=b.token(),ticket='standard'))
        check('T12 full/past '+str(target),before,len(db('clubhub','SELECT * FROM registrations WHERE event_id=?',[target])['rows']))
    edit={**data,'csrf_token':admin.token(),'capacity':'1'}
    check('T14 capacity below registered',422,admin.req('events/5',edit)[0])
    check('T15 delete existing registrations 303',303,admin.req(f'events/{eid}/delete',dict(csrf_token=admin.token()))[0]); check('T15 event remains',1,len(db('clubhub','SELECT id FROM events WHERE id=?',[eid])['rows']))
    check('past edit blocked',303,admin.req('events/7/edit')[0])
    edit={**data,'csrf_token':admin.token(),'price':'150000'}
    check('update price',303,admin.req(f'events/{eid}',edit)[0]); check('G02 snapshot unchanged',80000,db('clubhub','SELECT price_paid FROM registrations WHERE id=?',[reg['id']])['rows'][0]['price_paid'])
    check('attendees revenue',True,'80.000 đ' in admin.req(f'events/{eid}/attendees')[2])
    check('my events own row',True,RUN+' uploaded' in a.req('my-events')[2]); check('my events other hidden',False,RUN+' uploaded' in b.req('my-events')[2])
    check('owner cancellation',303,a.req(f'registrations/{reg["id"]}/cancel',dict(csrf_token=a.token()))[0]); check('cancel removed',0,len(db('clubhub','SELECT id FROM registrations WHERE id=?',[reg['id']])['rows']))
    check('event remains after forged ticket',303,b.req(f'events/{near}/register',dict(csrf_token=b.token(),ticket='hacked'))[0])
    check('unknown ticket no insertion',0,len(db('clubhub','SELECT id FROM registrations WHERE event_id=?',[near])['rows']))
    past=event_fixture('past cancellation',-1)
    pastreg=int(db('clubhub','INSERT INTO registrations(event_id,user_id,pricing,price_paid) VALUES(?,?,?,?)',[past,aid,'standard',100000])['id'])
    check('past cancellation blocked redirect',303,a.req(f'registrations/{pastreg}/cancel',dict(csrf_token=a.token()))[0])
    check('past cancellation retains row',1,len(db('clubhub','SELECT id FROM registrations WHERE id=?',[pastreg])['rows']))
    upload_dir=Path('C:/xampp/htdocs/PHPLab04/clubhub/public/uploads/events')
    check('edit replacement image',303,admin.req(f'events/{eid}',edit,dict(image=('replacement.jpg',photo,'image/jpeg')))[0])
    replaced=db('clubhub','SELECT image FROM events WHERE id=?',[eid])['rows'][0]['image']
    check('new image different',True,replaced!=image)
    check('old image deleted',False,(upload_dir/image).exists())
    check('new image present',True,(upload_dir/replaced).exists())
    check('delete unregistered event',303,admin.req(f'events/{eid}/delete',dict(csrf_token=admin.token()))[0])
    check('deleted DB row',0,len(db('clubhub','SELECT id FROM events WHERE id=?',[eid])['rows']))
    check('deleted photo cleaned',False,(upload_dir/replaced).exists())
    check('unknown registration 404',404,a.req('registrations/999999/cancel',dict(csrf_token=a.token()))[0])
    race=event_fixture('last seat',30,1)
    processes=[subprocess.Popen([PHP,str(ROOT/'tests/registration_worker.php'),str(race),str(uid)],stdout=subprocess.PIPE,stderr=subprocess.PIPE) for uid in [aid,bid]]
    outcomes=[json.loads(p.communicate(timeout=20)[0]) for p in processes]
    check('concurrent last seat one success',1,sum(r['ok'] for r in outcomes)); check('concurrent one row',1,len(db('clubhub','SELECT id FROM registrations WHERE event_id=?',[race])['rows']))
    # MiniShop sample routing, auth, CRUD and real checkout.
    mg=Client('minishop-mvc')
    for path,status in [('hello',200),('hello/An',200),('abc',404),('products/999999',404),('config/config.php',404)]: check('MiniShop '+path,status,mg.req(path)[0])
    check('MiniShop POST hello 405',405,mg.req('hello',{})[0]); check('MiniShop search mouse',1,mg.req('products?q=chu%E1%BB%99t')[2].count('class="card"'))
    ma,muid=account('minishop-mvc','m'); check('MiniShop user create403',403,ma.req('products/create')[0])
    mad=Client('minishop-mvc'); mad.login('admin','Admin@123')
    pd=dict(csrf_token=mad.token('products/create'),name=RUN+' product',price='350000',qty='3')
    check('MiniShop fake image reject',422,mad.req('products',pd,dict(image=('fake.jpg',fake,'image/jpeg')))[0])
    r=mad.req('products',pd,dict(image=('real.jpg',photo,'image/jpeg'))); check('MiniShop create',303,r[0]); pid=int(r[1]['Location'].split('/')[-1]); PRODUCTS.append(pid)
    ma.req('cart/add',dict(csrf_token=ma.token(),product_id=pid,qty=1))
    page=ma.req('checkout')[2]; check('MiniShop distinct payment fees',True,'15.000 đ' in page and 'phí 0 đ' in page)
    checkout=dict(csrf_token=ma.token(),receiver_name='Sinh viên kiểm thử',phone='0901234567',address='123 đường trường học',payment='bank')
    # Read the actual registered code, avoiding assumptions about the payment name.
    bank=re.search(r'name="payment" value="([^"]+)"[^>]*>\s*Chuyển khoản',page)
    if bank: checkout['payment']=bank[1]
    check('MiniShop bad checkout422',422,ma.req('checkout',{**checkout,'phone':'123'})[0])
    r=ma.req('checkout',checkout); check('MiniShop order303',303,r[0]); oid=int(r[1]['Location'].split('/')[-1]); ORDERS.append(oid)
    check('MiniShop stock decremented',2,db('minishop-mvc','SELECT qty FROM products WHERE id=?',[pid])['rows'][0]['qty'])
    other,oid_user=account('minishop-mvc','n'); check('MiniShop other order403',403,other.req(f'orders/{oid}')[0])
    mad.req(f'products/{pid}',{**pd,'price':'400000','qty':'2'}); check('MiniShop updated price',400000,db('minishop-mvc','SELECT price FROM products WHERE id=?',[pid])['rows'][0]['price'])
    check('MiniShop delete product',303,mad.req(f'products/{pid}/delete',dict(csrf_token=mad.token()))[0])
    check('MiniShop deleted DB row',0,len(db('minishop-mvc','SELECT id FROM products WHERE id=?',[pid])['rows']))
finally:
    for oid in ORDERS:
        db('minishop-mvc','DELETE FROM order_items WHERE order_id=?',[oid]); db('minishop-mvc','DELETE FROM orders WHERE id=?',[oid])
    for eid in EVENTS:
        rows=db('clubhub','SELECT image FROM events WHERE id=?',[eid])['rows']; db('clubhub','DELETE FROM registrations WHERE event_id=?',[eid]); db('clubhub','DELETE FROM events WHERE id=?',[eid])
        for row in rows:
            if row['image']:
                path=Path('C:/xampp/htdocs/PHPLab04/clubhub/public/uploads/events')/Path(row['image']).name
                if path.is_file(): path.unlink()
    for pid in PRODUCTS:
        rows=db('minishop-mvc','SELECT image FROM products WHERE id=?',[pid])['rows']; db('minishop-mvc','DELETE FROM products WHERE id=?',[pid])
        for row in rows:
            if row['image']:
                path=Path('C:/xampp/htdocs/PHPLab04/minishop-mvc/public/uploads/products')/Path(row['image']).name
                if path.is_file(): path.unlink()
    for app,uid in USERS: db(app,'DELETE FROM users WHERE id=?',[uid])

(ROOT/'docs/test-results.json').write_text(json.dumps(RESULTS,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'docs/TEST-RESULTS.md').write_text('# Kiểm tra HTTP và giao dịch\n\n| Kiểm tra | Expected | Actual | Kết quả |\n|---|---|---|---|\n'+'\n'.join('| '+r['test']+' | '+str(r['expected'])+' | '+str(r['actual'])+' | PASS |' for r in RESULTS),encoding='utf-8')
print(f'{len(RESULTS)} integration checks passed.')
