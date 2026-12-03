"""Các hàng trong bảng Hextech của wiki: (ô tên, ô loại | None, ô mô tả, bản ghi mod)."""
from lxml import html as LH
from common import load
from parse import encode

HEX_ANCHOR = '海克斯系统'


def norm(s):
    return ''.join(s.split())


def rows(body, gl):
    by_name = {}
    for h in gl['hex']:
        by_name.setdefault(h['zh'], []).append(h)
    for tr in body.iter('tr'):
        cells = tr.findall('td')
        if len(cells) not in (2, 3):
            continue
        cands = by_name.get(cells[0].text_content().strip())
        if not cands:
            continue
        desc = norm(cells[-1].text_content())
        h = next((c for c in cands if norm(c['descZh']) == desc), cands[0])
        yield cells, h


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    data, _, gl = load()
    e = next(e for e in data['entries'] if e['anchor'] == HEX_ANCHOR)
    body = LH.fragment_fromstring(e['html'], create_parent='div')
    rs = list(rows(body, gl))
    diff = [(h['zh'], c[-1].text_content().strip(), h['descZh']) for c, h in rs if norm(c[-1].text_content()) != norm(h['descZh'])]
    ids = {h['id'] for _, h in rs}
    print('hàng', len(rs), 'id', len(ids), 'khác mô tả', len(diff))
    print('id thiếu:', [(h['id'], h['zh']) for h in gl['hex'] if h['id'] not in ids])
    for d in diff[:15]:
        print(*d, sep='\n  ')
