"""Refresh the file fingerprints in sw.js after editing the app.

Run this after changing any file the app uses (page, data, animations, audio).
It updates each file's hash in FILES and gives the cache a new version name,
so phones download what changed and keep the rest.
"""
import hashlib, json, os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sw = open('sw.js', encoding='utf-8').read()
m = re.search(r'const FILES = (\{.*?\});', sw, re.S)
files = json.loads(m.group(1))
missing = []
for url in files:
    path = url[2:]
    if os.path.exists(path):
        files[url] = hashlib.md5(open(path, 'rb').read()).hexdigest()[:12]
    else:
        missing.append(path)
if missing:
    sys.exit('sw.js lists files that do not exist: ' + ', '.join(missing))
digest = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:10]
version = 'v10-' + digest
sw = sw[:m.start(1)] + json.dumps(files, indent=1) + sw[m.end(1):]
sw = re.sub(r"const CACHE_VERSION = '[^']*';", f"const CACHE_VERSION = '{version}';", sw)
open('sw.js', 'w', encoding='utf-8').write(sw)
print('sw.js updated:', version, len(files), 'files')
