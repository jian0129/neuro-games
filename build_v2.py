"""폰트 조각 선택·복사, 아이콘 생성, 서비스 워커 작성."""
import re, os, shutil, glob, json, hashlib
from PIL import Image, ImageDraw

ROOT = '/home/claude/pwa'
B = '/home/claude/build'  # npm pack @fontsource/jua @fontsource/gowun-dodum 후 압축 푼 폴더
os.makedirs(f'{ROOT}/assets/fonts', exist_ok=True)
os.makedirs(f'{ROOT}/assets/icons', exist_ok=True)

# ---------- 1. 폰트: 페이지에 쓰인 글자를 덮는 조각만 ----------
chars = set()
for f in ['index.html', 'brain_map_v2.html', 'tis_challenge_v2.html', 'artifact_hunter_v2.html', 'paper_judge_v2.html', 'pwa_v2.js']:
    chars |= set(open(f'{ROOT}/{f}', encoding='utf-8').read())
chars |= set(chr(c) for c in range(0x20, 0x7F))  # ASCII 전체
cps = {ord(c) for c in chars}

def ranges(s):
    out = []
    for part in s.split(','):
        part = part.strip().replace('U+', '')
        if '-' in part:
            a, b = part.split('-'); out.append((int(a, 16), int(b, 16)))
        elif '?' in part:
            out.append((int(part.replace('?', '0'), 16), int(part.replace('?', 'F'), 16)))
        else:
            out.append((int(part, 16), int(part, 16)))
    return out

css_out, used = [], []
for pkg, fam in [('x_fontsource-jua-5.3.1', 'Jua'), ('x_fontsource-gowun-dodum-5.3.1', 'Gowun Dodum')]:
    css = open(f'{B}/{pkg}/package/400.css', encoding='utf-8').read()
    for block in re.findall(r'@font-face\s*{[^}]*}', css):
        m = re.search(r"url\(\./files/([^)]+?\.woff2)\)", block)
        ur = re.search(r'unicode-range:\s*([^;]+);', block)
        if not m or not ur:
            continue
        rs = ranges(ur.group(1))
        if not any(a <= c <= b for c in cps for a, b in rs):
            continue
        fn = m.group(1)
        shutil.copy(f'{B}/{pkg}/package/files/{fn}', f'{ROOT}/assets/fonts/{fn}')
        used.append(fn)
        css_out.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:400;font-display:swap;"
                       f"src:url(./{fn}) format('woff2');unicode-range:{ur.group(1).strip()}}}")
open(f'{ROOT}/assets/fonts/fonts_v2.css', 'w', encoding='utf-8').write(
    '/* Jua, Gowun Dodum (SIL Open Font License 1.1) — fontsource 조각 중 이 앱에 쓰인 글자만 */\n' + '\n'.join(css_out) + '\n')
# 글자가 모두 덮였는지 확인
cover = {fam: set() for fam in ['Jua', 'Gowun Dodum']}
for line in css_out:
    fam = 'Jua' if "'Jua'" in line else 'Gowun Dodum'
    for a, b in ranges(re.search(r'unicode-range:([^}]+)}', line).group(1)):
        cover[fam] |= set(range(a, b + 1))
hangul = {c for c in cps if 0xAC00 <= c <= 0xD7A3}
for fam, s in cover.items():
    print(fam, '한글 미포함 글자 수:', len(hangul - s))
print('폰트 조각', len(used), '개,', round(sum(os.path.getsize(f'{ROOT}/assets/fonts/{f}') for f in used) / 1024), 'KB')

