#!/usr/bin/env python3
"""Build the FR / NL / DE parts of www.mariomaurano.com from Mario's translation files
(online Google pages/sitio-libro-XX.md). Same URL paths as the Google Site, relative links."""
import html, os, re
import build as en  # reuse apps, template pieces, relativize, BOOKS, EDITIONS

SRC = '/mnt/user-data/uploads/01 - Book - When Sound Becomes Music/online Google pages/sitio-libro-{}.md'
OUT = 'out'

KEYS = ['entry', 'natural', 'seikilos', 'geometry', 'octave', 'pyth', 'fifth', 'fourth', 'tone', 'color',
        'precision', 'complementary', 'calculator', 'exercises', 'dialogue', 'faq']
EN_PATH = {
    'entry': '/english', 'natural': '/english/natural-sound',
    'seikilos': '/english/natural-sound/seikilos-epitaph', 'precision': '/english/natural-sound/precision-of-nature',
    'geometry': '/english/natural-sound/the-geometry-of-sound',
    'octave': '/english/natural-sound/the-geometry-of-sound/the-octave',
    'fifth': '/english/natural-sound/the-geometry-of-sound/the-fifth',
    'fourth': '/english/natural-sound/the-geometry-of-sound/the-fourth',
    'tone': '/english/natural-sound/the-geometry-of-sound/the-tone',
    'pyth': '/english/natural-sound/the-geometry-of-sound/pythagorean-intervals',
    'color': '/english/natural-sound/the-color-of-music', 'complementary': '/english/complementary-files',
    'calculator': '/english/complementary-files/interval-calculator', 'exercises': '/english/complementary-files/exercises',
    'faq': '/english/faq', 'dialogue': '/english/dialogue-and-collaborations',
}

