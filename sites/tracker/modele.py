"""Accueil et dossier : gabarits tires de la maquette validee."""
import datetime as D
NB="\u00a0"
L={'en':dict(home='Main.dc.html',file='File.dc.html',ohome='Accueil.dc.html',ofile='Dossier.dc.html'),
   'fr':dict(home='Accueil.dc.html',file='Dossier.dc.html',ohome='Main.dc.html',ofile='File.dc.html')}
T={}
def t(k,en,fr): T[k]={'en':en,'fr':fr}
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'textes.py'),encoding='utf-8').read())
def top(l,page):
    g=L[l]; o=g['o'+page]
    sw=(f'<b aria-current="true">EN</b><a href="{o}" hreflang="fr" lang="fr" aria-label="Version française">FR</a>' if l=='en' else f'<a href="{o}" hreflang="en" lang="en" aria-label="English version">EN</a><b aria-current="true">FR</b>')
    h='' if page=='home' else g['home']
    return f'''<header class="top"><div class="w"><a class="logo" href="{g['home']}"><span>#</span>VeVe Tracker</a><nav aria-label="{T['nav'][l]}"><a href="{h or '#numbers'}">{T['nav1'][l]}</a><a href="{h or '#lookup'}">{T['nav2'][l]}</a><a href="{g['file']}">{T['nav3'][l]}</a><a href="{h or '#service'}">{T['nav4'][l]}</a></nav><div class="lang">{sw}</div></div></header>'''
def foot(l): return f'''<footer><div class="w"><a class="logo" href="{L[l]['home']}"><span>#</span>VeVe Tracker</a><p style="max-width:52em">{T['foot'][l]}</p></div></footer>'''
def tuile(l,span,img,bg,k,alt,wh):
    return f'''<article class="po" style="grid-column:span {span};background:{bg}"><div class="im"><img src="img/{img}.webp" width="{wh[0]}" height="{wh[1]}" alt="{alt}"></div><div class="tx"><h3>{T[k+'h'][l]}</h3><p>{T[k+'p'][l]}<strong>{T[k+'s'][l]}</strong></p></div></article>'''
def scene(n):
    ep=''.join(f'<span style="transform:scale({1-k*.0085:.4f})">{n}</span>' for k in range(12,0,-1))
    return f'''<div class="stage" aria-hidden="true"><div class="num" style="font-size:{'{{fs}}' if '{' in n else '30.36cqw'}">{ep}<i>{n}</i><b>{n}</b></div><img class="f" src="img/feu.webp" alt="" style="opacity:{{{{fo}}}}"><canvas ref="{{{{cv}}}}" width="1400" height="790"></canvas><img class="v" src="img/voiture.webp" alt=""></div>'''
d0=D.date(2025,11,1)
def zig(l):
    a=[(2025,11,28),(2025,12,29),(2026,1,10),(2026,1,25),(2026,2,2),(2026,3,5),(2026,3,30),(2026,4,6),(2026,4,15),(2026,5,3),(2026,5,7),(2026,5,22),(2026,6,22),(2026,7,4),(2026,7,14)]
    b=[(2025,12,8),(2026,1,9),(2026,1,25),(2026,2,1),(2026,2,13),(2026,3,21),(2026,4,1),(2026,4,10),(2026,5,3),(2026,5,5),(2026,5,22),(2026,6,11),(2026,7,4),(2026,7,14)]
    X=lambda d:150+(D.date(*d)-d0).days/262*1080
    hi,lo=70,210; p=f'M150 {lo}'
    for i,x in enumerate(a):
        p+=f'H{X(x):.0f}V{hi}'
        if i<len(b): p+=f'H{max(X(b[i]),X(x)+2):.0f}V{lo}'
    p+='H1230'
    ms=T['mois'][l]; tk=''
    for i,(y,m) in enumerate([(2025,11),(2025,12)]+[(2026,m) for m in range(1,8)]):
        x=X((y,m,1)); tk+=f'<line x1="{x:.0f}" y1="238" x2="{x:.0f}" y2="250" stroke="#8c7486" stroke-width="2"/><text x="{x+8:.0f}" y="258" font-size="17" fill="#5d4148">{ms[i]}</text>'
    dots=''.join(f'<circle cx="{X(x):.0f}" cy="{hi}" r="7" fill="#d94e00"/>' for x in a)
    return f'''<div class="zig" tabindex="0" role="group" aria-label="{T['zigl'][l]}"><svg viewBox="0 0 1250 275" role="img" aria-label="{T['ziga'][l]}" font-family="Sofia Sans,Arial,sans-serif"><rect x="150" y="44" width="1080" height="52" fill="#ffd3b3"/><rect x="150" y="184" width="1080" height="52" fill="#d8cce0"/><text x="0" y="77" font-size="20" font-weight="800" fill="#241018">{T['zig1'][l]}</text><text x="0" y="217" font-size="20" font-weight="800" fill="#241018">{T['zig2'][l]}</text><path d="{p}" fill="none" stroke="#241018" stroke-width="4" stroke-linejoin="round"/>{dots}{tk}</svg></div>'''
