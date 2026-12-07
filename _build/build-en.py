#!/usr/bin/env python3
"""Build the English part of www.mariomaurano.com as a static site.

Source: sitio-libro-EN-original.md (texts extracted from the Google Site, 14-10-2026).
Output: out/ with the same URL paths as the Google Site.
"""
import html, os, re

MD = '/mnt/user-data/uploads/01 - Book - When Sound Becomes Music/online Google pages/sitio-libro-EN-original.md'
OUT = 'out'

AMAZON_BOOK = 'https://kdp.amazon.com/amazon-dp-action/us/dualbookshelf.marketplacelink/B0GQ6NCFRZ'
AMAZON = 'http://www.amazon.com/dp/B0GQ6NCFRZ'
AUTHOR_PAGE = 'https://sites.google.com/view/mario-maurano/english'

# Page path -> (app file, height px) — apps go after the intro paragraphs
APPS = {
    '/english/natural-sound/seikilos-epitaph': [('seikilos.html', 620)],
    '/english/natural-sound/the-geometry-of-sound/the-octave': [('octave.html', 640)],
    '/english/natural-sound/the-geometry-of-sound/the-fifth': [('fifth.html', 640)],
    '/english/natural-sound/the-geometry-of-sound/the-fourth': [('fourth.html', 640)],
    '/english/natural-sound/the-geometry-of-sound/the-tone': [('tone.html', 640)],
    '/english/natural-sound/the-geometry-of-sound/pythagorean-intervals': [('pythagorean-intervals.html', 700)],
    '/english/natural-sound/the-color-of-music': [('modal-mosaic.html', 680)],
    '/english/natural-sound/precision-of-nature': [('virtual-monochord.html', 760)],
    '/english/complementary-files/interval-calculator': [('interval-calculator.html?lang=en', 900)],
}
IMAGES_TOP = {
    '/english/natural-sound/seikilos-epitaph': [('seikilos-en.png', 'Seikilos epitaph — Phrygian mode in D')],
    '/english/complementary-files/exercises': [('exercise-thirds-en.svg', 'Exercise in alternating thirds'),
                                              ('exercise-two-bars-en.svg', 'Exercise — two bars')],
    '/english/dialogue-and-collaborations': [('mario-maurano.jpg', 'Mario Maurano')],
}
# Seikilos workshop accordion (The Marvel Code) is an embedded HTML block
EXTRA_HTML_AFTER_APPS = {
    '/english/natural-sound/seikilos-epitaph': 'marvel-code',
}

NAV = [
    ('/english/', 'English home'),
    ('/english/natural-sound/', 'Natural Sound', [
        ('/english/natural-sound/seikilos-epitaph/', 'Seikilos epitaph'),
        ('/english/natural-sound/precision-of-nature/', 'Precision of Nature'),
        ('/english/natural-sound/the-geometry-of-sound/', 'The Geometry of Sound'),
        ('/english/natural-sound/the-geometry-of-sound/the-octave/', '— The Octave'),
        ('/english/natural-sound/the-geometry-of-sound/the-fifth/', '— The Fifth'),
        ('/english/natural-sound/the-geometry-of-sound/the-fourth/', '— The Fourth'),
        ('/english/natural-sound/the-geometry-of-sound/the-tone/', '— The Tone'),
        ('/english/natural-sound/the-geometry-of-sound/pythagorean-intervals/', '— Pythagorean Intervals'),
        ('/english/natural-sound/the-color-of-music/', 'The Color of Music'),
    ]),
    ('/english/complementary-files/', 'Complementary Files', [
        ('/english/complementary-files/interval-calculator/', 'Interval Calculator'),
        ('/english/complementary-files/exercises/', 'Exercises'),
    ]),
    ('/english/faq/', 'FAQ'),
    ('/english/dialogue-and-collaborations/', 'Dialogue and Collaborations'),
]

LINKS = {
    'seikilos': '/english/natural-sound/seikilos-epitaph/',
    'the geometry': '/english/natural-sound/the-geometry-of-sound/',
    'the color': '/english/natural-sound/the-color-of-music/',
    'precision': '/english/natural-sound/precision-of-nature/',
    'interval calculator': '/english/complementary-files/interval-calculator/',
    'exercises': '/english/complementary-files/exercises/',
}
NAV_HINTS = {'[▶] FAQ Page': ('/english/faq/', 'FAQ Page'), '[▶] Dialogue and Collaboration': ('/english/dialogue-and-collaborations/', 'Dialogue and Collaboration'),
             '[▼] Natural Sound': ('/english/natural-sound/', 'Natural Sound'), '[▼] Complementary Files': ('/english/complementary-files/', 'Complementary Files')}