LANGS = {
    'es': dict(file='ES', root='español', name='Español', html='es', paths={
        'natural': 'sonido-natural', 'seikilos': 'sonido-natural/epitafio-de-sícilo',
        'precision': 'sonido-natural/la-precisión-de-la-naturaleza', 'geometry': 'sonido-natural/geometría-del-sonido',
        'octave': 'sonido-natural/geometría-del-sonido/la-octava', 'fifth': 'sonido-natural/geometría-del-sonido/quinta-perfecta',
        'fourth': 'sonido-natural/geometría-del-sonido/cuarta-perfecta', 'tone': 'sonido-natural/geometría-del-sonido/tono',
        'pyth': 'sonido-natural/geometría-del-sonido/intervalos-pitagóricos',
        'color': 'sonido-natural/el-color-de-la-música', 'complementary': 'archivos-complementarios',
        'calculator': 'archivos-complementarios/calculadora-de-intervalos',
        'exercises': 'archivos-complementarios/ejemplos-musicales', 'faq': 'preguntas-y-respuestas-pr',
        'dialogue': 'diálogo-y-colaboraciones'},
        home='Inicio', write=('Escríbeme', 'Si quieres hablar del libro, de un taller o de una colaboración, escríbeme'),
        companion='Compañero del libro', amazon='Amazon', author='Página del autor'),
    'fr': dict(file='FR', root='francais', name='Français', html='fr', paths={
        'natural': 'son-naturel', 'seikilos': 'son-naturel/epitaphe-de-seikilos',
        'precision': 'son-naturel/la-precision-de-la-nature', 'geometry': 'son-naturel/la-geometrie-du-son',
        'octave': 'son-naturel/la-geometrie-du-son/l-octave', 'fifth': 'son-naturel/la-geometrie-du-son/la-quinte',
        'fourth': 'son-naturel/la-geometrie-du-son/la-quarte', 'tone': 'son-naturel/la-geometrie-du-son/le-ton',
        'pyth': 'son-naturel/la-geometrie-du-son/intervalles-pythagoriciens',
        'color': 'son-naturel/la-couleur-de-la-musique', 'complementary': 'fichiers-complementaires',
        'calculator': 'fichiers-complementaires/calculateur-d-intervalles',
        'exercises': 'fichiers-complementaires/exercices', 'faq': 'faq-fr', 'dialogue': 'dialogue-et-collaborations'},
        home='Accueil', write=('Écrivez-moi', 'Pour parler du livre, d’un atelier ou d’une collaboration, écrivez-moi'),
        companion='Compagnon du livre', amazon='Amazon', author='Page de l’auteur'),
    'nl': dict(file='NL', root='nederlands', name='Nederlands', html='nl', paths={
        'natural': 'natuurlijke-klank', 'seikilos': 'natuurlijke-klank/grafschrift-van-seikilos',
        'precision': 'natuurlijke-klank/precisie-van-de-natuur', 'geometry': 'natuurlijke-klank/geometrie-van-de-klank',
        'octave': 'natuurlijke-klank/geometrie-van-de-klank/het-octaaf',
        'fifth': 'natuurlijke-klank/geometrie-van-de-klank/de-kwint',
        'fourth': 'natuurlijke-klank/geometrie-van-de-klank/de-kwart',
        'tone': 'natuurlijke-klank/geometrie-van-de-klank/de-hele-toon',
        'pyth': 'natuurlijke-klank/geometrie-van-de-klank/pythagoreische-intervallen',
        'color': 'natuurlijke-klank/kleur-van-de-muziek', 'complementary': 'aanvullende-bestanden',
        'calculator': 'aanvullende-bestanden/intervalcalculator', 'exercises': 'aanvullende-bestanden/oefeningen',
        'faq': 'veelgestelde-vragen', 'dialogue': 'dialoog-en-samenwerking'},
        home='Start', write=('Schrijf mij', 'Wilt u praten over het boek, een workshop of een samenwerking? Schrijf mij'),
        companion='Begeleidende site', amazon='Amazon', author='Auteurspagina'),
    'de': dict(file='DE', root='deutsch', name='Deutsch', html='de', paths={
        'natural': 'natuerlicher-klang', 'seikilos': 'natuerlicher-klang/das-seikilos-epitaph',
        'precision': 'natuerlicher-klang/praezision-der-natur', 'geometry': 'natuerlicher-klang/geometrie-des-klangs',
        'octave': 'natuerlicher-klang/geometrie-des-klangs/die-oktave',
        'fifth': 'natuerlicher-klang/geometrie-des-klangs/die-quinte',
        'fourth': 'natuerlicher-klang/geometrie-des-klangs/die-quarte',
        'tone': 'natuerlicher-klang/geometrie-des-klangs/der-ganzton',
        'pyth': 'natuerlicher-klang/geometrie-des-klangs/pythagoreische-intervalle',
        'color': 'natuerlicher-klang/farbe-der-musik', 'complementary': 'ergaenzende-dateien',
        'calculator': 'ergaenzende-dateien/intervallrechner', 'exercises': 'ergaenzende-dateien/uebungen',
        'faq': 'haeufige-fragen', 'dialogue': 'dialog-und-zusammenarbeit'},
        home='Start', write=('Schreiben Sie mir', 'Wenn Sie über das Buch, einen Workshop oder eine Zusammenarbeit sprechen möchten, schreiben Sie mir'),
        companion='Begleitseite', amazon='Amazon', author='Autorenseite'),
}

NAV_ORDER = [('entry', None), ('natural', ['seikilos', 'precision', 'geometry', '-octave', '-fifth', '-fourth', '-tone', '-pyth', 'color']),
             ('complementary', ['calculator', 'exercises']), ('faq', None), ('dialogue', None)]
MENU_EN = {'Natural Sound': 'natural', 'Seikilos epitaph': 'seikilos', 'The Geometry of Sound': 'geometry',
           'The Octave': 'octave', 'Pythagorean Intervals': 'pyth', 'The Fifth': 'fifth', 'The Fourth': 'fourth',
           'The Tone': 'tone', 'The Color of Music': 'color', 'Precision of Nature': 'precision',
           'Complementary Files': 'complementary', 'Interval Calculator': 'calculator', 'Exercises': 'exercises',
           'Dialogue and Collaborations': 'dialogue', 'FAQ': 'faq'}

