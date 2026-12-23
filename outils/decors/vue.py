# vue.py domaine largeur hauteurmax page[=js] ...  -> /tmp/v/<i>.png
import sys,os,http.server,threading,functools
from playwright.sync_api import sync_playwright
dom,W,HM,pg=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:]
os.makedirs('/tmp/v',exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/kiosque/dist/'+dom)); threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],proxy={'server':os.environ['HTTPS_PROXY'],'bypass':'127.0.0.1'})
    c=b.new_context(viewport={'width':W,'height':900},ignore_https_errors=True)
    for i,x in enumerate(pg):
        u,_,j=x.partition('='); g=c.new_page(); g.on('console',lambda m:print('  !',m.text[:200]) if m.type=='error' else None); g.on('pageerror',lambda m:print('  !!',str(m)[:300]))
        g.goto(f'http://127.0.0.1:{sv.server_port}{u}',wait_until='load'); g.wait_for_timeout(1200)
        if j: g.evaluate(j); g.wait_for_timeout(1500)
        g.evaluate('async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0)}'); g.wait_for_timeout(700)
        h=g.evaluate('document.documentElement.scrollHeight'); print(i,u,'h',h,'debord',g.evaluate('document.documentElement.scrollWidth-innerWidth'))
        g.screenshot(path=f'/tmp/v/{i}.png',full_page=True,clip={'x':0,'y':0,'width':W,'height':min(h,HM)})
