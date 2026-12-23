import http.server,threading,functools,os
from playwright.sync_api import sync_playwright
import sys
P={sys.argv[1]:sys.argv[2:]}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'],proxy={'server':os.environ['HTTPS_PROXY'],'bypass':'127.0.0.1'})
    for d,l in P.items():
        s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=f'/home/claude/kiosque/dist/{d}')); threading.Thread(target=s.serve_forever,daemon=True).start()
        for w in (1280,360):
            c=b.new_context(viewport={'width':w,'height':800},ignore_https_errors=True); g=c.new_page(); g.on('pageerror',lambda x:print('   ERR',x))
            for u in l:
                g.goto(f'http://127.0.0.1:{s.server_port}{u}',wait_until='domcontentloaded'); g.wait_for_timeout(500)
                o=g.evaluate('document.documentElement.scrollWidth-innerWidth')
                if o>0: print(d,u,w,'DEBORD',o, g.evaluate('''()=>[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1&&!e.closest('.table,svg,.liste')).slice(0,3).map(e=>e.tagName+'.'+e.className)'''))
                g.add_script_tag(path='/tmp/fonts/node_modules/axe-core/axe.min.js')
                r=g.evaluate('axe.run(document,{runOnly:["wcag2a","wcag2aa","wcag21aa","best-practice"]}).then(r=>r.violations.map(v=>[v.id,v.impact,v.nodes.length,v.nodes[0].target.join(" "),(v.nodes[0].any[0]||{}).message||""]))')
                for v in r: print(d,u,w,v[0],v[1],v[2],v[3][:80],v[4][:130])
        s.shutdown()
    b.close()
