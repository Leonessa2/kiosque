import datetime as D, random
from commun import *
from donnees import NOM_RARETE

NOM = 'VeVe Coach'
SAVOIRS = [
    ('A waitlist drop starts at 8:00. When does the waitlist close?', ['7:00', '7:55', '8:00', '8:05'], 1, 'It closes five minutes before the drop. Join earlier: it opens twelve hours before.'),
    ('How many US dollars is one gem?', ['$0.10', '$1', '$10'], 1, 'One gem is one dollar. Since November 2025 a gem cannot be turned back into dollars.'),
    ('What does FA mean on a collectible?', ['First Appearance', 'Full Animation', 'Final Artwork'], 0, 'It is the first time a character appears on VeVe as a premium collectible.'),
    ('In a waitlist drop, who gets the pieces?', ['The fastest to click', 'A random draw', 'The largest collections'], 1, 'Places are drawn at random among those registered. Verified accounts come first.'),
    ('What do you need before you can sell on the VeVe Market?', ['A crypto wallet', 'A verified identity', 'Ten collectibles'], 1, 'Buying is open to everyone. Selling needs an identity check, which can take a while: do it early.'),
    ('In a blind box, when do you learn which version you have?', ['Before joining', 'After paying', 'One week later'], 1, 'The rarity and the copy number are drawn at random and shown once the purchase is complete.'),
    ('What is the floor of a piece?', ['The last sale', 'The lowest asking price', 'The store price'], 1, 'It is the cheapest copy on offer now. It says what a seller wants, not what a buyer paid.'),
    ('You are drawn in a waitlist but do nothing. What happens?', ['You are charged', 'You lose the place', 'It waits until tomorrow'], 1, 'The place goes back to the store a few minutes after the drop, where anyone can buy it.'),
]


def gabarit(s, adresse, corps):
    def l(u, t):
        return f'<a href="{u}"{" aria-current=page" if u == adresse else ""}>{t}</a>'
    return f'''<body>
<a class="saut" href="#contenu">Skip to content</a>
<header><div class="c"><a class="marque" href="/">VeVe Coach</a><nav aria-label="Main">{l('/', 'Seven days')}{l('/drill/', 'Daily drill')}{l('/drop-day/', 'Drop day')}</nav></div></header>
<main id="contenu">{corps}</main>
<footer><div class="c"><p>VeVe Coach is free training made by a collector. It is not run by VeVe or ECOMI. Names and pictures belong to their owners. Your progress stays in your browser. We teach how things work, not what to buy: nothing here is financial advice.</p><nav aria-label="Footer">{l('/legal/', 'Legal and privacy')}</nav></div></footer>
'''


