"""Tên vật phẩm DST gốc lấy từ mod "DST Tiếng Việt" (workshop 1505604916).

Ảnh inline của qineko mang mã `base/<prefab>` -> STRINGS.NAMES.<PREFAB> trong vietnamese.po.
Chạy: python vanilla.py  -> work/qineko/vanilla.tsv (zh, prefab, tên Việt, tên đang dùng)
"""
import re, sys
from common import WORK, load, Translator

PO = 'D:/Steam/steamapps/workshop/content/322330/1505604916/vietnamese.po'


def po_names():
    out, ctx = {}, None
    for line in open(PO, encoding='utf-8'):
        if line.startswith('msgctxt '):
            m = re.match(r'msgctxt "STRINGS\.NAMES\.([A-Z0-9_]+)"', line)
            ctx = m[1].lower() if m else None
        elif ctx and line.startswith('msgstr '):
            v = line.strip()[8:-1]
            if v:
                out[ctx] = v
            ctx = None
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    names = po_names()
    data, _, gl = load()
    tr = Translator(data, gl)
    refs = {}
    for e in data['entries']:
        for tag in re.findall(r'<img[^>]*>', e['html']):
            r = re.search(r'data-qineko-asset-ref="base/([^"]+)"', tag)
            a = re.search(r'alt="([^"]*)"', tag)
            if r and a:
                refs[(a[1], r[1])] = 1
    rows = [(z, p, names.get(p, ''), tr.names.get(z, '')) for z, p in sorted(refs, key=lambda x: x[1])]
    (WORK / 'vanilla.tsv').write_text(''.join('\t'.join(r) + '\n' for r in rows), encoding='utf-8')
    print('po names', len(names), 'refs', len(rows), 'có tên', sum(bool(r[2]) for r in rows))
    print('KHÔNG CÓ:', [(r[0], r[1]) for r in rows if not r[2]])
    for k in ['researchlab', 'gelblob_bottle', 'wagpunk_bits', 'moonrocknugget', 'reskin_tool', 'goldnugget', 'giftwrap',
              'horrorfuel', 'purebrilliance', 'gunpowder', 'wortox_soul', 'red_cap', 'blue_cap', 'green_cap',
              'deserthat', 'pigking', 'researchlab2', 'shadowmanipulator', 'researchlab3', 'meteorite', 'spear',
              'redgem', 'bluegem', 'purplegem', 'orangegem', 'yellowgem', 'greengem']:
        print(' ', k, '=', names.get(k))
    for line in open(PO, encoding='utf-8'):
        pass
