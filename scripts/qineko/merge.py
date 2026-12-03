"""python merge.py <đợt> : work/qineko/batch/<đợt>.vi (số<TAB>tiếng Việt) -> scripts/qineko/tr/<đợt>.tsv
Kiểm tra: đủ dòng, thẻ <n> khớp, không còn chữ Hán, giữ nguyên các con số."""
import json, re, sys
from common import WORK, TR_DIR, HAN, read_tsv


def tags(s):
    return sorted(re.findall(r'</?\d+/?>', s))


def nums(s):
    s = re.sub(r'</?\d+/?>', ' ', s)
    s = re.sub(r'(?<=\d)[,.](?=\d)', '.', s)
    return set(re.findall(r'\d+(?:\.\d+)?', s))


def main():
    name = sys.argv[1]
    keys = json.loads((WORK / 'batch' / f'{name}.keys.json').read_text(encoding='utf-8'))
    vi = {int(p[0]): p[1] for p in read_tsv(WORK / 'batch' / f'{name}.vi')}
    out, errors = [], []
    for i, k in enumerate(keys):
        z, v = ' '.join(k.split()), vi.get(i)
        if v is None:
            errors.append(f'{i} thiếu')
            continue
        if tags(z) != tags(v):
            errors.append(f'{i} lệch thẻ: {v}')
        if HAN.search(v):
            errors.append(f'{i} còn chữ Hán: {v}')
        if nums(z) - nums(v):
            errors.append(f'{i} mất số {nums(z) - nums(v)}: {v}')
        out.append(f'{z}\t{v}\n')
    TR_DIR.mkdir(exist_ok=True)
    (TR_DIR / f'{name}.tsv').write_text(''.join(out), encoding='utf-8')
    print(len(out), 'đoạn, lỗi', len(errors))
    print('\n'.join(errors))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
