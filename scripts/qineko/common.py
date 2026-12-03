import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work' / 'qineko'
TR_DIR = ROOT / 'scripts' / 'qineko' / 'tr'
HAN = re.compile(r'[㐀-鿿]')


def load():
    data = json.loads((WORK / 'entries.json').read_text(encoding='utf-8'))
    segments = json.loads((WORK / 'segments.json').read_text(encoding='utf-8'))
    gl = json.loads((WORK / 'glossary.json').read_text(encoding='utf-8'))
    return data, segments, gl


def read_tsv(path):
    if not path.exists():
        return []
    return [l.split('\t') for l in path.read_text(encoding='utf-8').split('\n') if l and not l.startswith('#')]


class Translator:
    """Thứ tự: bản dịch tay (tr/*.tsv: zh<TAB>vi) -> tên trong mod -> mô tả Hextech của mod."""

    def __init__(self, data, gl):
        self.manual = {}
        for f in sorted(TR_DIR.glob('*.tsv')):
            for p in read_tsv(f):
                self.manual[p[0]] = p[1]
        # tên: bảng tay (names_extra.tsv) > STRINGS.NAMES > Hextech > tiêu đề mục
        self.names = {}
        for p in read_tsv(WORK / 'titles.tsv'):
            if len(p) > 2 and p[2]:
                self.names[p[1]] = p[2]
        for h in gl['hex']:
            self.names.setdefault(h['zh'], h['vi'])
        for z, v in gl['names'].items():
            self.names.setdefault(z, v)
        # tên DST gốc (mod DST Tiếng Việt, do vanilla.py sinh), sau tên của mod Void Realm
        for p in read_tsv(WORK / 'vanilla.tsv'):
            if len(p) > 2 and p[2]:
                self.names.setdefault(p[0], p[2])
        for p in read_tsv(ROOT / 'scripts' / 'qineko' / 'names_extra.tsv'):
            self.names[p[0]] = p[1]
        self.hex_desc = {h['descZh']: h['desc'] for h in gl['hex']}
        for h in gl['hex']:
            if h['kindZh']:
                self.names.setdefault(h['kindZh'], h['kind'])

    def get(self, seg):
        key = ' '.join(seg.split())
        if key in self.manual:
            return self.manual[key]
        if key in self.names:
            return self.names[key]
        if key in self.hex_desc:
            return self.hex_desc[key]
        # đoạn chỉ gồm thẻ bọc một tên: <0>名</0>, <0/>名, <0/> <1>名</1>
        parts = re.split(r'(<[^>]+>)', key)
        out, hit = [], False
        for p in parts:
            if p.startswith('<') or not HAN.search(p):
                out.append(p)
                continue
            core = p.strip()
            m = re.fullmatch(r'(.*?)(\s*×\s*\d+)?', core)
            if m[1] not in self.names:
                return None
            out.append(p.replace(m[1], self.names[m[1]]))
            hit = True
        return ''.join(out) if hit else None