BOOKS = [
    ('en', 'When Sound Becomes Music', 'English', 'https://www.amazon.com/dp/B0GQQ9PRKB'),
    ('es', 'Cuando Sonido se vuelve música', 'Español', 'https://www.amazon.es/dp/B0GS32R3DP'),
    ('fr', 'Quand le son devient musique', 'Français', 'https://www.amazon.fr/dp/B0HMS52FDY'),
    ('nl', 'Wanneer klank muziek wordt', 'Nederlands', 'https://www.amazon.nl/dp/B0HMS1GSTH'),
    ('de', 'Wenn Klang zu Musik wird', 'Deutsch', 'https://www.amazon.de/dp/B0HNTFSNXH'),
]
EDITIONS = '<h3>The book in five languages</h3><div class="books">' + ''.join(
    (f'<figure lang="{l}"><a href="{u}"><img src="/img/book-{l}.webp" alt="{t}" width="150" height="240"></a>'
     f'<figcaption><a href="{u}">{n} · Amazon</a></figcaption></figure>') if u else
    (f'<figure lang="{l}" class="soon"><img src="/img/book-{l}.webp" alt="{t}" width="150" height="240">'
     f'<figcaption>{n} · coming soon</figcaption></figure>')
    for l, t, n, u in BOOKS) + '</div>'

# Known small typos flagged in the source notes (formula remnants) — fixed
FIXES = [('($1.0$)', '(1.0)'), ('1 \\ %', '1 %'), ('$50\\%$', '50 %'), ('(3/2$and 2/1)', '(3/2 and 2/1)')]


def parse(md):
    pages, cur = {}, None
    for line in md.splitlines():
        m = re.match(r'^## (\S+)', line)
        if m:
            cur = m.group(1)
            pages[cur] = []
            continue
        if cur:
            pages[cur].append(line)
    return pages


def clean(line):
    line = re.sub(r'\s*\[NOTA:[^\]]*\]', '', line)
    for a, b in FIXES:
        line = line.replace(a, b)
    return line.strip()


def inline(text):
    t = html.escape(text)
    return t


def is_heading(line):
    if len(line) > 70 or line.endswith(('.', ':', '?', '"', '”', ',')):
        return False
    return bool(re.match(r'^[A-Z0-9“"\'🎻💡]', line))


def body_html(path, lines):
    lines = [clean(l) for l in lines]
    lines = [l for l in lines if l]
    title = lines[0] if lines else ''
    out, in_details, in_list = [], False, False
    apps_done = False

    def close_list():
        nonlocal in_list
        if in_list:
            out.append('</ul>')
            in_list = False

    def insert_apps():
        nonlocal apps_done
        if apps_done:
            return
        apps_done = True
        for f, h in APPS.get(path, []):
            out.append(f'<div class="app"><iframe src="/apps/{f}" title="Interactive app" loading="lazy" style="height:{h}px" data-autoh="1"></iframe></div>')
        if EXTRA_HTML_AFTER_APPS.get(path) == 'marvel-code':
            out.append('<!--MARVEL-->')

    for i, l in enumerate(lines[1:]):
        if l.startswith('[desplegable]'):
            close_list()
            insert_apps()
            if in_details:
                out.append('</div></details>')
            summ = l[len('[desplegable]'):].strip()
            if not summ:
                in_details = False
                continue
            out.append(f'<details><summary>{inline(summ)}</summary><div class="det">')
            in_details = True
            continue
        if l.startswith('[button]'):
            close_list()
            label = l[len('[button]'):].strip()
            href = '/english/' if 'English' in label else '/espa%C3%B1ol/'
            out.append(f'<p><a class="btn" href="{href}">{inline(label)}</a></p>')
            continue
        if l.startswith('[footer]'):
            continue
        if l in NAV_HINTS:
            close_list()
            h, t = NAV_HINTS[l]
            out.append(f'<h3><a href="{h}">{inline(t)}</a></h3>')
            continue
        if l.startswith('[▼]') or l.startswith('[▲]') or l.startswith('[▶]'):
            continue  # navigation hints — replaced by the real menu
        if l.startswith('▶'):
            if not in_list:
                out.append('<ul class="nav-list">')
                in_list = True
            txt = l[1:].strip()
            href = None
            for key, h in LINKS.items():
                if txt.lower().startswith(key):
                    href = h; break
            out.append(f'<li><a href="{href}">{inline(txt)}</a></li>' if href else f'<li>{inline(txt)}</li>')
            continue
        close_list()
        if l in ('Get the full book here', 'Buy the book here'):
            out.append(f'<p><a class="btn" href="{AMAZON_BOOK}">{inline(l)}</a></p>')
            continue
        if is_heading(l):
            out.append(f'<h3>{inline(l)}</h3>')
        else:
            out.append(f'<p>{inline(l)}</p>')
    close_list()
    if in_details:
        out.append('</div></details>')
    insert_apps()
    return title, '\n'.join(out)


