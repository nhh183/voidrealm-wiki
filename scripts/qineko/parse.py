"""index.html của qineko -> work/qineko/entries.json + segments.json

Mỗi đoạn văn (p, li, td, th, h2, h3...) thành một "segment": thẻ inline được thay bằng
<n>chữ</n> (a, strong...) hoặc <n/> (ảnh, công thức, br) để bản dịch giữ nguyên.
"""
import json, re, sys, html
from pathlib import Path
from urllib.parse import unquote
from lxml import html as LH, etree

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work' / 'qineko'
INLINE = {'a', 'strong', 'em', 'code', 'b', 'i', 'del', 'sup', 'sub', 'u', 's', 'mark'}
HAN = re.compile(r'[㐀-鿿]')


def is_atom(el):
    return el.tag in ('img', 'br', 'input', 'svg') or 'katex' in (el.get('class') or '').split() \
        or 'katex-display' in (el.get('class') or '')


def is_inline(el):
    return is_atom(el) or el.tag in INLINE or el.tag == 'span'


def encode(el):
    """-> (chuỗi segment, danh sách phần tử theo chỉ số)"""
    slots = []

    def walk(node):
        out = esc(node.text or '')
        for ch in node:
            n = len(slots)
            slots.append(ch)
            if is_atom(ch):
                out += f'<{n}/>'
            else:
                out += f'<{n}>' + walk(ch) + f'</{n}>'
            out += esc(ch.tail or '')
        return out

    return walk(el), slots


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def leaves(el):
    """Các phần tử chỉ chứa chữ/inline và có chữ trực tiếp."""
    if all(is_inline(c) for c in el):
        yield el
        return
    if (el.text or '').strip() or any((c.tail or '').strip() for c in el):
        raise ValueError('chữ trộn với khối: ' + etree.tostring(el, encoding='unicode')[:300])
    for c in el:
        if not is_atom(c):
            yield from leaves(c)


def main():
    doc = LH.document_fromstring((WORK / 'index.html').read_text(encoding='utf-8'))
    tag_names = {b.get('data-tag-filter'): (''.join(b.itertext()).strip(), b.get('data-tag-color'))
                 for b in doc.xpath('//button[@data-tag-filter]') if b.get('data-tag-filter')}
    entries, segments, assets = [], {}, {}
    for art in doc.xpath('//article[@data-entry-id]'):
        md = art.xpath('.//div[@class="markdown"]')
        rep = art.xpath('.//img[@class="entry-representative"]/@src')
        e = {
            'anchor': art.get('id'),
            'entryId': art.get('data-entry-id'),
            'titleZh': art.get('data-entry-title'),
            'aliases': json.loads(art.get('data-entry-anchor-aliases') or '[]'),
            'tags': (art.get('data-tag-ids') or '').split(),
            'image': rep[0] if rep else None,
            'html': '',
        }
        if rep:
            assets[rep[0]] = None
        if md:
            body = md[0]
            for img in body.iter('img'):
                assets[img.get('src')] = None
                for a in list(img.attrib):
                    if a not in ('src', 'alt', 'class', 'data-qineko-asset-ref', 'width', 'height', 'style'):
                        del img.attrib[a]
            for node in body.iterchildren():
                for leaf in ([node] if is_atom(node) else leaves(node)):
                    s, _ = encode(leaf)
                    if HAN.search(s):
                        segments.setdefault(s.strip(), []).append(e['anchor'])
                for img in node.iter('img'):
                    if img.get('alt') and HAN.search(img.get('alt')):
                        segments.setdefault(esc(img.get('alt')), []).append(e['anchor'])
            e['html'] = ''.join(etree.tostring(c, encoding='unicode', method='html') for c in body)
        entries.append(e)
    out = {'tags': tag_names, 'entries': entries}
    (WORK / 'entries.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    (WORK / 'segments.json').write_text(json.dumps(segments, ensure_ascii=False, indent=1), encoding='utf-8')
    (WORK / 'assets.txt').write_text('\n'.join(assets), encoding='utf-8')
    print('entries', len(entries), 'segments', len(segments), 'chars',
          sum(len(HAN.findall(s)) for s in segments), 'assets', len(assets))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
