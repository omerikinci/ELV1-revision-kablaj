"""Parça modüllerini kütüphane + katalog dosyalarına derler.

Kullanım:
  python3 araclar/derle.py <cikis_klasoru>                 # repo dosyaları + tüm parça modülleri
  python3 araclar/derle.py <cikis_klasoru> --sadece af40   # yalnız o modülün sayfası ve girdileri (test için)

Repo kökündeki kütüphanenin ilk TABAN_GIRDI girdisi ve katalogun ilk TABAN_SAYFA sayfası
(eski konnektörler + güç parçaları) aynen korunur, ardından SIRA'daki modüller eklenir.

Bir parça modülü (araclar/parcalar/<ad>.py) şunu tanımlar:
  PARCA = dict(
    brand='KLS', part='L-KLS4-EC1101S-5A-L15-5', desc='tek satır açıklama',
    source='https://ürün sayfası', source_label='Ürün sayfası ve teknik çizim',
    note='pin numaralandırma kaynağı / doğrulanması gerekenler (sayfanın altına yazılır)',
    pins=('A', 'C', 'B', 'S1', 'S2'),           # her görünüşte beklenen terminal adları
    views=[  # (görünüş adı, yükseklik px, çizim fonksiyonu f(d), [opsiyonel: bu görünüşün terminal adları])
      ('Üst görünüş', 220, ust),
      ('Bağlantı sembolü', 160, sembol),
    ],
    w=316,                                       # grup genişliği (opsiyonel, en çok 460)
  )
Çizim fonksiyonu Drawing nesnesine (0,0)-(w,h) içinde çizer; terminaller ortak.port()/lead()/stub() ile.
"""
from pathlib import Path
import importlib.util, json, copy, sys, math
import xml.etree.ElementTree as E
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import Drawing, graph, INK

ROOT = Path(__file__).resolve().parent.parent
CATALOG, LIBRARY = 'ELV1-revision-konnektorler.drawio', 'ELV1-revision-konnektor-kutuphanesi.xml'
TABAN_GIRDI, TABAN_SAYFA = 45, 8
SIRA = ['pcm2004d', 'af40', 'kls4_ec1101s', 'bnc121', 'banana', 'xt60e_m', 'af122',
        'kls1_181b', 'kls1_151', 'header_1x3']
EDGE = {'west': ('x', 0), 'east': ('x', 1), 'north': ('y', 0), 'south': ('y', 1)}