def nav_html(current):
    items = []
    for entry in NAV:
        href, label = entry[0], entry[1]
        cls = ' class="here"' if current.rstrip('/') + '/' == href else ''
        if len(entry) == 3:
            sub = ''.join(f'<li><a href="{h}"{" class=\"here\"" if current.rstrip("/") + "/" == h else ""}>{html.escape(t)}</a></li>' for h, t in entry[2])
            items.append(f'<li><a href="{href}"{cls}>{html.escape(label)}</a><ul>{sub}</ul></li>')
        else:
            items.append(f'<li><a href="{href}"{cls}>{html.escape(label)}</a></li>')
    return '<ul class="menu">' + ''.join(items) + '</ul>'


TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{page_title}</title>
<link rel="icon" href="/img/logo.png">
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
<header class="top">
  <a class="brand" href="/"><img src="/img/book-en.webp" alt="When Sound Becomes Music — book cover"><span>When Sound Becomes Music</span></a>
  <nav class="langs">
    <a href="/the-book-companion/">The Book Companion</a>
    <a href="/english/" class="on">English</a>
    <a href="/francais/">Français</a>
    <a href="/nederlands/">Nederlands</a>
    <a href="/deutsch/">Deutsch</a>
    <a href="/espa%C3%B1ol/">Español</a>
  </nav>
</header>
<div class="wrap">
  <aside class="side">{nav}</aside>
  <main>
    <h1>{h1}</h1>
{images}
{body}
  </main>
</div>
<footer class="foot">© 2026 Mario Maurano. All Rights Reserved · <a href="{author}">Author page</a> | <a href="{amazon}">Amazon</a></footer>
<script src="/js/site.js"></script>
</body>
</html>
'''


def relativize(doc, depth):
    pre = '../' * depth if depth else './'
    def fix(m):
        attr, url = m.group(1), m.group(2)
        u = url[1:]
        if u == '' or u.endswith('/'):
            u = u + 'index.html'
        return f'{attr}="{pre}{u}"'
    return re.sub(r'(href|src)="(/(?!/)[^"]*)"', fix, doc)


def main():
    md = open(MD, encoding='utf-8').read()
    pages = parse(md)
    marvel = open('/mnt/user-data/uploads/Work/mariomaurano-site/_src/apps/final--The-Marvel-Code.txt', encoding='utf-8').read()
    for raw_path, lines in pages.items():
        path = raw_path.strip()
        if path.startswith('/the-book-companion'):
            path = '/the-book-companion'
        title, body = body_html(path, lines)
        if path == '/the-book-companion':
            k = body.find('<p><a class="btn" href="' + AMAZON_BOOK)
            extra = ''.join(f'<p><a class="btn" href="/{r}/">{t}</a></p>' for r, t in
                            (('francais', 'Compagnon en français'), ('nederlands', 'Nederlandstalige gids'), ('deutsch', 'Begleiter auf Deutsch')))
            body = body[:k] + extra + EDITIONS + body[k:]
        if path == '/english/dialogue-and-collaborations':
            body += ('\n<h3>Write to me</h3>\n<p>If you would like to talk about the book, a workshop or a collaboration, write to me:</p>\n' + '<p class="mail"><a class="btn" href="mailto:contacto@musicmotionsuite.com">Write an email</a> <span class="addr">contacto@musicmotionsuite.com</span> <button type="button" class="copy" onclick="navigator.clipboard.writeText(\'contacto@musicmotionsuite.com\').then(()=>{this.textContent=\'Copied ✓\'})">Copy address</button></p>')
        if '<!--MARVEL-->' in body:
            body = body.replace('<!--MARVEL-->', '')
            k = body.rfind('</div></details>')
            body = body[:k] + '<div class="marvel">' + marvel + '</div>' + body[k:]
        imgs = ''.join(f'<figure><img src="/img/{f}" alt="{html.escape(a)}" loading="lazy"></figure>' for f, a in IMAGES_TOP.get(path, []))
        doc = TEMPLATE.format(page_title=html.escape(title + ' · When Sound Becomes Music'), nav=nav_html(path + '/'),
                              h1=html.escape(title), images=imgs, body=body, author=AUTHOR_PAGE, amazon=AMAZON)
        depth = len([x for x in path.strip('/').split('/') if x])
        doc = relativize(doc, depth)
        d = os.path.join(OUT, path.strip('/'))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(doc)
        if path == '/the-book-companion':
            doc0 = TEMPLATE.format(page_title=html.escape(title + ' · When Sound Becomes Music'), nav=nav_html(path + '/'),
                              h1=html.escape(title), images=imgs, body=body, author=AUTHOR_PAGE, amazon=AMAZON)
            open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(relativize(doc0, 0))
        print('built', path)


if __name__ == '__main__':
    main()