def home(l):
    g=L[l];x=lambda k:T[k][l]
    return f'''{top(l,'home')}
<section class="hero">{scene('{{shown}}')}<div class="w" style="width:100%"><div class="in"><h1>{x('h1')}</h1><p>{x('hp')}</p>
<div class="type"><label for="num">{x('hl')}</label><input id="num" type="text" inputmode="numeric" maxlength="5" autocomplete="off" value="{{{{n}}}}" onInput="{{{{set}}}}"><p aria-live="polite"><b>{{{{r1}}}}</b>{{{{r2}}}}</p></div>
<div class="chips" role="group" aria-label="{x('hc')}"><button type="button" onClick="{{{{p88}}}}">88</button><button type="button" onClick="{{{{p1885}}}}">1885</button><button type="button" onClick="{{{{p1955}}}}">1955</button><button type="button" onClick="{{{{p2015}}}}">2015</button><button type="button" onClick="{{{{p1985}}}}">1985</button></div>
</div></div></section>
<main><section class="sec" id="numbers"><div class="w"><div class="head"><h2>{x('nh')}</h2><p class="lead">{x('np')}</p></div>
<div class="wall">
{tuile(l,7,'s1962','#1a0b33','p1','Spider-Man, 1962',(1480,1160))}
{tuile(l,5,'s1963','#1c060c','p2','Iron Man, 1963',(1080,1160))}
{tuile(l,5,'s1939','#0a0c11','p4','Batman, 1939',(1080,1160))}
{tuile(l,7,'s007','#05180f','p5','Aston Martin DB5, 007',(1480,1160))}
{tuile(l,7,'s1977','#070b2e','p3','R2-D2, 1977',(1480,1160))}
<a class="po" href="#service" style="grid-column:span 5;background:#1b0818"><div class="im"><img src="img/svous.webp" width="1080" height="1160" alt=""></div><div class="tx"><h3>{x('p6h')}</h3><p>{x('p6p')}</p></div></a>
</div></div></section>
<section class="six"><div class="w sec top6" style="padding-bottom:0"><div class="head"><h2>{x('sh')}</h2><p class="lead">{x('sp')}</p></div>
<div class="route"><span class="wa">0xcdcc…5e2a</span><span>{x('sr')}</span><span class="wa">0xc0ea…721e</span></div></div>
<div class="road">
<figure><div class="ph" role="img" aria-label="DeLorean 1985"></div><figcaption><time>03:47:30</time>{x('s1')}</figcaption></figure>
<figure><div class="ph" role="img" aria-label="DeLorean 88" style="background-position:0 0,0 0,50% 100%"></div><figcaption><time>03:52:30</time>{x('s2')}</figcaption></figure>
<figure><div class="ph" role="img" aria-label="DeLorean 1985" style="background-position:0 0,0 0,100% 100%"></div><figcaption><time>03:53:30</time>{x('s3')}</figcaption></figure></div>
<div class="bot"><div class="w" style="padding-top:20px;padding-bottom:clamp(64px,6.4vw,96px)"><div class="cols"><div><h3>{x('c1h')}</h3><p>{x('c1p')}</p></div><div><h3>{x('c2h')}</h3><p>{x('c2p')}</p></div><div><h3>{x('c3h')}</h3><p>{x('c3p')}</p></div></div></div></div></section>
<section class="sec" id="lookup"><div class="w"><div class="head"><h2>{x('dh')}</h2><p class="lead">{x('dp')}</p></div>
<div class="dots" tabindex="0" role="group" aria-label="{x('da')}"><div><img src="img/dots.webp" alt="{x('da')}"><span class="pin" aria-hidden="true" style="left:{{{{px}}}};top:{{{{py}}}}"></span></div></div>
<div class="key"><span><i style="border:2px solid #a98a96"></i>{x('k0')}</span><span><i style="background:#8e3555"></i>{x('k1')}</span><span><i style="background:#ff7a1f"></i>{x('k2')}</span><span><i style="background:#ffb450"></i>{x('k3')}</span><span><i style="background:#fff0d8"></i>{x('k4')}</span></div>
<div class="ask"><label>{x('dl')}<input type="text" inputmode="numeric" maxlength="5" value="{{{{n}}}}" onInput="{{{{set}}}}"></label><p class="ans" aria-live="polite"><b>{{{{r1}}}}</b>{{{{r2}}}}</p></div>
</div></section>
<section class="pale"><div class="w sec"><div class="head"><h2>{x('zh')}</h2><p class="lead">{x('zp')}</p></div>{zig(l)}<p class="lead" style="margin-top:30px">{x('zq')}</p></div></section>
<section class="svc" id="service"><div class="w sec"><div class="g"><div><h2>{x('vh')}</h2><p class="lead" style="margin-top:22px">{x('vp')}</p>
<ul><li><b>{x('v1')}</b>{x('v1p')}</li><li><b>{x('v2')}</b>{x('v2p')}</li><li><b>{x('v3')}</b>{x('v3p')}</li><li><b>{x('v4')}</b>{x('v4p')}</li></ul>
<div class="pay"><span class="big">{x('price')}</span><span>{x('delay')}</span></div><div class="pay"><a class="btn" href="#service">{x('vb')}</a><a href="{g['file']}" style="font-weight:700">{x('vs')}</a></div></div>
<div class="bk" aria-hidden="true"><div class="cv k1"><div class="big">Batman 1939</div></div><div class="cv k2"><div class="big">Spider-Man 1962</div></div><div class="cv k3"><div class="big">{x('b1')}</div><small>{x('b1p')}</small></div>
<div class="pg c2"><div class="big">{x('b2')}</div><ol><li><b>15 / 12 / 2021</b>{x('b2a')}</li><li><b>21 / 10 / 2022</b>{x('b2b')}</li><li><b>26 / 05 / 2023</b>{x('b2c')}</li><li><b>28 / 12 / 2025</b>{x('b2d')}</li></ol></div></div></div></div></section>
<section class="sec"><div class="w"><div class="head" style="margin-bottom:0"><h2>{x('wh')}</h2><div style="display:grid;gap:18px"><p class="lead">{x('wp')}</p><p class="lead">{x('wq')}</p></div></div></div></section></main>{foot(l)}'''
def pc(y,m,d): return (D.date(y,m,d)-D.date(2021,1,1)).days/(D.date(2027,1,1)-D.date(2021,1,1)).days*100
def bar(a,b,c,ink,tx): 
    w=pc(*b)-pc(*a); return f'<span style="left:{pc(*a):.2f}%;width:calc({w:.2f}% - 3px);background:{c};color:{ink}">{tx}</span>'