def load(name):
    path = ROOT/'araclar'/'parcalar'/f'{name}.py'
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location(f'parca_{name}', path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.PARCA

def style_of(s):
    return dict(kv.split('=', 1) for kv in s.split(';') if '=' in kv)

def check_terminals(title, ir, w, h, expected):
    names, boxes = [], []
    for obj in ir.findall('./object[@terminal]'):
        name = obj.get('terminal'); names.append(name)
        cell = obj.find('mxCell'); g = cell.find('mxGeometry')
        st = style_of(cell.get('style'))
        x, y, cw, ch = (float(g.get(k)) for k in ('x', 'y', 'width', 'height'))
        assert cell.get('connectable') == '1', (title, name, 'connectable değil')
        axis = st.get('portConstraint'); assert axis in EDGE, (title, name, 'portConstraint yok')
        pts = json.loads(st.get('points', '[]')); assert len(pts) == 1, (title, name, 'tek bağlantı noktası olmalı')
        k, v = EDGE[axis]; assert pts[0][0 if k == 'x' else 1] == v, (title, name, f'bağlantı noktası {axis} kenarında değil')
        assert st.get('pointerEvents') == '1' or 'fillColor' in st, (title, name, 'pointerEvents=1 gerekli')
        assert -0.5 <= x and -0.5 <= y and x+cw <= w+0.5 and y+ch <= h+0.5, (title, name, 'terminal grup sınırı dışında', (x, y, cw, ch), (w, h))
        boxes.append((name, x, y, x+cw, y+ch))
    assert len(names) == len(set(names)), (title, 'tekrarlanan terminal adı', names)
    assert set(names) == set(expected), (title, 'terminal kümesi farklı', sorted(names), sorted(expected))
    for i, a in enumerate(boxes):
        for b in boxes[i+1:]:
            assert a[3] <= b[1] or b[3] <= a[1] or a[4] <= b[2] or b[4] <= a[2], (title, 'terminaller üst üste', a[0], b[0])

def build(names, out, only):
    catalog = E.parse(ROOT/CATALOG).getroot()
    lib = E.parse(ROOT/LIBRARY).getroot()
    entries = json.loads(lib.text)[:TABAN_GIRDI]
    for page in list(catalog)[TABAN_SAYFA:]:
        catalog.remove(page)
    if only:
        entries = []
        for page in list(catalog):
            catalog.remove(page)
    existing = {e['title'] for e in entries}
    for name in names:
        P = load(name)
        if P is None:
            print('modül yok, atlandı:', name); continue
        w = P.get('w', 316); assert 100 <= w <= 460
        views = P['views']; rows = math.ceil(len(views)/2)
        row_h = min(340, 800//rows)
        model, root = graph()
        model.set('pageHeight', '1020'); model.set('pageWidth', '1120')
        diagram = E.SubElement(catalog, 'diagram', id=f'p-{name}', name=P['part'])
        diagram.append(model)
        d = Drawing(root, '1', 'heading')
        d.label(56, 31, 1008, 42, f"{P['brand']} {P['part']}", 29, 'left', True)
        d.label(56, 76, 1008, 24, P['desc'], 14, 'left')
        d.rect(56, 110, 1008, 1, INK)
        for slot, view in enumerate(views):
            vname, h, fn = view[:3]
            pins = view[3] if len(view) > 3 else P['pins']
            assert h <= row_h-30, (P['part'], vname, f'yükseklik {h} > {row_h-30} (satır sığmıyor)')
            item, ir = graph()
            title = f"{P['brand']} {P['part']} | {vname}"
            assert title not in existing, ('aynı başlık', title); existing.add(title)
            obj = E.SubElement(ir, 'object', id='part', label='', manufacturer=P['brand'], partNumber=P['part'],
                               view=vname, description=P['desc'], source=P['source'], note=P['note'], tooltip=title)
            group = E.SubElement(obj, 'mxCell', parent='1', vertex='1', connectable='0',
                                 style='group;html=1;recursiveResize=0;')
            E.SubElement(group, 'mxGeometry', x='0', y='0', width=str(w), height=str(h), **{'as': 'geometry'})
            fn(Drawing(ir, 'part', 'detail'))
            check_terminals(title, ir, w, h, pins)
            entries.append(dict(title=title, w=w, h=h, aspect='fixed', xml=E.tostring(item, encoding='unicode')))
            col, row = slot % 2, slot//2
            x, y = 64+col*514, 128+row*row_h
            d.label(x, y, 480, 24, vname, 15, 'left', True)
            for node in list(ir)[2:]:
                node = copy.deepcopy(node)
                node.set('id', f'v{slot}-'+node.get('id'))
                cell = node if node.tag == 'mxCell' else node.find('mxCell')
                if cell.get('parent') == '1':
                    geo = cell.find('mxGeometry')
                    geo.set('x', str(x+(480-w)//2)); geo.set('y', str(y+26))
                else:
                    cell.set('parent', f'v{slot}-'+cell.get('parent'))
                root.append(node)
        d.rect(56, 927, 1008, 1, INK)
        d.label(56, 939, 1008, 35, P['note'], 12, 'left')
        d.label(56, 980, 1008, 22, P.get('source_label', 'Ürün sayfası'), 12, 'left', True, '#235691', P['source'])
        print('ok', name, len(views), 'görünüş')
    lib.text = json.dumps(entries, ensure_ascii=False, indent=2)
    out.mkdir(parents=True, exist_ok=True)
    E.indent(catalog, space='  ')
    E.ElementTree(catalog).write(out/CATALOG, encoding='utf-8', xml_declaration=True)
    E.ElementTree(lib).write(out/LIBRARY, encoding='utf-8')
    print('girdi', len(entries), 'sayfa', len(catalog))

if __name__ == '__main__':
    args = sys.argv[1:]
    out = Path(args[0])
    only = args[args.index('--sadece')+1:] if '--sadece' in args else None
    build(only or SIRA, out, bool(only))
