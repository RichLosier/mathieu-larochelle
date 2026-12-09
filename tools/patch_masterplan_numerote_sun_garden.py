import json, re, os, subprocess
from PIL import Image
M = 'mirror'
NUM = 'num'
# 1) images : plan-02..06 <- pages numerotees 1..5 (memes noms de fichiers)
for lvl in range(1, 6):
    n = lvl + 1
    src = Image.open(f'{NUM}/p{lvl}.png').convert('RGB')
    big = f'{M}/assets/v3/sun-garden/plan-{n:02d}.webp'
    subprocess.run(['cwebp', '-quiet', '-q', '82', '-m', '6', f'{NUM}/p{lvl}.png', '-o', big], check=True)
    th = src.copy(); th.thumbnail((480, 480 * 2), Image.LANCZOS)
    th.save(f'{NUM}/t{lvl}.png')
    subprocess.run(['cwebp', '-quiet', '-q', '82', '-m', '6', f'{NUM}/t{lvl}.png', '-o', f'{M}/assets/v3/sun-garden/plan-{n:02d}-480.webp'], check=True)
# 2) PDF numerote (5 niveaux) a partir des rendus 3200 px
import fitz, io
from PIL import JpegImagePlugin  # noqa: F401 (enregistre l'encodeur JPEG)
pdf = f'{M}/assets/docs/sun-garden-master-plan-numerote.pdf'
doc = fitz.open()
for i in range(1, 6):
    im = Image.open(f'{NUM}/p{i}.png').convert('RGB')
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=85, optimize=True, progressive=True)
    w, h = im.size[0] * 0.24, im.size[1] * 0.24
    pg = doc.new_page(width=w, height=h)
    pg.insert_image(pg.rect, stream=buf.getvalue())
doc.set_metadata({'title': 'Master plan Sun Garden - niveaux 1 a 5 (numéros d unités)'})
doc.save(pdf, garbage=4, deflate=True)
size_mo = os.path.getsize(pdf) / 1e6
size_lbl = f"{size_mo:.1f} Mo".replace('.', ',')
print('pdf', size_lbl)
TITLES = {
    2: "Master plan numéroté · niveau 1 · réception, piscine, pool bar",
    3: "Master plan numéroté · niveau 2",
    4: "Master plan numéroté · niveau 3",
    5: "Master plan numéroté · niveau 4",
    6: "Master plan numéroté · niveau 5 · restaurant, coworking, gym, spa",
}
OLD = {
    2: "Plan du 1er niveau · réception, piscine, pool bar",
    3: "Plan du 2e niveau", 4: "Plan du 3e niveau", 5: "Plan du 4e niveau",
    6: "Plan du 5e niveau · restaurant, coworking, gym, spa",
}
MASTER_OLD = {"url": "assets/v3/sun-garden/plan-01.webp", "title": "Master plan Sun Garden", "n": 1}
MASTER_NEW = {"url": "assets/docs/sun-garden-master-plan-numerote.pdf", "title": "Master plan numéroté · niveaux 1 à 5", "n": 5, "size": size_lbl}

def fix_project(p):
    assert p['id'] == 'sun-garden'
    for pl in p['plans']:
        mm = re.search(r'plan-(\d\d)\.webp$', pl['src'])
        k = int(mm.group(1))
        if k in TITLES:
            assert pl['title'] == OLD[k], pl
            pl['title'] = TITLES[k]
    assert p['docs']['master'] == MASTER_OLD, p['docs']['master']
    p['docs']['master'] = MASTER_NEW

# 3) projects-live.json (copie de reference)
f = f'{M}/projects-live.json'
raw = open(f, encoding='utf-8').read()
d = json.loads(raw)
fix_project(next(p for p in d['projects'] if p['id'] == 'sun-garden'))
open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2 if '\n  ' in raw[:200] else None) + ('\n' if raw.endswith('\n') else ''))

# 4) data.js : remplacements textuels exacts dans le bloc du projet sun-garden (une occurrence chacun)
f = f'{M}/data.js'
s = open(f, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a)
    return s.replace(a, b)
for k in TITLES:
    a = '{"title":"%s","src":"assets/v3/sun-garden/plan-%02d.webp"' % (OLD[k], k)
    s = rep(s, a, '{"title":"%s","src":"assets/v3/sun-garden/plan-%02d.webp"' % (TITLES[k], k))
s = rep(s, '"master":{"url":"assets/v3/sun-garden/plan-01.webp","title":"Master plan Sun Garden","n":1}',
        '"master":' + json.dumps(MASTER_NEW, ensure_ascii=False, separators=(',', ':')))
open(f, 'w', encoding='utf-8').write(s)

# 5) projets/sun-garden.html : bouton Master plan + legendes des plans 02..06
f = f'{M}/projets/sun-garden.html'
h = open(f, encoding='utf-8').read()
h = rep(h, "<a class='pg-docbtn' data-kind='master' href='/assets/v3/sun-garden/plan-01.webp' target='_blank' rel='noopener'><strong>Master plan</strong><small>image du master plan publiée par le promoteur</small></a>",
        "<a class='pg-docbtn' data-kind='master' href='/assets/docs/sun-garden-master-plan-numerote.pdf' target='_blank' rel='noopener'><strong>Master plan</strong><small>numéros d&#x27;unités, niveaux 1 à 5 (PDF, %s)</small></a>" % size_lbl)
import html as H
for k in TITLES:
    o, n = H.escape(OLD[k], quote=True).replace('&#x27;', "&#x27;"), H.escape(TITLES[k])
    a = f"<img src='/assets/v3/sun-garden/plan-{k:02d}-480.webp' alt='{o}'"
    h = rep(h, a, f"<img src='/assets/v3/sun-garden/plan-{k:02d}-480.webp' alt='{n}'")
    seg_start = h.index(f"plan-{k:02d}-480.webp")
    cap_a = f"<figcaption>{o}</figcaption>"
    idx = h.index(cap_a, seg_start)
    h = h[:idx] + f"<figcaption>{n}</figcaption>" + h[idx + len(cap_a):]
open(f, 'w', encoding='utf-8').write(h)
print('ok')
