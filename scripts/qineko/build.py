"""Dựng app/wiki-data.json từ entries.json + bản dịch, và docs/conflicts-qineko-vs-mod.md.

Chỉ đưa vào wiki những mục đã dịch đủ mọi đoạn.
"""
import json, re, sys, datetime
from urllib.parse import unquote
from lxml import html as LH, etree

from common import ROOT, WORK, HAN, load, read_tsv, Translator
from parse import encode, leaves, is_atom, is_inline
from fetch_assets import local_name
from hextable import HEX_ANCHOR, rows, norm

TAG_VI = {
    'BOSS': 'Boss', '召唤物': 'Triệu hồi', '机制': 'Cơ chế', '消耗品': 'Vật phẩm tiêu hao', '渔获': 'Câu cá',
    '药水': 'Thuốc', '饰品': 'Phụ kiện', '人物': 'Nhân vật', '地形': 'Địa hình', '容器': 'Vật chứa',
    '工具': 'Công cụ', '建筑': 'Công trình', '料理': 'Món ăn', '材料': 'Nguyên liệu', '武器': 'Vũ khí',
    '生物': 'Sinh vật', '种植': 'Trồng trọt', '穿戴': 'Giáp & trang bị', '食材': 'Thực phẩm', '魔法': 'Phép thuật',
}
CODE_RE = re.compile(r'^[a-z0-9_]+$', re.I)


def anchor_is_system(anchor):
    return anchor in (HEX_ANCHOR, 'tr_void_corridor', '3800383')


class Missing(Exception):
    pass


def translate_leaf(el, tr):
    """Thay nội dung phần tử bằng bản dịch, giữ nguyên các thẻ con."""
    key, slots = encode(el)
    key = key.strip()
    if not HAN.search(key):
        return
    vi = tr.get(key)
    if vi is None:
        raise Missing(key)
    for s in slots:
        s.tail = None
    for s in slots:
        if not is_atom(s):
            s.text = None
            for c in list(s):
                s.remove(c)
    for c in list(el):
        el.remove(c)
    el.text = None
    stack, last = [el], None
    for tok in re.split(r'(</?\d+/?>)', vi):
        m = re.fullmatch(r'<(/?)(\d+)(/?)>', tok)
        if not m:
            if tok:
                text = tok.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
                if last is None:
                    stack[-1].text = (stack[-1].text or '') + text
                else:
                    last.tail = (last.tail or '') + text
            continue
        closing, n, atom = m[1], int(m[2]), m[3]
        if closing:
            last = stack.pop()
        else:
            node = slots[n]
            stack[-1].append(node)
            if atom:
                last = node
            else:
                stack.append(node)
                last = None


def build_body(e, tr, gl, conflicts):
    body = LH.fragment_fromstring(e['html'] or '', create_parent='div')
    done = set()
    if e['anchor'] == HEX_ANCHOR:
        for cells, h in rows(body, gl):
            wiki_desc = cells[-1].text_content().strip()
            if norm(wiki_desc).replace('`', '') != norm(h['descZh']).replace('`', ''):
                conflicts.append((h['id'], h['vi'], wiki_desc, h['descZh'], h['desc']))
            for cell, text in ((cells[0], h['vi']), (cells[-1], h['desc'])):
                strong = cell.find('strong')
                target = strong if strong is not None else cell
                for c in list(target):
                    target.remove(c)
                target.text = text
                done.add(cell)
    for img in body.iter('img'):
        alt = img.get('alt') or ''
        if HAN.search(alt):
            vi = tr.get(alt)
            if vi is None:
                raise Missing(alt)
            img.set('alt', vi)
            img.set('title', vi)
    # công thức: chỉ giữ MathML (trình duyệt tự hiển thị, không cần thư viện KaTeX)
    for span in body.xpath('.//span[@class="katex"]'):
        math = span.find('.//{*}math')
        if math is None:
            math = span.find('.//math')
        if math is None:
            continue
        for ann in math.xpath('.//*[local-name()="annotation"]'):
            ann.getparent().remove(ann)
        for t in math.xpath('.//*[local-name()="mtext" or local-name()="mi" or local-name()="mn"]'):
            if t.text and HAN.search(t.text):
                vi = tr.get(t.text)
                if vi is None:
                    raise Missing(t.text)
                t.text = vi
        for c in list(span):
            span.remove(c)
        math.tail = None
        span.append(math)
    for node in list(body.iterchildren()):
        for leaf in ([node] if is_atom(node) else list(leaves(node))):
            if leaf not in done and not is_atom(leaf):
                translate_leaf(leaf, tr)
    return body


