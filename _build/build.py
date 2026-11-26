#!/usr/bin/env python3
"""Build the Leonzon SeedGrower static site.

    python3 _build/build.py

Reads _build/content.json and writes plain HTML pages into the repository root
(index.html, varieties/, about/, faq/, contact/, 404.html, robots.txt, sitemap.xml).
No dependencies beyond the Python 3 standard library. The generated files are what
GitHub Pages serves, so commit them after every build.
"""
import html
import json
import os
import re
from urllib.parse import quote, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
C = json.load(open(os.path.join(HERE, 'content.json'), encoding='utf-8'))
S = C['site']
V = C['varieties']
VBY = {v['slug']: v for v in V}
URL = S.get('url', '').rstrip('/')
ASSET_V = '3'  # bump to bust browser caches after changing CSS/JS

e = html.escape
TBC = '<span class="tbc">To be confirmed</span>'


# ---------------------------------------------------------------- helpers
def tel():
    return f"tel:{S['phone_intl']}"


def sms(body=None):
    return f"sms:{S['phone_intl']}" + (f"?&body={quote(body)}" if body else '')


def season_label(s):
    return {'Wet': 'Wet season', 'Dry': 'Dry season'}.get(s, s) if s else None


def official_clean(v):
    return re.sub(r'\s*\(to be confirmed\)', '', v['official']) if v.get('official') else None


def meta_line(v):
    parts = [p for p in (official_clean(v), v.get('type'), v.get('maturity')) if p]
    if len(parts) < 3 and v.get('traits'):
        parts.append(v['traits'][0])
    return ' · '.join(parts) or 'Details to be confirmed'


def val(x):
    return e(x) if x else TBC


ICON = {
    'phone': '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
    'text': '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
    'arrow': '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>',
    'back': '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 19-7-7 7-7"/></svg>',
    'go': '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M7 7h10v10"/><path d="M7 17 17 7"/></svg>',
    'plusminus': '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14"/><path class="v" d="M12 5v14"/></svg>',
}


def icon(name, size=16):
    return ICON[name].replace('{s}', str(size))


def btn(label, href, tone='', lead=None, chip=True, extra=''):
    cls = 'btn' + (f' btn--{tone}' if tone else '') + (' btn--chip' if chip and tone != 'ghost' else '')
    lead_html = icon(lead) if lead else ''
    chip_html = (f'<span class="chip">{icon("arrow", 14)}</span>' if tone != 'ghost' else icon('arrow', 14)) if chip else ''
    return f'<a class="{cls}" href="{href}"{extra}>{lead_html}<span>{label}</span>{chip_html}</a>'


GRAIN = '<svg viewBox="0 0 18 34" aria-hidden="true"><path d="M9 1C15 6 17 14 16 21C15 28 12 33 9 33C6 33 3 28 2 21C1 14 3 6 9 1Z" fill="{c}"/></svg>'


# ---------------------------------------------------------------- page shell
NAV = [('home', 'Home', ''), ('varieties', 'Seed Varieties', 'varieties/'), ('about', 'About', 'about/'),
       ('faq', 'FAQ', 'faq/'), ('contact', 'Contact', 'contact/')]


def href(root, path):
    return (root + path) or './'