def questions(d):
    h = random.Random(d.jour.isoformat())
    l = [p for p in d.objets if p['image'].endswith('webpFull.webp') and p['tirage'] and p['floor'] and p['floor'] >= 2 and p['date'] < d.jour - D.timedelta(30)]
    l.sort(key=lambda p: p['id'])
    pris = set()

    def paire(cle, rapport, maxi):
        while True:
            a, b = h.sample(l, 2)
            x, y = sorted((cle(a), cle(b)))
            if {a['id'], b['id'], a['marque'], b['marque']} & pris or a['marque'] == b['marque'] or not (x and rapport <= y / x <= maxi):
                continue
            pris.update((a['id'], b['id'], a['marque'], b['marque']))
            return a, b

    def carte(p):
        return {'t': p['nom'], 'i': p['image']}
    q = []
    a, b = paire(lambda p: p['tirage'], 2.5, 12)
    m, g = sorted((a, b), key=lambda p: p['tirage'])
    q.append({'q': 'Which one has fewer copies?', 'r': [carte(a), carte(b)], 'b': 0 if m is a else 1, 'e': f'{m["nom"]} ({NOM_RARETE[m["rarete"]]}) has {m["tirage"]:,} copies. {g["nom"]} ({NOM_RARETE[g["rarete"]]}) has {g["tirage"]:,}.'})
    a, b = paire(lambda p: p['floor'], 3, 15)
    m, g = sorted((a, b), key=lambda p: p['floor'])
    q.append({'q': 'Which one has the higher floor price today?', 'r': [carte(a), carte(b)], 'b': 0 if g is a else 1, 'e': f'{g["nom"]} starts at {argent(g["floor"])} with {g["tirage"]:,} copies; {m["nom"]} at {argent(m["floor"])} with {m["tirage"]:,}.'})
    p = h.choice([p for p in l if p['frais'] in ('8.5%', '4.5%', '5.5%', '2.5%') and p['floor'] >= 10 and p['id'] not in pris])
    pris.update((p['id'], p['marque']))
    f = float(p['frais'][:-1])
    prix = h.choice([20, 40, 50, 80, 120, 200])
    juste = prix * (1 - f / 100)
    faux = sorted({round(juste, 2), float(prix), round(prix * (1 - 0.10 if f != 10 else .85), 2)})
    q.append({'q': f'You sell “{p["nom"]}” for {prix} gems. The fee is {p["frais"]}. How many gems reach you?', 'r': [{'t': f'{v:g} gems'} for v in faux], 'b': faux.index(round(juste, 2)), 'e': f'{p["frais"]} of {prix} is {prix * f / 100:g}. It is taken from the seller, so {juste:g} gems are left.'})
    a, b = paire(lambda p: (p['date'] - D.date(2020, 9, 1)).days, 1.6, 6)
    v, r = sorted((a, b), key=lambda p: p['date'])
    q.append({'q': 'Which one was released first?', 'r': [carte(a), carte(b)], 'b': 0 if v is a else 1, 'e': f'{v["nom"]} came out on {date_en(v["date"])}, {r["nom"]} on {date_en(r["date"])}.'})
    t, rep, bon, ex = SAVOIRS[d.jour.toordinal() % len(SAVOIRS)]
    q.append({'q': t, 'r': [{'t': x} for x in rep], 'b': bon, 'e': ex})
    return q


