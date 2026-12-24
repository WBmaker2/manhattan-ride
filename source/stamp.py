# Run before every deployment, from the repository root. Gives each script in game/index.html an address that changes with
# its contents, so that a browser never mixes scripts kept from an older version with new ones.
import glob, hashlib, json, os, re
v = {os.path.basename(f): hashlib.sha1(open(f, 'rb').read()).hexdigest()[:8] for f in sorted(glob.glob('game/js/*.js'))}
m = {'three': './lib/three.module.js', **{f'./js/{k}': f'./js/{k}?v={h}' for k, h in v.items() if k not in ('main.js', 'worker.js')}}
s = open('game/index.html').read()
s = re.sub(r'<script type="importmap">.*?</script>', lambda _: '<script type="importmap">' + json.dumps({'imports': m}, separators=(',', ':')) + '</script>', s, count=1, flags=re.S)
s, n = re.subn(r'src="js/main\.js[^"]*"', f'src="js/main.js?v={v["main.js"]}"', s); assert n == 1
open('game/index.html', 'w').write(s); print('stamped', len(v))
