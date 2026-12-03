"""Bảng tên không lấy được từ mod dịch -> docs/ten-tu-dat.tsv, và áp tên bạn sửa.

python names_list.py          tạo/cập nhật bảng (giữ cột "tên mới" đã điền)
python names_list.py apply    thay tên theo cột "tên mới" trong scripts/qineko/tr/*.tsv, rồi chạy build.py
"""
import re, sys
from common import ROOT, WORK, TR_DIR, load, read_tsv

TABLE = ROOT / 'docs' / 'ten-tu-dat.tsv'
SEED = ROOT / 'scripts' / 'qineko' / 'names_seed.tsv'
HEAD = '# tiếng Trung\ttên đang dùng\ttên mới (để trống = giữ nguyên)\tsố đoạn\tsố đoạn viết khác'


def tr_rows():
    for f in sorted(TR_DIR.glob('*.tsv')):
        for line in f.read_text(encoding='utf-8').split('\n'):
            if '\t' in line:
                yield f, line.split('\t', 1)


def plain(s):
    return re.sub(r'</?\d+/?>', '', s).casefold()


def usage(zh, vi, rows):
    hit = [r for r in rows if zh in r[0]]
    other = [r for r in hit if vi.casefold() not in plain(r[1])]
    return hit, other


def table():
    seed = {}
    for path in (SEED, ROOT / 'scripts/qineko/names_extra.tsv'):
        for p in read_tsv(path):
            seed.setdefault(p[0], p[1])
    old = {p[0]: p for p in read_tsv(TABLE)}
    rows = [r for _, r in tr_rows()]
    out = [HEAD]
    for zh, vi in seed.items():
        new = old.get(zh, ['', '', ''])[2]
        hit, other = usage(zh, vi, rows)
        out.append(f'{zh}\t{vi}\t{new}\t{len(hit)}\t{len(other)}')
    TABLE.write_text('\n'.join(out) + '\n', encoding='utf-8-sig')
    print(len(out) - 1, 'tên')


def apply():
    changes = [(p[0].lstrip('﻿'), p[1], p[2].strip()) for p in read_tsv(TABLE)
               if len(p) > 2 and p[2].strip() and not p[0].lstrip('﻿').startswith('#')]
    changes.sort(key=lambda c: -len(c[0]))
    files = {}
    for f, (zh, vi) in tr_rows():
        for z, old, new in changes:
            if z in zh:
                vi = re.sub(re.escape(old), lambda m: new, vi, flags=re.I)
        files.setdefault(f, []).append(f'{zh}\t{vi}\n')
    for f, lines in files.items():
        f.write_text(''.join(lines), encoding='utf-8')
    for path in (SEED, ROOT / 'scripts/qineko/names_extra.tsv'):
        text = path.read_text(encoding='utf-8')
        for z, old, new in changes:
            text = text.replace(f'{z}\t{old}\n', f'{z}\t{new}\n')
        path.write_text(text, encoding='utf-8')
    print('đã đổi', len(changes), 'tên; chạy tiếp: python scripts/qineko/build.py')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    apply() if sys.argv[1:] == ['apply'] else table()
