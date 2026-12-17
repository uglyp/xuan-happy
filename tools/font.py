"""按页面实际文案提取中文字体，减少手机打开生日卡时的等待时间。"""
from pathlib import Path
import re
from fontTools import subset
from fontTools.ttLib import TTFont

def build_font():
    source = Path('.work/fonts/Chiron GoRound TC.ttf')
    font = TTFont(source)
    text = Path('index.html').read_text(encoding='utf-8')
    for script in Path('.').glob('*.js'):
        text += re.sub(r'^\s*//.*', '', script.read_text(encoding='utf-8'), flags=re.MULTILINE)
    chars = set(text + '0123456789，。！？“”……、： 亲爱的十八岁生日快乐抱抱你我的女孩愿望')
    missing = [c for c in sorted(chars) if ord(c) not in font.getBestCmap() and ord(c)>0x3400]
    if missing:
        print('这些字将使用系统字体', ''.join(missing))
    config = subset.Options()
    config.flavor='woff2'
    config.name_IDs=['*']
    config.name_languages=['*']
    ss = subset.Subsetter(options=config)
    ss.populate(text=''.join(chars))
    ss.subset(font)
    font.flavor='woff2'
    font.save('assets/round.woff2')

if __name__ == '__main__':
    build_font()
