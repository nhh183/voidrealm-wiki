"""Tải ảnh trong work/qineko/assets.txt về public/qineko/ (bỏ qua file đã có)."""
import urllib.request, concurrent.futures as cf
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'public' / 'qineko'


def local_name(src):
    # /assets/<wiki>/<assetId>/<variantId>/max-64.webp -> <assetId>-max-64.webp
    p = src.strip('/').split('/')
    return f'{p[-3]}-{p[-1]}'


def get(src):
    dst = OUT / local_name(src)
    if dst.exists():
        return None
    try:
        req = urllib.request.Request('https://qineko.wiki' + src, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=60).read()
        dst.write_bytes(data)
    except Exception as ex:
        return f'{src}: {ex}'


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    srcs = [s for s in (ROOT / 'work/qineko/assets.txt').read_text(encoding='utf-8').split('\n') if s.startswith('/assets/')]
    with cf.ThreadPoolExecutor(4) as ex:
        errors = [e for e in ex.map(get, srcs) if e]
    files = list(OUT.iterdir())
    print(len(srcs), 'src', len(files), 'file', sum(f.stat().st_size for f in files) // 1024, 'KB', 'lỗi', len(errors), errors[:5])
