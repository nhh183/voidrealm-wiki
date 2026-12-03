"""Bảng tên từ mod dịch -> work/qineko/glossary.json"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work' / 'qineko'
VH = Path('D:/dst_mods/VietHoa')
LUA = 'D:/dst_mods/dengxian_decoder/lua5.1/lua5.1.exe'


def unq(s):
    return re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t'}.get(m.group(1), m.group(1)), s)


def main():
    strings = (VH / 'VoidRealm_VietHoa/scripts/vrvh/data/strings.lua').read_text(encoding='utf-8')
    prefab, names = {}, {}
    q = r'"((?:[^"\\]|\\.)*)"'
    for m in re.finditer(r'\{ \{ "NAMES", "([A-Z0-9_]+)" \}, ' + q + ', ' + q + r' \}', strings):
        prefab[m[1].lower()] = {'zh': unq(m[2]), 'vi': unq(m[3])}
        names.setdefault(unq(m[2]), unq(m[3]))
    # mọi chuỗi của mod: id -> zh / vi
    zh, vi = {}, {}
    for line in (VH / 'tmp/voidrealm_scan/src_all.tsv').read_text(encoding='utf-8').split('\n'):
        p = line.split('\t')
        if len(p) >= 2 and p[0].split(':')[0].isdigit():
            zh[p[0].split(':')[0]] = unq(p[1])
    for f in sorted((VH / 'tmp/voidrealm_scan/tr').glob('[0-9]*.tsv')):
        for line in f.read_text(encoding='utf-8').split('\n'):
            p = line.split('\t')
            if len(p) >= 2 and p[1] != '-':
                vi[p[0]] = unq(p[1])
    strmap = {zh[i]: vi[i] for i in zh if i in vi}

    tsv = WORK / 'hex.tsv'
    subprocess.run([LUA, str(ROOT / 'scripts/qineko/dump_hex.lua'), str(VH), str(tsv)], check=True)
    keys = ['id', 'rarity', 'zh', 'kindZh', 'descZh', 'vi', 'kind', 'desc']
    hexes = [dict(zip(keys, l.split('\t'))) for l in tsv.read_text(encoding='utf-8').split('\n') if l]

    (WORK / 'glossary.json').write_text(json.dumps(
        {'prefab': prefab, 'names': names, 'strings': strmap, 'hex': hexes},
        ensure_ascii=False, indent=1), encoding='utf-8')

    # tên từng mục wiki
    data = json.loads((WORK / 'entries.json').read_text(encoding='utf-8'))
    titles, conflicts = [], []
    for e in data['entries']:
        key = next((a.lower() for a in [e['anchor']] + e['aliases'] if a.lower() in prefab), None)
        t = e['titleZh']
        if key:
            v, how = prefab[key]['vi'], 'prefab'
            if prefab[key]['zh'] != t:
                conflicts.append((e['anchor'], t, prefab[key]['zh'], v))
        elif t in names:
            v, how = names[t], 'name'
        elif t in strmap:
            v, how = strmap[t], 'string'
        else:
            v, how = '', 'missing'
        titles.append((e['anchor'], t, v, how))
    (WORK / 'titles.tsv').write_text(''.join('\t'.join(x) + '\n' for x in titles), encoding='utf-8')
    (WORK / 'name_conflicts.tsv').write_text(''.join('\t'.join(x) + '\n' for x in conflicts), encoding='utf-8')
    from collections import Counter
    print('prefab', len(prefab), 'strings', len(strmap), 'hex', len(hexes), Counter(x[3] for x in titles))
    print('thiếu:', ' '.join(x[1] for x in titles if x[3] == 'missing'))
    print('khác tên:', len(conflicts))
    for c in conflicts:
        print('  ', *c)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