# ---------- 2. 아이콘: 마스코트 뉴로 ----------
def nuro(size, maskable=False, bg=(255, 244, 230)):
    S = size * 4
    im = Image.new('RGBA', (S, S), bg + (255,))
    d = ImageDraw.Draw(im)
    if not maskable:
        # 둥근 사각 배경 (크림) + 테두리 그림자
        pass
    k = S / 36 * (0.62 if maskable else 0.86)   # 마스커블은 안전 영역(가운데 80%) 안에
    ox = S / 2 - 18 * k; oy = S / 2 - 18 * k + (0 if maskable else S * 0.01)
    P = lambda x, y: (ox + x * k, oy + y * k)
    def circ(cx, cy, r, fill, w=0, out=None):
        x0, y0 = P(cx - r, cy - r); x1, y1 = P(cx + r, cy + r)
        d.ellipse([x0, y0, x1, y1], fill=fill, outline=out, width=int(w * k) if w else 0)
    ink = (61, 47, 92)
    circ(18, 18, 16, ink)                       # 외곽선
    circ(18, 18, 14, (255, 158, 177))           # 얼굴
    circ(13, 16, 2, ink); circ(23, 16, 2, ink)  # 눈
    circ(10, 21, 2, (255, 122, 149)); circ(26, 21, 2, (255, 122, 149))
    # 웃는 입 (Q13,22 → 23,22 , 제어점 18,27)
    pts = []
    for i in range(41):
        t = i / 40
        x = (1 - t) ** 2 * 13 + 2 * (1 - t) * t * 18 + t ** 2 * 23
        y = (1 - t) ** 2 * 22 + 2 * (1 - t) * t * 27 + t ** 2 * 22
        pts.append(P(x, y))
    d.line(pts, fill=ink, width=int(2.5 * k), joint='curve')
    for p in (pts[0], pts[-1]):
        r = 1.25 * k; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=ink)
    return im.resize((size, size), Image.LANCZOS).convert('RGB')

nuro(192).save(f'{ROOT}/assets/icons/icon-192_v2.png')
nuro(512).save(f'{ROOT}/assets/icons/icon-512_v2.png')
nuro(512, maskable=True).save(f'{ROOT}/assets/icons/icon-maskable-512_v2.png')
nuro(180).save(f'{ROOT}/assets/icons/apple-touch-icon_v2.png')

# ---------- 3. 서비스 워커 ----------
files = ['./', 'index.html', 'brain_map_v2.html', 'tis_challenge_v2.html', 'artifact_hunter_v2.html', 'paper_judge_v2.html', 'pwa_v2.js', 'manifest_v2.webmanifest',
         'assets/fonts/fonts_v2.css'] + [f'assets/fonts/{f}' for f in sorted(used)] + \
        [f'assets/icons/{f}' for f in sorted(os.listdir(f'{ROOT}/assets/icons'))]
h = hashlib.sha1()
for f in files[1:]:
    h.update(open(f'{ROOT}/{f}', 'rb').read())
ver = h.hexdigest()[:8]
sw = f"""/* 뉴로의 뇌 게임 서비스 워커 — build_v2.py가 만듦. 파일을 고치면 build를 다시 돌려 VERSION을 바꾸세요. */
const VERSION='neuro-games-v2-{ver}';
const ASSETS={json.dumps(files, ensure_ascii=False)};
self.addEventListener('install',e=>{{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(ASSETS)))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('neuro-games-')&&k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener('message',e=>{{if(e.data==='skip')self.skipWaiting()}});
self.addEventListener('fetch',e=>{{
 const req=e.request;if(req.method!=='GET')return;
 const url=new URL(req.url);if(url.origin!==location.origin)return;
 /* 글꼴·아이콘: 캐시 먼저 / 페이지·스크립트: 네트워크 먼저, 끊기면 캐시 */
 if(url.pathname.includes('/assets/')){{
  e.respondWith(caches.match(req).then(r=>r||fetch(req).then(res=>{{const cp=res.clone();caches.open(VERSION).then(c=>c.put(req,cp));return res}})));
  return;
 }}
 e.respondWith(fetch(req).then(res=>{{if(res.ok){{const cp=res.clone();caches.open(VERSION).then(c=>c.put(req,cp))}}return res}})
  .catch(()=>caches.match(req,{{ignoreSearch:true}}).then(r=>r||(req.mode==='navigate'?caches.match('index.html'):undefined))));
}});
"""
open(f'{ROOT}/sw_v2.js', 'w', encoding='utf-8').write(sw)
print('SW', ver, '캐시 파일', len(files), '개')