def main():
    data, _, gl = load()
    tr = Translator(data, gl)
    old = json.loads((WORK / 'wiki-data.old.json').read_text(encoding='utf-8'))
    titles = {p[0]: p[2] for p in read_tsv(WORK / 'titles.tsv') if len(p) > 2 and p[2]}
    tag_names = {k: v[0] for k, v in data['tags'].items()}

    alias = {}
    for e in data['entries']:
        for a in [e['anchor']] + e['aliases']:
            alias[a] = e['anchor']
    img = lambda src: '/qineko/' + local_name(src) if src else ''

    built, skipped, conflicts = {}, {}, []
    for i, e in enumerate(data['entries']):
        title = tr.names.get(e['titleZh']) if e['anchor'] == HEX_ANCHOR else titles.get(e['anchor']) or tr.names.get(e['titleZh'])  # mục mod thiếu tên: names_extra.tsv
        try:
            if not title:
                raise Missing('tên: ' + e['titleZh'])
            body = build_body(e, tr, gl, conflicts)
        except Missing as ex:
            skipped[e['anchor']] = str(ex)
            continue
        tags = [TAG_VI.get(tag_names.get(t, ''), tag_names.get(t, '')) for t in e['tags']]
        # 3 mục hệ thống không gắn tag trên qineko
        if anchor_is_system(e['anchor']):
            tags = tags or ['Cơ chế']
        built[e['anchor']] = {'e': e, 'id': i + 1, 'title': title, 'tags': tags, 'body': body}

    items = []
    for anchor, b in built.items():
        e, body = b['e'], b['body']
        keywords = {}
        for a in body.iter('a'):
            target = alias.get(unquote((a.get('href') or '').lstrip('#')))
            a.attrib.clear()
            if target in built and target != anchor:
                t = built[target]
                a.set('href', '#' + target)
                keywords[target] = {'title': t['title'], 'originalTitle': t['e']['titleZh'], 'image': img(t['e']['image'])}
            else:
                a.tag = 'span'
        for im in body.iter('img'):
            im.set('src', img(im.get('src')))
            im.set('loading', 'lazy')
        content = (body.text or '') + ''.join(etree.tostring(c, encoding='unicode', method='html') for c in body)
        text = ' '.join(' '.join(c.text_content() for c in body).split())
        category = b['tags'][0] if b['tags'] else 'Khác'
        items.append({
            'id': b['id'], 'anchor': anchor, 'code': anchor if CODE_RE.match(anchor) else '', 'title': b['title'],
            'originalTitle': e['titleZh'], 'category': category, 'tags': b['tags'] or [category],
            'image': img(e['image']), 'html': content, 'summary': text[:240],
            'keywords': list(keywords.values()),
        })

    names = sorted({t for it in items for t in it['tags']})
    out = {
        'syncedAt': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        'source': 'https://qineko.wiki/terraria',
        'mod': {**old['mod'], 'version': '2.4.2'},
        'counts': {'items': len(items), 'categories': len(names), 'localizedTitles': len(items)},
        'categories': [{'id': n + 1, 'name': name, 'count': sum(name in it['tags'] for it in items)} for n, name in enumerate(names)],
        'mechanics': [{'title': it['title'], 'originalTitle': it['originalTitle'], 'group': 'Cơ chế',
                       'summary': it['summary'], 'itemId': it['id']} for it in items if 'Cơ chế' in it['tags']],
        'items': items,
    }
    (ROOT / 'app' / 'wiki-data.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    write_conflicts(gl, conflicts, built)
    left = sorted(set(m for it in items for m in HAN.findall(it['html'] + it['title'])))
    print('dựng', len(items), 'mục; chưa dịch', len(skipped), '; chữ Hán còn lại trong wiki:', ''.join(left)[:80])
    (WORK / 'skipped.json').write_text(json.dumps(skipped, ensure_ascii=False, indent=1), encoding='utf-8')


def cell(s):
    return ' '.join(str(s).split()).replace('|', '\\|')


def table(head, data):
    if not data:
        return '_Không có._\n'
    out = '| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n'
    return out + ''.join('| ' + ' | '.join(cell(c) for c in r) + ' |\n' for r in data)


def numbers(s):
    return sorted(set(re.findall(r'\d+(?:\.\d+)?', re.sub(r'(?<=\d),(?=\d)', '.', s))))


def write_conflicts(gl, conflicts, built):
    name_rows = [(p[0], p[1], p[2], p[3], 'đã dịch' if p[0] in built else 'chưa dịch')
                 for p in read_tsv(WORK / 'name_conflicts.tsv')]
    number_rows = [(h['id'], h['vi'], h['descZh'], h['desc']) for h in gl['hex']
                   if set(numbers(h['descZh'])) - set(numbers(h['desc'])) - {'1', '2'}]
    missing = [(p[0], p[1]) for p in read_tsv(WORK / 'titles.tsv') if len(p) < 3 or not p[2]]
    extra = [(p[0], p[1]) for p in read_tsv(ROOT / 'scripts/qineko/names_extra.tsv')]
    notes = ROOT / 'scripts' / 'qineko' / 'conflict_notes.md'
    md = f"""# Xung đột giữa qineko.wiki và mod dịch VoidRealm_VietHoa

File sinh tự động bởi `scripts/qineko/build.py` (đừng sửa tay; ghi chú tay nằm ở `scripts/qineko/conflict_notes.md`).
Wiki đang dùng bản của **mod dịch** ở mọi chỗ khác nhau dưới đây.

## 1. Mô tả Hextech: tiếng Trung trên wiki khác tiếng Trung trong mod ({len(conflicts)})

{table(['id', 'Tên', 'Wiki', 'Mod gốc', 'Đang dùng (mod dịch)'], conflicts)}
## 2. Tên tiếng Trung trên wiki khác tên trong mod ({len(name_rows)})

{table(['prefab', 'Wiki', 'Mod gốc', 'Tên đang dùng', 'Trạng thái'], name_rows)}
## 3. Mô tả Hextech: bản dịch trong mod thiếu số so với tiếng Trung, cần soát ({len(number_rows)})

Kiểm tự động (bỏ qua số 1 và 2 vì thường được viết bằng chữ).

{table(['id', 'Tên', 'Tiếng Trung', 'Mod dịch'], number_rows)}
## 4. Mục không tìm thấy tên trong mod dịch ({len(missing)})

{table(['prefab', 'Tên trên wiki'], missing)}
## 5. Tên đặt tay, cả mod Void Realm và DST Tiếng Việt đều không dùng được (cần bạn duyệt)

{table(['Tiếng Trung', 'Tiếng Việt'], extra)}
"""
    if notes.exists():
        md += '\n' + notes.read_text(encoding='utf-8')
    (ROOT / 'docs' / 'conflicts-qineko-vs-mod.md').write_text(md, encoding='utf-8')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