APP_KEYS = {k: en.APPS[EN_PATH[k]] for k in EN_PATH if EN_PATH[k] in en.APPS}


def md_inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)', r'<em>\1</em>', t)
    return t


def parse(md):
    secs, cur, menu = [], None, {}
    for line in md.splitlines():
        if line.startswith('## '):
            cur = {'title': line[3:].strip(), 'lines': []}
            secs.append(cur)
            continue
        if cur is not None:
            cur['lines'].append(line)
    menu_sec = next(s for s in secs if s['title'].lower().startswith('men'))
    for l in menu_sec['lines']:
        m = re.match(r'^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|$', l)
        if m and m.group(1) in MENU_EN:
            menu[MENU_EN[m.group(1)]] = m.group(2)
    portada = next((s for s in secs if s['title'].startswith('Portada')), None)
    button = None
    if portada:
        for l in portada['lines']:
            m = re.search(r'\*\*(.+?)\*\*', l)
            if m:
                button = m.group(1)
    content = [s for s in secs if not s['title'].lower().startswith('men') and not s['title'].startswith('Portada')]
    assert len(content) == 16, (len(content), [s['title'] for s in content])
    pages = dict(zip(KEYS, content))
    return menu, button, pages


def url(L, key):
    if key == 'entry':
        return '/' + L['root'] + '/'
    return '/' + L['root'] + '/' + L['paths'][key] + '/'


def render(L, key, lines, book_url):
    blocks, para = [], []
    for l in lines:
        s = l.strip()
        if s == '---':
            continue
        if not s:
            if para:
                blocks.append(para); para = []
            continue
        para.append(s)
    if para:
        blocks.append(para)
    # title
    title = ''
    if blocks and re.fullmatch(r'\*\*(.+)\*\*', blocks[0][0]):
        title = re.fullmatch(r'\*\*(.+)\*\*', blocks[0][0]).group(1)
        blocks[0] = blocks[0][1:]
        if not blocks[0]:
            blocks = blocks[1:]
    out, in_det, apps_done = [], False, False
    nav_seq = {'first': ['seikilos', 'geometry', 'color', 'precision'], 'second': ['calculator', 'exercises']}
    group = None

    def apps():
        nonlocal apps_done
        if apps_done:
            return
        apps_done = True
        for f, h in APP_KEYS.get(key, []):
            if L.get('html') == 'es':
                f = f.replace('?lang=en', '?lang=es')
            out.append(f'<div class="app"><iframe src="/apps/{f}" title="Interactive app" loading="lazy" style="height:{h}px" data-autoh="1"></iframe></div>')

    for b in blocks:
        first = b[0]
        if first.startswith('[desplegable]'):
            apps()
            if in_det:
                out.append('</div></details>')
            summ = first[len('[desplegable]'):].strip().strip('*').strip()
            rest = b[1:]
            if not summ:
                in_det = False
                # navigation block of the entry page
                lis = []
                for l in rest:
                    if l.startswith('[▼]'):
                        if lis:
                            out.append('<ul class="nav-list">' + ''.join(lis) + '</ul>'); lis = []
                        group = 'first' if group is None else 'second'
                        k = 'natural' if group == 'first' else 'complementary'
                        out.append(f'<h3><a href="{url(L, k)}">{md_inline(l[3:].strip())}</a></h3>')
                        seq = list(nav_seq[group])
                    elif l.startswith('▶'):
                        k = seq.pop(0) if seq else None
                        txt = md_inline(l[1:].strip())
                        lis.append(f'<li><a href="{url(L, k)}">{txt}</a></li>' if k else f'<li>{txt}</li>')
                    elif l.startswith('[▲]'):
                        continue
                    elif l.startswith('[▶]'):
                        if lis:
                            out.append('<ul class="nav-list">' + ''.join(lis) + '</ul>'); lis = []
                        t = l[3:].strip()
                        k = 'faq' if 'FAQ' in t or 'Frag' in t or 'vragen' in t.lower() or 'Pregunt' in t else 'dialogue'
                        out.append(f'<h3><a href="{url(L, k)}">{md_inline(t)}</a></h3>')
                if lis:
                    out.append('<ul class="nav-list">' + ''.join(lis) + '</ul>')
                continue
            out.append(f'<details><summary>{md_inline(summ)}</summary><div class="det">')
            in_det = True
            b = rest
            if not b:
                continue
            first = b[0]
        if all(x.startswith('- ') for x in b):
            out.append('<ul>' + ''.join(f'<li>{md_inline(x[2:])}</li>' for x in b) + '</ul>')
            continue
        if len(b) == 1 and re.fullmatch(r'\*\*(.+)\*\*', first):
            out.append(f'<h3>{md_inline(re.fullmatch(r"[*][*](.+)[*][*]", first).group(1))}</h3>')
            continue
        if key == 'entry' and b is blocks[-1] and len(b) == 1 and len(first) < 40:
            out.append(f'<p><a class="btn" href="{book_url}">{md_inline(first)}</a></p>')
            continue
        # mixed block: list items or lines
        if any(x.startswith('- ') for x in b):
            items = [x for x in b if x.startswith('- ')]
            for x in b:
                if not x.startswith('- '):
                    out.append(f'<p>{md_inline(x)}</p>')
            out.append('<ul>' + ''.join(f'<li>{md_inline(x[2:])}</li>' for x in items) + '</ul>')
            continue
        out.append('<p>' + '<br>'.join(md_inline(x) for x in b) + '</p>')
    if in_det:
        out.append('</div></details>')
    apps()
    return title, '\n'.join(out)


