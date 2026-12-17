"""把舞台、音乐、字体与祝福打进一个可离线打开的生日网页。"""
from base64 import b64encode
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist' / '十八岁生日快乐.html'
MIMES = {'webp': 'image/webp', 'mp3': 'audio/mpeg', 'woff2': 'font/woff2'}


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def inline_asset(match):
    name, kind = match.groups()
    payload = b64encode((ROOT / name).read_bytes()).decode('ascii')
    return 'data:' + MIMES[kind] + ';base64,' + payload


def build():
    markup = read('index.html')
    css = re.sub(r'@import url\("\./(\w+\.css)"\);', lambda m: read(m[1]), read('style.css'))
    markup = markup.replace('<link rel="stylesheet" href="style.css">', '<style>\n' + css + '\n</style>')
    scripts = re.findall(r'<script defer src="([\w-]+\.js)"></script>', markup)
    markup = re.sub(r'  <script defer src="[\w-]+\.js"></script>\n', '', markup)
    script = '\n'.join(read(name) for name in scripts).replace('</script', '<\\/script')
    markup = markup.replace('</body>', '<script>\n' + script + '\n</script>\n</body>')
    markup = re.sub(r'(?:\./)?(assets/[\w-]+\.(webp|woff2|mp3))\b', inline_asset, markup)
    licenses = '\n'.join(p.read_text(encoding='utf-8') for p in sorted((ROOT / 'assets').glob('OFL-*.txt')))
    markup = markup.replace('</head>', '<script type="text/plain" id="font-licenses">\n' + licenses + '\n</script>\n</head>')
    if 'assets/' in markup or not scripts or '<script defer' in markup or '@import' in markup:
        raise ValueError('还有未内嵌的资源，请检查文件名。')
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(markup, encoding='utf-8')
    print(f'已生成 {OUT.relative_to(ROOT)}，大小为 {OUT.stat().st_size / 1024**2:.2f} MiB')


if __name__ == '__main__':
    build()
