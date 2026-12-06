# Tự động cập nhật trang theo dõi nhiệm vụ xã Tân Mỹ (index.html) từ:
#  (1) trang tỉnh (index.html của kho dohungdtd-lgtm/qti-theodoi-nhiemvu): gỡ nhiệm vụ tỉnh đã ghi "Đã hoàn thành", cập nhật hạn
#  (2) thư mục Drive "Tân Mỹ" (danh sách tệp/thư mục MỚI lấy bằng công cụ Google Drive): gắn liên kết minh chứng
#  (3) tùy chọn: tệp JSON nhiệm vụ mới xã phải làm (cùng cấu trúc với S.tasks) để bổ sung
# usage: python3 tools/capnhat.py <tinh_index.html> <drive_moi.json|-> <them.json|-> <giờ cập nhật YYYY-MM-DDTHH:MM>
# Ghi đè index.html trong thư mục kho; in báo cáo JSON.
import json, re, sys, os
tinh, drv, them, cap = sys.argv[1:5]
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
h = open(P, encoding='utf-8').read()
m = re.search(r'(<script type="application/json" id="du-lieu">)(.*?)(</script>)', h, re.S)
S = json.loads(m.group(2))
ROOT = S['drive'].rstrip('/').split('/')[-1].split('?')[0]
S.setdefault('thuMuc', {})          # id thư mục con trên Drive -> tên (mã nhiệm vụ)
S.setdefault('daCo', [])            # id tệp Drive đã ghi nhận
th = open(tinh, encoding='utf-8').read()
D = json.loads(re.search(r'<script[^>]*id="du-lieu"[^>]*>(.*?)</script>', th, re.S).group(1))
T = {t['ma']: t for t in D['tasks']}
bc = {'go_bo': [], 'doi_han': [], 'minh_chung_moi': [], 'them_moi': [], 'khong_ro_ma': []}
# (1) đối chiếu trang tỉnh
keep = []
for t in S['tasks']:
    x = T.get(t['ma'])
    if x and x.get('trangThai') == 'Đã hoàn thành':
        bc['go_bo'].append(t['ma']); continue
    if x:
        nh = (x.get('han') or '')[:10] or None
        if nh and nh != t.get('han'):
            bc['doi_han'].append(f"{t['ma']}: {t.get('han')} -> {nh}"); t['han'] = nh
    keep.append(t)
S['tasks'] = keep
# (3) bổ sung nhiệm vụ mới
if them != '-':
    have = {t['ma'] for t in S['tasks']}
    for t in json.load(open(them, encoding='utf-8')):
        if t['ma'] not in have:
            t.setdefault('mcTT', 'CHƯA CÓ'); t.setdefault('mc', 'Không có tệp nào mang mã này'); t.setdefault('mcLinks', [])
            t.setdefault('tt', 'Chưa thực hiện'); t.setdefault('kq', ''); t.setdefault('cn', '')
            S['tasks'].append(t); bc['them_moi'].append(t['ma'])
# (2) minh chứng mới trên Drive
code = lambda s: (lambda r: r.group(1).replace('_', '-').upper() + '-' + r.group(2) if r else None)(re.match(r'\s*(NV[-_][A-Z]+)[-_ ]?0*?(\d{3})', s or '', re.I))
TK = {t['ma']: t for t in S['tasks']}
if drv != '-':
    F = json.load(open(drv, encoding='utf-8'))
    F = F.get('files', F) if isinstance(F, dict) else F
    for f in F:
        if f.get('mimeType', '').endswith('folder'):
            S['thuMuc'][f['id']] = f['title']
    for f in F:
        if f['id'] in S['daCo']: continue
        isdir = f.get('mimeType', '').endswith('folder')
        if isdir and f.get('parentId') != ROOT: continue
        ma = code(f['title']) if (isdir or f.get('parentId') == ROOT) else (code(S['thuMuc'].get(f.get('parentId'), '')) or code(f['title']))
        if not ma: bc['khong_ro_ma'].append(f['title']); continue
        S['daCo'].append(f['id'])
        t = TK.get(ma)
        if not t: continue
        u = f"https://drive.google.com/drive/folders/{f['id']}" if isdir else f"https://drive.google.com/file/d/{f['id']}/view"
        L = t.setdefault('mcLinks', [])
        if isdir:
            if L: continue
            L.append({'t': 'Thư mục ' + ma, 'u': u})
        else:
            t['mcLinks'] = [x for x in L if not x['t'].startswith('Thư mục ')] + [{'t': f['title'], 'u': u}]
        if t.get('mcTT') == 'CHƯA CÓ':
            t['mcTT'] = 'Đã có'; t['mc'] = f['title']
        elif not isdir and f['title'] not in (t.get('mc') or ''):
            t['mc'] = ((t.get('mc') or '') + '; ' + f['title']).strip('; ')
        bc['minh_chung_moi'].append(f"{ma}: {f['title']}")
n = len(S['tasks']); S['capNhat'] = cap
nd = []
if bc['go_bo']: nd.append(f"Gỡ {len(bc['go_bo'])} nhiệm vụ tỉnh đã ghi hoàn thành: {', '.join(bc['go_bo'])}")
if bc['them_moi']: nd.append(f"Bổ sung {len(bc['them_moi'])} nhiệm vụ mới: {', '.join(bc['them_moi'])}")
if bc['doi_han']: nd.append('Đổi hạn theo trang tỉnh: ' + '; '.join(bc['doi_han']))
if bc['minh_chung_moi']: nd.append(f"Ghi nhận {len(bc['minh_chung_moi'])} minh chứng mới trên Drive")
if nd:
    S['log'].append({'luc': cap, 'ai': 'Tự động (Claude)', 'nd': '. '.join(nd) + f'. Còn {n} nhiệm vụ.'})
js = json.dumps(S, ensure_ascii=False).replace('</', '<\\/')
h = h[:m.start(2)] + js + h[m.end(2):]
h = re.sub(r'<p class="lead">\d+ nhiệm vụ cấp trên giao', f'<p class="lead">{n} nhiệm vụ cấp trên giao', h)
h = re.sub(r'Minh chứng đối chiếu với thư mục Drive "Tân Mỹ" ngày [\d/]+', f'Minh chứng đối chiếu với thư mục Drive "Tân Mỹ" ngày {cap[8:10]}/{cap[5:7]}/{cap[:4]}', h)
open(P, 'w', encoding='utf-8').write(h)
from collections import Counter
bc['con_lai'] = n; bc['minh_chung'] = dict(Counter(t['mcTT'] for t in S['tasks']))
bc['chua_co_minh_chung'] = [t['ma'] for t in S['tasks'] if t['mcTT'] == 'CHƯA CÓ']
bc['thay_doi'] = bool(nd)
print(json.dumps(bc, ensure_ascii=False, indent=1))
