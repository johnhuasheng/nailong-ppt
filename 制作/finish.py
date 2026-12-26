"""Run once in 制作/ after every file has arrived: check them, build the deck, put it in 成品/.
usage: python finish.py ../files.json"""
import hashlib, json, os, shutil, subprocess, sys

root = os.path.abspath('..')
bad = []
for r in json.load(open(sys.argv[1], encoding='utf8')):
    p = os.path.join(root, r['path'])
    if not os.path.exists(p):
        bad.append(('missing', r['path']))
    elif hashlib.sha256(open(p, 'rb').read()).hexdigest() != r['sha256']:
        bad.append(('damaged', r['path']))
if bad:
    print(*bad, sep='\n')
    sys.exit(f'{len(bad)} files are not right; fetch them again')
for clip, page in dict(c2=1, c3=2, sword=3, tilt=4, sec=5).items():
    shutil.copy(f'bg4/{page}.jpg', f'clip4/{clip}_first.jpg')
subprocess.run([sys.executable, 'build_deck.py'], check=True)
os.makedirs('../成品', exist_ok=True)
target = '../成品/奶龙汇报模板_4K动画版.pptx'
if os.path.exists(target):
    sys.exit('built out/deck.pptx; the finished deck already exists and was left alone')
shutil.copy('out/deck.pptx', target)
print('all files right; finished deck written')