def fichier(l):
    g=L[l];x=lambda k:T[k][l]; N=(2026,12,23); H='repeating-linear-gradient(135deg,#5b3440 0 6px,#2c151c 6px 12px)'
    A,B,C='#ff7a1f','#fff0d8','#8e3555'
    row=lambda im,n,bars:f'<div class="gr"><figure><img src="img/{im}.webp" alt="">{n}</figure><div class="tr">{bars}</div></div>'
    yrs=''.join(f'<span style="left:{pc(y,1,1):.2f}%;color:#d9c5cb;padding:0">{y}</span>' for y in range(2021,2027))
    ev=''.join(f'<li><time>{T["e%dt"%i][l]}</time><div><h3>{T["e%dh"%i][l]}</h3><p>{T["e%dp"%i][l]}</p></div><small>{T["e%dr"%i][l]}</small></li>' for i in range(1,7))
    tb=''.join(f'<tr><td>{n}</td><td>{m[l]}</td><td>{s[l]}</td></tr>' for n,m,s in VOIS if n in('88','121','1989','1990'))
    eres=''.join(f'<figure><img src="img/e{n}.webp" width="1160" height="960" alt="DeLorean, {n}"><figcaption><h3>{T["er%s"%n][l]}</h3><p>{T["es%s"%n][l]}</p></figcaption></figure>' for n in('1885','1955','1985','2015'))
    return f'''{top(l,'file')}
<section class="fh">{scene("1985")}<div class="w" style="width:100%"><div class="in"><h1>{x('fh')}</h1><p style="margin-top:20px;font-size:21px">{x('fp')}</p></div></div></section>
<div class="facts"><div class="w"><dl><div><dt>{x('a1')}</dt><dd>1985 / 12{',' if l=='en' else NB}500</dd></div><div><dt>{x('a2')}</dt><dd>{x('a2v')}</dd></div><div><dt>{x('a3')}</dt><dd>{x('a3v')}</dd></div><div><dt>{x('a4')}</dt><dd>0xc0ea…721e</dd></div><div><dt>{x('a5')}</dt><dd>{x('a5v')}</dd></div></dl></div></div>
<main><section class="sec"><div class="w"><div class="head" style="margin-bottom:0"><h2>{x('gh')}</h2><p class="lead">{x('gp')}</p></div>
<div class="gt" tabindex="0" role="group" aria-label="{x('ga')}"><div><div class="gr" style="margin:0"><span></span><div class="tr" style="height:34px">{yrs}</div></div>
{row('delo',x('g1'),bar((2021,4,8),(2021,12,15),H,'#fff',x('gc'))+bar((2021,12,15),(2025,12,28),A,'#1c0a05','0xcdcc…5e2a')+bar((2025,12,28),N,B,'#1c0a05','0xc0ea…721e'))}
{row('hover',x('g2'),bar((2022,10,21),(2025,12,28),A,'#1c0a05','0xcdcc…5e2a')+bar((2025,12,28),N,B,'#1c0a05','0xc0ea…721e'))}
{row('hover',x('g3'),bar((2022,10,21),(2023,5,26),C,'#fff','0xeb37…ee40')+bar((2023,5,26),(2025,12,28),A,'#1c0a05','0xcdcc…5e2a')+bar((2025,12,28),N,B,'#1c0a05','0xc0ea…721e'))}</div></div>
<ol class="ev">{ev}</ol></div></section>
<section style="background:#0b0407"><div class="w sec" style="padding-bottom:48px"><div class="head" style="margin-bottom:0"><h2>{x('mh')}</h2><div style="display:grid;gap:16px"><p class="lead">{x('mp')}</p><p class="lead">{x('mq')}</p></div></div></div>
<div class="eras">{eres}</div></section>
<section class="pale"><div class="w sec"><div class="mean"><div><h2 style="font-size:clamp(48px,5.4vw,82px)">{x('nh2')}</h2><p class="lead" style="margin-top:22px">{x('np2')}</p></div><div class="tb" tabindex="0" role="group" aria-label="{x('mt')}"><table><thead><tr><th scope="col">{x('t1')}</th><th scope="col">{x('t2')}</th><th scope="col">{x('t3')}</th></tr></thead><tbody>{tb}</tbody></table></div></div></div></section>
<section class="svc"><div class="w sec"><div class="two"><div><h2 style="font-size:clamp(48px,5.4vw,82px)">{x('oh')}</h2><p class="lead" style="margin-top:22px">{x('op')}</p><p class="lead" style="margin-top:16px">{x('oq')}</p></div><div><h2 style="font-size:clamp(48px,5.4vw,82px)">{x('uh')}</h2><ul><li>{x('u1')}</li><li>{x('u2')}</li><li>{x('u3')}</li></ul></div></div></div></section>
<section class="go"><div class="w sec"><div class="head" style="margin:0"><div><h2>{x('zzh')}</h2></div><div><p class="lead">{x('zzp')}</p><a class="btn k" style="margin-top:24px" href="{g['home']}">{x('vb')}</a></div></div></div></section></main>{foot(l)}'''
def doc(l,title,body,js,h):
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sofia+Sans+Extra+Condensed:wght@900&amp;family=Sofia+Sans:wght@400;600;700;800&amp;display=swap">
<style>{CSS}</style>
</helmet>
<div class="vt" style="font-family:'Sofia Sans',Arial,sans-serif;color:#f6eef0;background:#160a0e">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":{h}}}}}'>
{js}
</script>
</body>
</html>
'''
