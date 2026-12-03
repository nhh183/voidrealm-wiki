"""python batch.py <tên đợt> <anchor...>  -> work/qineko/batch/<tên>.tsv + .terms
Chỉ xuất đoạn chưa có bản dịch (không nằm trong tr/*.tsv và không tự điền được)."""
import re, sys
from common import WORK, load, Translator


def main():
    name, anchors = sys.argv[1], sys.argv[2:]
    data, segments, gl = load()
    tr = Translator(data, gl)
    todo = [s for s, where in segments.items() if set(where) & set(anchors) and tr.get(s) is None]
    (WORK / 'batch').mkdir(exist_ok=True)
    (WORK / 'batch' / f'{name}.tsv').write_text(
        ''.join(f'{i}\t{" ".join(s.split())}\n' for i, s in enumerate(todo)), encoding='utf-8')
    (WORK / 'batch' / f'{name}.keys.json').write_text(__import__('json').dumps(todo, ensure_ascii=False), encoding='utf-8')
    text = '\n'.join(todo + [e['titleZh'] for e in data['entries'] if e['anchor'] in anchors])
    terms = {z: v for z, v in tr.names.items() if len(z) >= 2 and z in text}
    (WORK / 'batch' / f'{name}.terms').write_text(''.join(f'{z}={v}\n' for z, v in terms.items()), encoding='utf-8')
    print(len(todo), 'đoạn,', sum(len(s) for s in todo), 'ký tự,', len(terms), 'thuật ngữ')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