def rendre(d):
    s = Site('coach', 'vevecoach.com', NOM, gabarit, theme='#1553c7')
    s.jour = d.jour
    # prochains drops avec une heure connue
    futurs = {}
    for x in d.drops:
        if x['heure_utc'] and x['date'] > d.jour - D.timedelta(1):
            t = D.datetime.combine(x['date'], D.time.fromisoformat(x['heure_utc']))
            if t > d.collecte:
                futurs.setdefault(t, {}).setdefault(x['marque'], []).append(x)
    futurs = sorted(futurs.items())
    n8 = [p for p in d.objets if p['floor'] and p['boutique'] and p['date'] < d.jour - D.timedelta(30)]
    sous = sum(p['floor'] < p['boutique'] for p in n8)
    ex = next(p for p in sorted(d.objets, key=lambda p: -(p['tirage'] or 0)) if p['floor'] and p['ath'] and p['licence'] == 'Marvel' and p['ath'] > 8 * p['floor'])

    jours = [
        ('Know the ground', 'Two shops, one currency.', 'By tonight you can tell the Store from the Market, and you know what a gem is.', '<h2>The Store and the Market</h2><p>The Store belongs to VeVe. New pieces arrive there at a fixed price: that is a drop. The Market belongs to collectors, who sell to each other at any price they like. The same piece can cost $10 in the Store on Sunday and $6 or $40 on the Market on Monday.</p><h2>Gems</h2><p>You pay in gems. One gem is one US dollar. Gems do not turn back into dollars, so never load more than you plan to spend.</p>', ['Open the app and find the Store, then the Market', 'Find the price of one piece in the Store and one on the Market', 'Set a monthly limit, in dollars, and write it down']),
        ('Read a piece', 'Rarity is a word, edition size is a number.', 'By tonight you look at the number of copies before the name of the rarity.', '<h2>The three lines that matter</h2><p>The <b>edition size</b> tells you how many copies exist. The <b>copy number</b> tells you which one is on sale. The <b>rarity</b>, from Common to Secret Rare, only ranks the versions of one release.</p><h2>Why it matters</h2><p>A Secret Rare can have 50 copies in one series and 2,000 in another. If you compare two pieces from different series, compare the sizes and forget the words.</p>', ['Pick three pieces and say how many copies exist without looking twice', 'Find a Common with fewer copies than a Secret Rare', 'Do today’s drill']),
        ('Read a price', 'An asking price is only a wish.', 'By tonight you can explain why a floor is not a value.', f'<h2>The floor</h2><p>The floor is the lowest price somebody asks. If nobody buys, it can stay there for a year. A price is solid when copies really change hands at it.</p><h2>The record high</h2><div class="ex"><p><b>{e(ex["nom"])}</b> reached {argent(ex["ath"])} on {date_en(D.date.fromisoformat(ex["ath_date"]))}. Its floor today is {argent(ex["floor"])}.</p></div><p>For pieces released before 2023, most records date from 2021 and 2022. They are history, not a target. Of the {len(n8):,} collectibles we can compare, {sous:,} now cost less than their original store price.</p>', ['Choose a piece and compare its floor with its store price', 'Open its recent sales in the app: how many this week?', 'Do today’s drill']),
        ('Choose your lane', 'A collection needs an edge.', 'By tonight you have one sentence that says what you collect.', '<h2>One sentence</h2><p>“Every Spider-Man under $20.” “Vehicles only.” “One piece per artist.” Any rule works, as long as it lets you say no. A rule protects you from buying everything on a busy Sunday.</p><h2>Finish something small</h2><p>A set of five pieces that you complete is more satisfying than fifty unrelated ones, and easier to show.</p>', ['Write your sentence', 'Find a set of six pieces or fewer that fits it', 'Remove from your wishlist everything that does not']),
        ('Learn the waitlist', 'It is a draw, not a race.', 'By tonight you know every step of a drop, to the minute.', '<h2>The timetable</h2><p>The waitlist opens <b>twelve hours before</b> the drop and closes <b>five minutes before</b>. You can join, leave and join again until then. At drop time, places are drawn at random. Accounts with a verified identity come first.</p><h2>If you are drawn</h2><p>A timer shows the few minutes you have to pay. Miss it and your place goes back to the Store, about seven minutes after the drop. That is also your second chance if you were not drawn: be on the Store page at that moment.</p><h2>Points</h2><p>Part of the places can be reserved for collectors who bid MCP points, the loyalty points of the app. You lose the points only if you win a place.</p>', ['Turn on notifications for drops', 'Start the identity check if you have not', 'Say the timetable out loud: 12 hours, 5 minutes, 7 minutes']),
        ('Trade on the Market', 'Patience beats speed.', 'By tonight you can work out what a sale leaves you.', '<h2>Buying</h2><p>Look at the five cheapest copies, not only the first. If the next ones cost nearly the same, there is no hurry. The hours after a drop are the most nervous: waiting a week is often cheaper, though never guaranteed.</p><h2>Selling</h2><p>The seller pays the fees: 2.5% for VeVe, plus the brand’s share. For Marvel the total is usually 8.5%.</p><div class="ex"><p>Sold at 40 gems with 8.5% in fees: 40 − 3.40 = <b>36.60 gems</b> for you.</p></div>', ['Work out what you would receive for a piece you like at 8.5%', 'Watch one piece for the day without buying it', 'Do today’s drill']),
        ('Race day', 'Do it once, calmly.', 'Tonight you take part in a drop, or you know exactly how you would.', '<h2>You are ready</h2><p>You know the shops, the numbers, the prices, your rule, the timetable and the fees. The rest is a checklist, and we keep one for you.</p><p><a class="btn" href="/drop-day/">Open the drop-day checklist</a></p><h2>And if you miss it?</h2><p>There is another drop next week, and the Market the next morning. A missed drop costs nothing. A rushed purchase does.</p>', ['Pick the next drop that fits your sentence, or decide to skip it', 'Go through the drop-day checklist', 'Do today’s drill and aim for five out of five']),
    ]
    lanes = ''.join(f'<li data-j="{i}"><a href="/day-{i}/"><strong>{j[0]}</strong><span>{j[1]}</span><em><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 9l5 5 9-11" fill="none" stroke="currentColor" stroke-width="3.2"/></svg>Done</em><b aria-hidden="true">{i}</b></a></li>' for i, j in enumerate(jours, 1))
    desc = 'A free seven-day programme to learn VeVe: the store, the market, editions, prices, waitlists and fees. Ten minutes a day, plus a daily drill.'
    s.page('/', 'VeVe Coach: ready for drop day in seven days', desc, f'''<div class="c depart"><h1>Ready for drop day in seven days</h1><div><p>Ten minutes a day, one lane at a time. You learn how VeVe works before you spend, and you test yourself on real pieces.</p></div></div>
<ol class="couloirs">{lanes}</ol><div class="c"><div class="avance" hidden><span></span><button type="button" id="zero">Start over</button></div>
<section class="duo"><div><h2>Five questions a day</h2><p>Two pieces, one question: which is rarer, which costs more, which came first? The pieces are real, the answers are measured, and the questions change every day.</p><a class="btn" href="/drill/">Do today’s drill</a></div><div><h2>A checklist for the day itself</h2><p>When the waitlist opens, when it closes, how long you have to pay, and what to do if you are not drawn. With the time of the next drop on your own clock.</p><a class="btn nu" href="/drop-day/">Prepare for the next drop</a></div></section></div>''', scripts=['app.js'], ld=[s.website(desc), {'@context': 'https://schema.org', '@type': 'Course', 'name': 'Ready for VeVe drop day in seven days', 'description': desc, 'provider': {'@type': 'Organization', 'name': NOM, 'url': 'https://vevecoach.com/'}, 'isAccessibleForFree': True, 'inLanguage': 'en', 'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'online', 'courseWorkload': 'PT10M'}, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'category': 'Free'}}])
    for i, (t, sous_t, but, texte, taches) in enumerate(jours, 1):
        tl = ''.join(f'<li><label><input type="checkbox" id="j{i}t{k}"><span>{x}</span></label></li>' for k, x in enumerate(taches))
        suite = f'<a class="btn nu" href="/day-{i + 1}/">Go to day {i + 1}</a>' if i < 7 else '<a class="btn nu" href="/drill/">Keep training</a>'
        s.page(f'/day-{i}/', f'Day {i}: {t} | VeVe Coach', f'{sous_t} {but} Day {i} of the free seven-day VeVe training.', f'<div class="c"><div class="jour"><div class="num" aria-hidden="true"><span>{i}</span></div><div><h1>{t}</h1><p class="but">{but}</p>{texte}<h2>Today’s exercises</h2><ul class="taches">{tl}</ul><div class="suite"><button class="btn" id="fini" type="button" data-j="{i}">Mark day {i} as done</button>{suite}</div></div></div></div>', scripts=['app.js'], ld=[s.fil(('Seven days', '/'), (f'Day {i}: {t}', f'/day-{i}/'))])
    s.json('/drill/today.json', questions(d))
    v = d.jour.strftime('%Y%m%d')
    s.page('/drill/', 'VeVe quiz of the day: five questions on real pieces', 'Which VeVe collectible is rarer? Which costs more? A new five-question quiz every day, built from the real catalogue.', f'<div class="c depart"><h1>Today’s drill</h1><p>Five questions for {date_en(d.jour, False)}. Trust your eye, then read the numbers.</p></div><div class="c"><div class="exo" data-q="/drill/today.json?v={v}"><p>Loading the questions. This page needs JavaScript.</p></div></div>', scripts=['app.js'], ld=[s.fil(('Seven days', '/'), ('Daily drill', '/drill/'))])

    if futurs:
        t, m = futurs[0]
        nom = max(m.items(), key=lambda x: len(x[1]))
        pieces = ', '.join(dict.fromkeys(e(x['nom']) for x in nom[1]))
        iso = t.isoformat() + 'Z'
        bloc = f'<section><h2>Next drop: {e(nom[0])}</h2><p>{pieces}. On <time id="drop" datetime="{iso}" data-t="{iso}">{date_en(t.date())}, {t:%H:%M} UTC</time>.</p><div class="compte" id="rebours" aria-hidden="true"></div><p>If it uses a waitlist, it opens <b id="ouvre">twelve hours before</b> and closes at <b id="ferme">five minutes before</b>. Check the format in the app: some pieces are crafts or auctions.</p></section>'
        autres = ''.join(f'<li><b>{date_en(t.date(), False)}, {t:%H:%M} UTC</b>: {", ".join(e(x) for x in m)}</li>' for t, m in futurs[1:6])
        bloc += f'<section><h2>After that</h2><ul>{autres}</ul></section>' if autres else ''
    else:
        bloc = '<section><h2>Next drop</h2><p>No drop with a known time is announced yet. VeVe usually publishes the next ones a few days ahead, in the app.</p></section>'
    listes = [('The day before', ['Read the drop page: price, number of copies, one version or a blind box', 'Decide your maximum, including what you will do if you get the version you did not want', 'Check that you can log in, and that your payment card works']), ('When the waitlist opens, twelve hours before', ['Join the waitlist', 'Turn on Auto-Pay only if you are sure: it buys for you if you are drawn']), ('At drop time', ['Open the app two minutes early, on a stable connection', 'Drawn: pay before the timer ends', 'Not drawn: go to the Store page seven minutes after the drop, when unclaimed places return']), ('Afterwards', ['Look at the copy number you received', 'Do not sell or buy more in the first hour: let prices settle', 'Compare what you spent with your monthly limit'])]
    k = 0
    tx = ''
    for t, l in listes:
        tx += f'<h3>{t}</h3><ul class="taches">'
        for x in l:
            tx += f'<li><label><input type="checkbox" id="d{k}"><span>{x}</span></label></li>'
            k += 1
        tx += '</ul>'
    s.page('/drop-day/', 'VeVe drop-day checklist and next drop time', 'Everything to do before, during and after a VeVe drop, with the waitlist times and a countdown to the next drop on your own clock.', f'<div class="c depart"><h1>Drop day</h1><p>Before, during and after. Tick as you go: your list is kept on this device.</p></div><div class="c">{bloc}<section><h2>The checklist</h2>{tx}</section></div>', scripts=['app.js'], ld=[s.fil(('Seven days', '/'), ('Drop day', '/drop-day/'))])
    s.page('/legal/', 'Legal and privacy | VeVe Coach', 'Publisher, hosting and privacy.', f'<div class="c"><h1 style="padding-top:1.4rem">Legal and privacy</h1><section><h2>Publisher</h2><p>vevecoach.com is published by a private individual, on a non-professional basis. Their identity has been communicated to the hosting provider, as provided by law.</p><h2>Hosting</h2><p>{HEBERGEUR}. Delivery: Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Independence</h2><p>No connection with VeVe, ECOMI or the brands named. Names and pictures identify the pieces and belong to their owners.</p><h2>Privacy</h2><p>No account, no cookies, no advertising, no statistics script. Your ticks and your progress are saved by your own browser. Pictures in the drill come from VeVe’s servers, which see your IP address.</p></section></div>', index=False)
    s.page('/404/', 'Out of the lanes | VeVe Coach', 'This page does not exist.', '<div class="c depart"><h1>Out of the lanes</h1><div><p>This page does not exist.</p><p style="margin-top:1rem"><a class="btn" href="/">Back to the seven days</a></p></div></div>', index=False, fichier='404.html')
    s.finir(d.jour)