def nav_html(L, menu, current_key):
    items = []
    for k, subs in NAV_ORDER:
        label = L['home'] if k == 'entry' else menu.get(k, k)
        cls = ' class="here"' if k == current_key else ''
        if subs:
            sub = ''
            for s in subs:
                dash = s.startswith('-')
                s2 = s.lstrip('-')
                c2 = ' class="here"' if s2 == current_key else ''
                sub += f'<li><a href="{url(L, s2)}"{c2}>{"— " if dash else ""}{html.escape(menu.get(s2, s2))}</a></li>'
            items.append(f'<li><a href="{url(L, k)}"{cls}>{html.escape(label)}</a><ul>{sub}</ul></li>')
        else:
            items.append(f'<li><a href="{url(L, k)}"{cls}>{html.escape(label)}</a></li>')
    return '<ul class="menu">' + ''.join(items) + '</ul>'


def header_langs(active):
    links = [('/the-book-companion/', 'The Book Companion', None), ('/english/', 'English', 'en')]
    links += [(url(LANGS[c], 'entry'), LANGS[c]['name'], c) for c in LANGS]
    return ''.join(f'<a href="{h}"{" class=\"on\"" if c == active else ""}>{t}</a>' for h, t, c in links) + \
''


TEMPLATE = '''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{page_title}</title>
<link rel="icon" href="/img/logo.png">
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
<header class="top">
  <a class="brand" href="{home}"><img src="/img/book-{code}.webp" alt="{book}"><span>{book}</span></a>
  <nav class="langs">{langs}</nav>
</header>
<div class="wrap">
  <aside class="side">{nav}</aside>
  <main>
    <h1>{h1}</h1>
{images}
{body}
  </main>
</div>
<footer class="foot">© 2026 Mario Maurano · <a href="{author_url}">{author}</a> | <a href="{amazon_url}">{amazon}</a></footer>
<script src="/js/site.js"></script>
</body>
</html>
'''