def head(root, title, desc, path, extra_head=''):
    canonical = f'<link rel="canonical" href="{URL}/{path}">\n' if URL else ''
    og_url = f'<meta property="og:url" content="{URL}/{path}">\n' if URL else ''
    og_img = (URL + '/' if URL else root) + 'assets/img/og-image.jpg'
    return f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#F2EDDC">
{canonical}<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(S['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{og_img}">
{og_url}<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}favicon.ico" sizes="any">
<link rel="icon" type="image/png" href="{root}assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="{root}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=DM+Sans:opsz,wght@9..40,400..700&family=Instrument+Serif:ital@0;1&display=swap">
<link rel="stylesheet" href="{root}assets/css/styles.css?v={ASSET_V}">
<script>document.documentElement.className='js';</script>
{extra_head}</head>
'''


def header(root, active):
    cur = ' aria-current="page"'
    links = ''.join(f'<a href="{href(root, p)}"{cur if k == active else ""}>{t}</a>' for k, t, p in NAV)
    return f'''<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="hdr">
  <div class="wrap hdr__in">
    <a class="brand" href="{href(root, '')}" aria-label="{e(S['name'])}, home">
      <picture><source srcset="{root}assets/img/logo-mark.webp" type="image/webp"><img src="{root}assets/img/logo-mark.png" alt="" width="221" height="96"></picture>
      <span class="brand__name">Leonzon Seedgrower</span>
    </a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <div class="hdr__actions">
      <a class="hdr__text" href="{sms()}">Mag-text</a>
      {btn(f"Tumawag · {S['phone_display']}", tel(), lead='phone', chip=False)}
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Open menu"><span></span><span></span></button>
    </div>
  </div>
</header>
{mnav(root, active)}'''


def mnav(root, active):
    cur = ' aria-current="page"'
    items = ''.join(f'<a class="mnav__link" href="{href(root, p)}"{cur if k == active else ""}>{t}<span>0{i + 1}</span></a>'
                    for i, (k, t, p) in enumerate(NAV))
    return f'''<div class="mnav" id="mnav" aria-hidden="true">
  {items}
  <div class="mnav__foot"><strong>{S['phone_display']}</strong>Tumawag o mag-text · {e(S['hours'])}</div>
</div>
'''


def footer(root, scripts=()):
    menu = ''.join(f'<a href="{href(root, p)}">{t}</a>' for _, t, p in NAV)
    js = ''.join(f'<script src="{root}assets/js/{s}?v={ASSET_V}" defer></script>\n' for s in ('main.js',) + tuple(scripts))
    return f'''<footer class="ftr">
  <div class="wrap">
    <div class="ftr__cols">
      <div class="ftr__brand"><picture><source srcset="{root}assets/img/logo-full-light.webp" type="image/webp"><img class="ftr__logo" src="{root}assets/img/logo-full-light.png" alt="{e(S['name'])}, {e(S['tagline'])}" width="480" height="235" loading="lazy"></picture></div>
      <div class="ftr__col"><span class="ftr__h">Visit</span><p>{e(S['address_line'])}<br>{e(S['address_region'])}</p><p class="ftr__small">{e(S['hours'])}</p></div>
      <div class="ftr__col"><span class="ftr__h">Call or text</span><p><a href="{tel()}">{S['phone_display']}</a></p><p class="ftr__small">Tumawag o mag-text.<br>Prices on request.</p></div>
      <nav class="ftr__col" aria-label="Footer"><span class="ftr__h">Menu</span>{menu}</nav>
    </div>
    <div class="ftr__word" aria-hidden="true">Leonzon</div>
    <div class="ftr__bar"><span>© {S['year']} {e(S['name'])}</span><span>Grown and certified in Sto. Domingo, Nueva Ecija</span></div>
  </div>
</footer>
<div class="mab" role="region" aria-label="Call or text us">
  <a class="mab__call" href="{tel()}">{icon('phone', 17)}<span>Tumawag</span></a>
  <a class="mab__text" href="{sms()}">{icon('text', 17)}<span>Mag-text</span></a>
</div>
{js}</body>
</html>
'''


def cta(root, home=False):
    art = ('<div class="cta__plant" id="anchorD"></div>' if home else
           f'<div class="cta__plant"><img src="{root}assets/img/growth/frame-17.webp" alt="" width="820" height="1230" loading="lazy"></div>')
    return f'''<section class="cta-section" style="padding:40px 0 var(--section)">
  <div class="wrap">
    <div class="cta">
      <div class="cta__text">
        <p class="eyebrow" style="color:var(--color-gold-soft)">Ask about availability this season</p>
        <h2>Ready to plant?<br><em>Tumawag o mag&#8209;text.</em></h2>
        <div class="btn-row">{btn('Tumawag', tel(), 'gold', 'phone')}{btn('Mag-text', sms(), 'light', 'text', chip=False)}</div>
      </div>
      <div class="cta__info">
        <a class="cta__phone" href="{tel()}">{S['phone_display']}</a>
        <p>{e(S['address_line'])}<br>Nueva Ecija</p>
        <p>{e(S['hours'])}</p>
      </div>
      <div class="cta__art" aria-hidden="true"><div class="cta__glow"></div>{art}</div>
    </div>
  </div>
</section>
'''


def section_title(lead, hl, tone=''):
    return f'{lead}<br><span class="hl{" hl--gold" if tone == "gold" else ""}">{hl}</span>'


def vrow(v, i, root, active=False):
    return f'''<a class="vrow{' is-active' if active else ''}" href="{root}varieties/{v['slug']}/" data-name="{e(v['name'])}" data-meta="{e(meta_line(v))}">
  <span class="vrow__num">{i:02d}</span>
  <span class="vrow__main"><span class="vrow__name">{e(v['name'])}</span><span class="vrow__meta">{e(meta_line(v))}</span><span class="vrow__desc">{e(v['desc'])}</span></span>
  <span class="vrow__season">{e(season_label(v.get('season')) or 'Ask us')}</span>
  <span class="vrow__ask">Ask about availability</span>
  <span class="vrow__go">{icon('go', 14)}</span>
</a>'''


def card(v, i, root):
    return f'''<a class="card" href="{root}varieties/{v['slug']}/">
  <span class="card__top"><span>{i:02d}</span><span>{e(official_clean(v) or 'Rice seed')}</span></span>
  <span class="card__name">{e(v['name'])}</span>
  <dl><dt>Type</dt><dd>{val(v.get('type'))}</dd><dt>Maturity</dt><dd>{val(v.get('maturity'))}</dd><dt>Best season</dt><dd>{val(season_label(v.get('season')))}</dd></dl>
  <span class="card__foot"><span>Ask about availability this season</span><span class="card__go">{icon('go', 14)}</span></span>
</a>'''


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(content)
    print('wrote', path)


def jsonld():
    data = {
        '@context': 'https://schema.org', '@type': 'LocalBusiness', 'name': S['name'],
        'description': S['description'], 'telephone': S['phone_intl'],
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Mabini, Santo Domingo',
                    'addressRegion': 'Nueva Ecija', 'addressCountry': 'PH'},
        'openingHours': 'Mo-Sa 07:00-17:00',
    }
    if URL:
        data['url'] = URL + '/'
        data['image'] = URL + '/assets/img/og-image.jpg'
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>\n'


# ---------------------------------------------------------------- home
def page_home():
    r = ''
    feat = [VBY[s] for s in C['featured']]
    frames = []
    for i in range(1, 18):
        src = f'assets/img/growth/frame-{i:02d}.webp'
        attr = f'src="{src}" fetchpriority="high"' if i == 1 else f'data-src="{src}"'
        frames.append(f'<img class="fr" {attr} alt="" width="820" height="1230" decoding="async">')
    grains = ''.join(
        f'<span class="grain" style="{st}">{GRAIN.replace("{c}", c)}</span>'
        for st, c in [('left:20%;top:39%;--w:16px;--r:-30deg', 'var(--color-gold)'),
                      ('right:20%;top:19%;--w:20px;--r:40deg;--d:9s', 'var(--color-gold-soft)'),
                      ('right:11%;top:33%;--w:13px;--r:-60deg;--d:6s;--delay:-2s', 'var(--color-gold)'),
                      ('left:13%;top:62%;--w:14px;--r:70deg;--d:8s;--delay:-4s', 'var(--color-gold-soft)'),
                      ('left:38%;top:5%;--w:12px;--r:15deg;--d:10s;--delay:-1s', 'var(--color-gold)')])
    wpts = [('1', 'left', '01 · Seed', 'Certified seed', 'Every lot is inspected in the field and tested before it is bagged and tagged.'),
            ('3', 'left', '03 · Tillering', 'Matched to your season', 'Tell us your field and planting month and we’ll suggest a variety for the wet or dry season.'),
            ('2', 'right', '02 · Sprout', 'Grown right here', 'Raised in Nueva Ecija soil for Nueva Ecija farms, not shipped in from far away.'),
            ('4', 'right', '04 · Harvest', 'Support after the sale', 'Questions at transplanting or harvest? Call or text the same number you bought from.')]
    wp = lambda side: ''.join(f'<div class="wpt wpt--{n}"><p class="wpt__n">{num}</p><h3>{t}</h3><p>{b}</p></div>' for n, s, num, t, b in wpts if s == side)
    faqs = ''.join(faq_item(q, i == 0) for i, q in enumerate(C['faqs'][:1] + [C['faqs'][1], C['faqs'][3]]))
    others = ' · '.join(v['name'] for v in V if v['slug'] not in C['featured'])

    body = f'''<main id="main">
<section class="wrap hero" aria-labelledby="hero-title">
  <h1 class="disp hero__title" id="hero-title">Where quality<br><span class="hl">seeds begin</span></h1>
  <div class="stage" aria-hidden="true">
    <div class="stage__disc"></div>
    {grains}
    <div class="stage__anchor" id="anchorA"><img class="stage__fallback" src="assets/img/growth/frame-17.webp" alt="" width="820" height="1230"></div>
  </div>
  <div class="hero__body">
    <p class="eyebrow">Accredited seed grower · Sto. Domingo, <span class="long">Nueva Ecija</span><span class="short">N.E.</span></p>
    <p class="lede">Quality rice seeds for Nueva Ecija farmers. We grow, certify and bag our own binhi in Mabini, then help you choose the right variety for your season.</p>
    <div class="btn-row">{btn('Tumawag · Call us', tel(), lead='phone')}{btn('View varieties', 'varieties/', 'ghost')}</div>
    <div class="cue" aria-hidden="true"><span class="cue__mouse"><span class="cue__dot"></span></span>Scroll to watch the seed grow</div>
  </div>
</section>

<section class="feat" aria-labelledby="feat-title">
  <div class="wrap feat__grid">
    <div class="feat__col">
      <i id="markB" aria-hidden="true"></i>
      <div class="panel" id="panelB">
        <div class="panel__card" aria-hidden="true">
          <div class="panel__anchor" id="anchorB"></div>
          <p class="panel__caption"><span>Every bag carries its seed tag</span><span id="vcount">01 / 04</span></p>
        </div>
      </div>
    </div>
    <div class="feat__head">
      <h2 class="h2" id="feat-title">{section_title('Our featured', 'varieties')}</h2>
      <p class="lede">Four of the nine rice seed varieties we grow. Not sure which fits your field? Call or text and we’ll help you choose.</p>
    </div>
    <div class="feat__list" id="vlist">
      {''.join(vrow(v, i + 1, r, i == 0) for i, v in enumerate(feat))}
    </div>
    <div class="feat__foot">{btn('See all 9 varieties', 'varieties/', 'ghost')}<p>Also: {e(others)}</p></div>
  </div>
</section>

<section class="section--dark why" aria-labelledby="why-title">
  <div class="wrap">
    <div class="why__head">
      <p class="eyebrow" style="color:var(--color-gold-soft)">From seed to harvest</p>
      <h2 class="h2" id="why-title">{section_title('Why farmers', 'choose our binhi', 'gold')}</h2>
    </div>
    <div class="why__grid">
      <div class="why__side why__side--left">{wp('left')}</div>
      <div class="why__col" id="colC"><div class="why__anchor" id="anchorC"></div><div class="why__spacer"></div></div>
      <div class="why__side why__side--right">{wp('right')}</div>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="grown-title">
  <div class="wrap grown">
    <div class="grown__copy">
      <div class="grown__intro">
        <h2 class="h2" id="grown-title">{section_title('Grown in', 'Sto. Domingo')}</h2>
        <p class="lede">Nueva Ecija is the rice granary of the Philippines. Our seed fields sit right in the middle of it, so every variety is proven in the same soil and weather as your farm.</p>
      </div>
      <ul class="facts">
        <li><span>01</span><span><b>Location</b><br>{e(S['address_line'])}, Nueva Ecija</span></li>
        <li><span>02</span><span><b>Seasons</b><br>Seed for both the wet and the dry season</span></li>
        <li><span>03</span><span><b>Pickup</b><br>Collect in Mabini, or ask about delivery</span></li>
        <li><span>04</span><span><b>Who we serve</b><br>Farmers and seed distributors</span></li>
      </ul>
    </div>
    <div class="photo">
      <img src="assets/img/field-sunrise-1600.webp" srcset="assets/img/field-sunrise-800.webp 800w, assets/img/field-sunrise-1600.webp 1600w" sizes="(max-width: 1023px) 100vw, 700px" alt="Sunrise over flat green rice fields in the Philippines" width="1600" height="1067" loading="lazy">
      <div class="photo__pin"><span class="pin-dot"></span><span><b>Sto. Domingo, Nueva Ecija</b><br>15.59° N · 120.88° E</span></div>
      <div class="photo__copy">
        <p class="eyebrow" style="color:var(--color-on-dark-muted);letter-spacing:.06em;text-transform:none;font-weight:400">Our fields · Central Luzon</p>
        <p class="disp">Mabini, Sto. Domingo</p>
        <p class="small">We plant, rogue, harvest and dry our seed crop here, then clean and bag it ourselves before it reaches your hands.</p>
        <div class="photo__stats"><span><span>Province</span>Nueva Ecija</span><span><span>Seasons</span>Wet &amp; Dry</span><span><span>Catalogue</span>{len(V)} rice varieties</span></div>
      </div>
    </div>
  </div>
</section>

<section class="section section--deep steps" aria-labelledby="steps-title">
  <div class="wrap" style="position:relative">
    <div class="steps__head">
      <span class="sticker steps__sticker" aria-hidden="true">Magtanong</span>
      <h2 class="h2" id="steps-title">{section_title('Three steps to', 'your binhi')}</h2>
      <p class="lede">We don’t take orders online. Just call or text and we’ll sort out the rest with you.</p>
    </div>
    <svg class="steps__line" viewBox="0 0 1168 120" preserveAspectRatio="none" fill="none" aria-hidden="true"><path d="M250 70 C360 10 440 10 520 60 M640 70 C710 10 780 6 830 40" stroke="currentColor" stroke-width="1.5" stroke-dasharray="5 7" opacity=".45"/><path d="M512 50 l10 11 l-14 3 M820 30 l11 10 l-14 4" stroke="currentColor" stroke-width="1.5" opacity=".45"/></svg>
    <ol class="steps__notes" style="list-style:none">
      <li class="note"><span class="note__n">Step 01</span><p class="note__t">Pick a variety</p><p class="note__b">Browse the nine varieties, or tell us your field and planting month and we’ll suggest one.</p></li>
      <li class="note note--green note--right"><span class="note__n">Step 02 · Tumawag o mag-text</span><p class="note__t">Call or text us</p><p class="note__b">Ring or message {S['phone_display']} with the variety, how many bags and your barangay.</p></li>
      <li class="note note--gold note--flat"><span class="note__n">Step 03</span><p class="note__t">Arrange pickup or delivery</p><p class="note__b">Collect your seed in Mabini, Sto. Domingo, or ask whether we can deliver to your area.</p></li>
    </ol>
    <div class="btn-row steps__cta">{btn(f"Tumawag · {S['phone_display']}", tel(), lead='phone')}{btn('Mag-text', sms(), 'gold', 'text', chip=False)}</div>
  </div>
</section>

<section class="section" aria-labelledby="faq-title">
  <div class="wrap faqp">
    <div class="faqp__intro">
      <h2 class="h2" id="faq-title">{section_title('Questions', 'farmers ask')}</h2>
      <p class="lede">Short answers to what we hear most. Anything else, just ask us on the phone.</p>
      {btn('Read all 8 questions', 'faq/', 'ghost')}
    </div>
    <div>
      <div class="faq-list">{faqs}</div>
      <div class="faqp__more">{btn('Read all 8 questions', 'faq/', 'ghost')}</div>
    </div>
  </div>
</section>

{cta(r, home=True)}
</main>

<div class="traveler" id="traveler" aria-hidden="true">
  <div class="traveler__plant"><div class="traveler__sway">{''.join(frames)}</div></div>
  <div class="vtag"><div class="vtag__head"><span class="eyebrow">Certified seed</span><span class="vtag__name" id="vtName">{e(feat[0]['name'])}</span></div><span class="vtag__meta" id="vtMeta">{e(meta_line(feat[0]))}</span></div>
  <ol class="stages"><li class="is-on">Seed</li><li>Sprout</li><li>Tillering</li><li>Panicle</li><li>Harvest</li></ol>
</div>
'''
    extra = (f'<link rel="preload" as="image" href="assets/img/growth/frame-01.webp" type="image/webp">\n' + jsonld())
    write('index.html', head(r, f"{S['name']} — Quality rice seeds for Nueva Ecija farmers", S['description'], '', extra)
          + header(r, 'home') + body + footer(r, ('grow.js',)))


def faq_item(f, open_=False):
    return f'''<details class="faq"{' open' if open_ else ''}><summary>{e(f['q'])}<span class="faq__tog">{icon('plusminus')}</span></summary><p class="faq__a">{e(f['a'])}</p></details>'''


# ---------------------------------------------------------------- varieties
def page_varieties():
    r = '../'
    rows = ''.join(f'''<tr><th scope="row"><a href="{v['slug']}/">{e(v['name'])}</a></th><td>{val(v.get('type'))}</td><td>{val(v.get('maturity'))}</td><td>{val(v.get('yield'))}</td><td>{val(season_label(v.get('season')))}</td></tr>''' for v in V)
    body = f'''<main id="main">
<section class="phero">
  <div class="wrap phero__grid">
    <div>
      <p class="eyebrow">Binhi · Rice seed catalogue</p>
      <h1>Our seed<br><span class="hl">varieties</span></h1>
      <p class="lede">Binhi for every season: nine rice seed varieties grown and bagged in Mabini, Sto. Domingo. Prices change by season, so ask us about availability.</p>
      <div class="btn-row">{btn('Tumawag · Call us', tel(), lead='phone')}{btn('Send an enquiry', r + 'contact/', 'ghost')}</div>
    </div>
    <div class="phero__img"><img src="{r}assets/img/grain-hand-1600.webp" srcset="{r}assets/img/grain-hand-800.webp 800w, {r}assets/img/grain-hand-1600.webp 1600w" sizes="(max-width: 1023px) 100vw, 520px" alt="A farmer’s hand holding ripe golden rice grains" width="1600" height="1200" fetchpriority="high"></div>
  </div>
</section>

<section class="section" style="padding-top:24px" aria-labelledby="all-title">
  <div class="wrap">
    <div class="section-head"><h2 class="h2" id="all-title">{section_title('All', 'nine varieties')}</h2><p class="lede">Tap a variety for its details and to ask about it this season.</p></div>
    <div class="cards">{''.join(card(v, i + 1, r) for i, v in enumerate(V))}</div>
  </div>
</section>

<section class="section section--deep" aria-labelledby="compare-title">
  <div class="wrap">
    <div class="section-head"><h2 class="h2" id="compare-title">{section_title('Compare', 'at a glance')}</h2><p class="lede">Maturity and yield are typical figures and vary with your field, water and season.</p></div>
    <div class="table-wrap" role="region" aria-labelledby="compare-title" tabindex="0">
      <table class="table">
        <thead><tr><th scope="col">Variety</th><th scope="col">Type</th><th scope="col">Maturity</th><th scope="col">Average yield</th><th scope="col">Best season</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
    <p class="table-note">No prices or stock levels are listed. Every variety: ask about availability this season.</p>
  </div>
</section>
{cta(r)}
</main>
'''
    write('varieties/index.html', head(r, f"Seed Varieties (Binhi) · {S['name']}",
          'Nine rice seed varieties (binhi) from Leonzon SeedGrower in Sto. Domingo, Nueva Ecija: 222, Super-222, 216, 402 and more. Ask about availability this season.',
          'varieties/') + header(r, 'varieties') + body + footer(r))


def page_variety(v, idx):
    r = '../../'
    others = [V[(idx + k) % len(V)] for k in (1, 2, 3)]
    msg = f"Hi Leonzon SeedGrower, I'd like to ask about variety {v['name']}."
    traits = ('<ul>' + ''.join(f'<li>{e(t)}</li>' for t in v['traits']) + '</ul>') if v.get('traits') else TBC
    specs = [('Display name', e(v['name'])), ('Official name', val(official_clean(v))), ('Type', val(v.get('type'))),
             ('Days to maturity', val(v.get('maturity'))), ('Average yield', val(v.get('yield'))),
             ('Best season', val(season_label(v.get('season')))), ('Seed class', val(v.get('seed_class'))),
             ('Bag sizes', val(v.get('bags')))]
    spec_html = ''.join(f'<div><dt>{k}</dt><dd>{x}</dd></div>' for k, x in specs)
    spec_html += f'<div class="wide"><dt>Key traits</dt><dd>{traits}</dd></div><div class="wide"><dt>Description</dt><dd>{e(v["desc"])}</dd></div>'
    body = f'''<main id="main">
<section class="phero">
  <div class="wrap">
    <a class="crumb" href="../">{icon('back', 16)}All seed varieties</a>
    <div class="vhero mt-s">
      <div>
        <p class="eyebrow">Seed variety · Binhi</p>
        <h1 class="disp"><span class="hl">{e(v['name'])}</span></h1>
        <p class="lede">{e(v['desc'])}</p>
        <div class="btn-row mt-m">{btn('Tumawag', tel(), lead='phone')}{btn('Mag-text', sms(msg), 'gold', 'text', chip=False)}</div>
        <p class="muted mt-s" style="font-size:var(--text-sm)">Ask about availability this season.</p>
      </div>
      <div class="vhero__art" aria-hidden="true"><img src="{r}assets/img/growth/frame-17.webp" alt="" width="820" height="1230" fetchpriority="high"></div>
    </div>
  </div>
</section>

<section class="section" style="padding-top:24px" aria-labelledby="details-title">
  <div class="wrap">
    <h2 class="h2" id="details-title" style="margin-bottom:32px">{section_title('Variety', 'details')}</h2>
    <dl class="specs">{spec_html}</dl>
    <p class="table-note">Values marked “to be confirmed” are still being checked with our records.</p>
  </div>
</section>

<section style="padding-bottom:var(--section)">
  <div class="wrap">
    <div class="enq">
      <div>
        <p class="eyebrow" style="color:var(--color-gold-soft)">Magtanong · Enquire</p>
        <h2 class="mt-s">Ask about {e(v['name'])}<br><em>this season</em></h2>
        <p class="small">No prices or stock online. Call or text and we’ll tell you what’s available now.</p>
      </div>
      <div class="enq__links">
        {btn(f"Tumawag · {S['phone_display']}", tel(), 'gold', 'phone')}
        {btn('Mag-text', sms(msg), 'light', 'text', chip=False)}
        <a class="btn btn--ghost btn--on-dark enq__form" href="{r}contact/?variety={v['slug']}"><span>Or send the enquiry form</span>{icon('arrow', 14)}</a>
      </div>
    </div>
  </div>
</section>

<section class="section section--deep" aria-labelledby="more-title">
  <div class="wrap">
    <div class="section-head"><h2 class="h2" id="more-title">{section_title('Other', 'varieties')}</h2>{btn('All seed varieties', '../', 'ghost')}</div>
    <div class="cards">{''.join(card(o, V.index(o) + 1, r) for o in others)}</div>
  </div>
</section>
</main>
'''
    write(f"varieties/{v['slug']}/index.html", head(
        r, f"{v['name']} rice seed · {S['name']}",
        f"{v['name']} rice seed (binhi) from Leonzon SeedGrower, Sto. Domingo, Nueva Ecija. {v['desc']} Call or text to ask about availability this season.",
        f"varieties/{v['slug']}/") + header(r, 'varieties') + body + footer(r))


# ---------------------------------------------------------------- about
def page_about():
    r = '../'
    A = C['about']
    story = ''.join(f'<p class="lede{" mt-s" if i else ""}">{e(p)}</p>' for i, p in enumerate(A['story']))
    dos = [('07', 'Grow', 'We plant and care for our seed crop on our own fields in Mabini, keeping each variety true to type.'),
           ('11', 'Certify', 'Our seed is inspected in the field and tested before it is bagged and tagged.'),
           ('17', 'Sell', 'We sell directly to farmers and seed distributors. Call or text to ask what’s available this season.'),
           ('05', 'Support', 'We help you choose the right variety and answer questions from planting to harvest.')]
    do_html = ''.join(f'''<article class="do"><div class="do__img"><img src="{r}assets/img/growth/frame-{f}.webp" alt="" width="820" height="1230" loading="lazy"></div><p class="do__n">0{i + 1}</p><h3>{t}</h3><p>{b}</p></article>''' for i, (f, t, b) in enumerate(dos))
    body = f'''<main id="main">
<section class="phero">
  <div class="wrap phero__grid">
    <div>
      <p class="eyebrow">About us</p>
      <h1>Our<br><span class="hl">story</span></h1>
      <div class="mt-m" style="max-width:520px">{story}</div>
    </div>
    <div class="phero__img"><img src="{r}assets/img/planting-1600.webp" srcset="{r}assets/img/planting-800.webp 800w, {r}assets/img/planting-1600.webp 1600w" sizes="(max-width: 1023px) 100vw, 520px" alt="Farmers transplanting rice seedlings in a flooded paddy" width="1600" height="1063" fetchpriority="high"></div>
  </div>
</section>

<section class="section section--deep" aria-labelledby="mission-title">
  <div class="wrap">
    <p class="eyebrow" id="mission-title">Our mission</p>
    <p class="quote mt-m">{A['mission']}</p>
  </div>
</section>

<section class="section" aria-labelledby="do-title">
  <div class="wrap">
    <div class="section-head"><h2 class="h2" id="do-title">{section_title('What', 'we do')}</h2><p class="lede">From our fields to your farm, in four steps.</p></div>
    <div class="do-grid">{do_html}</div>
  </div>
</section>

<section class="section section--dark" aria-labelledby="commit-title">
  <div class="wrap">
    <p class="eyebrow" id="commit-title" style="color:var(--color-gold-soft)">Our commitment to farmers</p>
    <p class="quote mt-m">{A['commitment']}</p>
  </div>
</section>

<section class="section" aria-labelledby="visit-title">
  <div class="wrap visit">
    <div>
      <h2 class="h2" id="visit-title">{section_title('Visit', 'us')}</h2>
      <dl class="info-list">
        <div><dt>Address</dt><dd>{e(S['address_line'])}<br>{e(S['address_region'])}</dd></div>
        <div><dt>Phone</dt><dd><a href="{tel()}">{S['phone_display']}</a></dd></div>
        <div><dt>Hours</dt><dd>{e(S['hours'])}</dd></div>
      </dl>
      <div class="btn-row mt-m">{btn('Tumawag', tel(), lead='phone')}{btn('Mag-text', sms(), 'gold', 'text', chip=False)}</div>
    </div>
    {map_iframe()}
  </div>
</section>
</main>
'''
    write('about/index.html', head(r, f"About · {S['name']}",
          'Leonzon SeedGrower grows, certifies and sells rice seed in Mabini, Sto. Domingo, Nueva Ecija, and supports farmers from planting to harvest.',
          'about/') + header(r, 'about') + body + footer(r))


def map_iframe():
    q = quote(S['map_query'])
    return f'<div class="map"><iframe src="https://maps.google.com/maps?q={q}&amp;z=13&amp;output=embed" title="Map of {e(S["address_line"])}, Nueva Ecija" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>'


# ---------------------------------------------------------------- faq
def page_faq():
    r = '../'
    body = f'''<main id="main">
<section class="phero" style="padding-bottom:40px">
  <div class="wrap">
    <p class="eyebrow">FAQ · Mga tanong</p>
    <h1>Questions<br><span class="hl">farmers ask</span></h1>
    <p class="lede">Short answers about our seed, seasons, ordering and pickup. Anything else, just call or text.</p>
  </div>
</section>
<section style="padding-bottom:var(--section)">
  <div class="wrap"><div class="faq-list" style="max-width:900px">{''.join(faq_item(f, i == 0) for i, f in enumerate(C['faqs']))}</div></div>
</section>
{cta(r)}
</main>
'''
    write('faq/index.html', head(r, f"FAQ · {S['name']}",
          'Answers about Leonzon SeedGrower rice seed: certification, choosing a variety, bag sizes, prices, delivery or pickup in Mabini, bulk orders and payment.',
          'faq/') + header(r, 'faq') + body + footer(r))


# ---------------------------------------------------------------- contact
def page_contact():
    r = '../'
    chips = lambda name, opts, typ: ''.join(
        f'<label class="chip-opt"><input type="{typ}" name="{name}" value="{v}"{extra}><span>{e(l)}</span></label>' for v, l, extra in opts)
    varieties = ''.join(
        f'<label class="chip-opt"><input type="checkbox" name="variety" value="{v["slug"]}" data-label="{e(v["name"])}"><span>{e(v["name"])}</span></label>' for v in V)
    endpoint = S.get('form_endpoint', '')
    body = f'''<main id="main">
<section class="phero" style="padding-bottom:40px">
  <div class="wrap">
    <p class="eyebrow">Contact · Magtanong</p>
    <h1>Ask about<br><span class="hl">your binhi</span></h1>
    <p class="lede">The quickest way is to call or text. You can also leave an enquiry below and we’ll get back to you.</p>
  </div>
</section>

<section style="padding-bottom:var(--section)">
  <div class="wrap contact">
    <div class="box box--green">
      <p class="eyebrow" style="color:var(--color-gold-soft)">Call or text</p>
      <a class="big-phone" href="{tel()}">{S['phone_display']}</a>
      <div class="btn-row mt-m">{btn('Tumawag', tel(), 'gold', 'phone')}{btn('Mag-text', sms(), 'light', 'text', chip=False)}</div>
      <dl class="info-list">
        <div><dt>Address</dt><dd>{e(S['address_line'])}<br>{e(S['address_region'])}</dd></div>
        <div><dt>Hours</dt><dd>{e(S['hours'])}</dd></div>
      </dl>
      {map_iframe()}
    </div>

    <div class="box" id="form-box">
      <div class="form-intro">
        <h2 class="h2" style="font-size:52px">Enquiry form</h2>
        <p class="lede mt-s">Fields marked <span style="color:var(--color-green)">*</span> are required.</p>
      </div>
      <form class="form" id="enquiry" novalidate{f' action="{e(endpoint)}" method="post" data-endpoint="{e(endpoint)}"' if endpoint else ''}>
        <div class="field"><label for="f-name">Name <span class="req">*</span></label><input id="f-name" name="name" type="text" autocomplete="name" required><span class="err">Please enter your name.</span></div>
        <div class="field"><label for="f-mobile">Mobile number <span class="req">*</span></label><input id="f-mobile" name="mobile" type="tel" inputmode="tel" autocomplete="tel" placeholder="09XX XXX XXXX" required><span class="err">Please enter a valid PH mobile number, e.g. 0907 090 5231.</span></div>
        <div class="field field--full"><label for="f-town">Town / barangay</label><input id="f-town" name="town" type="text" autocomplete="address-level2"></div>
        <fieldset class="field field--full"><legend>I am a</legend><div class="chips mt-s">{chips('role', [('farmer', 'Farmer', ' checked'), ('distributor', 'Seed distributor', ''), ('other', 'Other', '')], 'radio')}</div></fieldset>
        <fieldset class="field field--full"><legend>Varieties interested in</legend><div class="chips mt-s">{varieties}</div></fieldset>
        <div class="field"><label for="f-qty">Approximate quantity (bags)</label><input id="f-qty" name="quantity" type="number" min="1" inputmode="numeric"></div>
        <fieldset class="field"><legend>Season</legend><div class="chips mt-s">{chips('season', [('wet', 'Wet', ''), ('dry', 'Dry', ''), ('not-sure', 'Not sure', ' checked')], 'radio')}</div></fieldset>
        <div class="field field--full"><label for="f-msg">Message</label><textarea id="f-msg" name="message" rows="4"></textarea></div>
        <div class="form__submit"><button class="btn btn--chip" type="submit"><span>Send enquiry · Magtanong</span><span class="chip">{icon('arrow', 14)}</span></button><p>We’ll reply by call or text. Need an answer now? Call {S['phone_display']}.</p></div>
        <p class="field field--full err-send" hidden style="color:#9A2B1B;font-size:var(--text-sm)">Sorry, we couldn’t send that. Please call or text {S['phone_display']}.</p>
      </form>
      <div class="thanks" id="thanks" tabindex="-1" hidden>
        <h2>Salamat!</h2>
        <p>We’ve received your enquiry about <strong data-varieties></strong>. We’ll call or text you at <strong data-mobile></strong> within one working day. Need an answer now? Call {S['phone_display']}.</p>
        <div class="btn-row">{btn(f"Tumawag · {S['phone_display']}", tel(), lead='phone')}{btn('See seed varieties', r + 'varieties/', 'ghost')}</div>
      </div>
    </div>
  </div>
</section>
</main>
'''
    write('contact/index.html', head(r, f"Contact · {S['name']}",
          f"Call or text Leonzon SeedGrower on {S['phone_display']}, visit us in Mabini, Sto. Domingo, Nueva Ecija, or send an enquiry about rice seed.",
          'contact/', jsonld()) + header(r, 'contact') + body + footer(r, ('contact.js',)))


# ---------------------------------------------------------------- 404
def page_404():
    path = urlparse(URL).path.strip('/') if URL else ''
    base = '/' + path + '/' if path else ('/' if URL else None)
    # With no site.url, guess the base path: project sites live under /<repo>/ on *.github.io.
    detect = (f"<script>document.write('<base href=\"{base}\">');</script>" if base else
              "<script>(function(){var h=location.hostname,p=location.pathname.split('/')[1],b='/';"
              "if(/\\.github\\.io$/.test(h)&&p&&h.split('.')[0].toLowerCase()!==p.toLowerCase())b='/'+p+'/';"
              "document.write('<base href=\"'+b+'\">');})();</script>")
    r = ''
    page = head(r, f"Page not found · {S['name']}", 'This page doesn’t exist. Browse our rice seed varieties or call us.', '404.html')
    page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + detect + '\n<meta name="robots" content="noindex">', 1)
    body = f'''<main id="main">
<section class="wrap nf">
  <div>
    <p class="nf__code" aria-hidden="true">404</p>
    <h1>This field is empty</h1>
    <p>We couldn’t find that page. Browse our seed varieties, or call us and we’ll help.</p>
    <div class="btn-row">{btn('Seed varieties', 'varieties/')}{btn(f"Tumawag · {S['phone_display']}", tel(), 'gold', 'phone', chip=False)}</div>
  </div>
</section>
</main>
'''
    write('404.html', page + header(r, '') + body + footer(r))


# ---------------------------------------------------------------- seo files
def seo_files():
    paths = ['', 'varieties/', 'about/', 'faq/', 'contact/'] + [f"varieties/{v['slug']}/" for v in V]
    robots = 'User-agent: *\nAllow: /\n'
    if URL:
        urls = ''.join(f'  <url><loc>{URL}/{p}</loc></url>\n' for p in paths)
        write('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
        robots += f'Sitemap: {URL}/sitemap.xml\n'
    elif os.path.exists(os.path.join(ROOT, 'sitemap.xml')):
        os.remove(os.path.join(ROOT, 'sitemap.xml'))
    write('robots.txt', robots)


if __name__ == '__main__':
    page_home()
    page_varieties()
    for i, v in enumerate(V):
        page_variety(v, i)
    page_about()
    page_faq()
    page_contact()
    page_404()
    seo_files()