MAILBLK = {
    'es': '<p class="mail"><a class="btn" href="mailto:contacto@musicmotionsuite.com">Escribir un correo</a> <span class="addr">contacto@musicmotionsuite.com</span> <button type="button" class="copy" onclick="navigator.clipboard.writeText(\'contacto@musicmotionsuite.com\').then(()=>{this.textContent=\'Copiada ✓\'})">Copiar dirección</button></p>',
    'fr': '<p class="mail"><a class="btn" href="mailto:contacto@musicmotionsuite.com">Écrire un courriel</a> <span class="addr">contacto@musicmotionsuite.com</span> <button type="button" class="copy" onclick="navigator.clipboard.writeText(\'contacto@musicmotionsuite.com\').then(()=>{this.textContent=\'Copiée ✓\'})">Copier l’adresse</button></p>',
    'nl': '<p class="mail"><a class="btn" href="mailto:contacto@musicmotionsuite.com">Een e-mail schrijven</a> <span class="addr">contacto@musicmotionsuite.com</span> <button type="button" class="copy" onclick="navigator.clipboard.writeText(\'contacto@musicmotionsuite.com\').then(()=>{this.textContent=\'Gekopieerd ✓\'})">Adres kopiëren</button></p>',
    'de': '<p class="mail"><a class="btn" href="mailto:contacto@musicmotionsuite.com">E-Mail schreiben</a> <span class="addr">contacto@musicmotionsuite.com</span> <button type="button" class="copy" onclick="navigator.clipboard.writeText(\'contacto@musicmotionsuite.com\').then(()=>{this.textContent=\'Kopiert ✓\'})">Adresse kopieren</button></p>',
}

AUTHOR_URL = 'https://sites.google.com/view/mario-maurano/english'


def main():
    books = {b[0]: b for b in en.BOOKS}
    for code, L in LANGS.items():
        src = 'sitio-libro-ES.md' if code == 'es' else SRC.format(L['file'])
        md = open(src, encoding='utf-8').read()
        menu, button, pages = parse(md)
        L['button'] = button
        bt = books[code]
        for key in KEYS:
            title, body = render(L, key, pages[key]['lines'], bt[3])
            if key == 'seikilos':
                marvel = open('/mnt/user-data/uploads/Work/mariomaurano-site/_src/apps/final--The-Marvel-Code.txt', encoding='utf-8').read()
                k = body.rfind('</div></details>')
                body = body[:k] + '<div class="marvel">' + marvel + '</div>' + body[k:] if k > 0 else body
            if key == 'dialogue':
                h, t = L['write']
                body += f'\n<h3>{h}</h3>\n<p>{t}:</p>\n' + MAILBLK[code]
            imgs = ''
            if key == 'seikilos':
                imgs = f'<figure><img src="/img/seikilos-{code}.png" alt="Seikilos" loading="lazy"></figure>'
            if key == 'exercises':
                imgs = ''.join(f'<figure><img src="/img/{f}" alt="" loading="lazy"></figure>' for f in ('exercise-thirds-en.svg', 'exercise-two-bars-en.svg'))
            if key == 'dialogue':
                imgs = '<figure><img src="/img/mario-maurano.jpg" alt="Mario Maurano" loading="lazy"></figure>'
            p = url(L, key)
            doc = TEMPLATE.format(lang=L['html'], page_title=html.escape(f'{title} · {bt[1]}'), home=url(L, 'entry'),
                                  code=code, book=html.escape(bt[1]), langs=header_langs(code),
                                  nav=nav_html(L, menu, key), h1=md_inline(title), images=imgs, body=body,
                                  author_url=AUTHOR_URL, author=L['author'], amazon_url=bt[3], amazon=L['amazon'])
            depth = len([x for x in p.strip('/').split('/') if x])
            doc = en.relativize(doc, depth)
            d = os.path.join(OUT, p.strip('/'))
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(doc)
        print('built', code, len(KEYS), 'pages; button:', button)


if __name__ == '__main__':
    main()
