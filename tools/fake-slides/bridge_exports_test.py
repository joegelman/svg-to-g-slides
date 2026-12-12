# Every SB.<name> that shape-tools.js and svg-editor.js use must be in the
# real bridge's export list. The mock can't catch a missing export on paths it
# never runs (rail test 7: SB.pressNode broke every text pill change but size).
import os, re, sys
EXT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'extension')
src = open(os.path.join(EXT, 'slides-bridge.js')).read()
body = src[src.rindex('\n  return {') + 11:]
body = body[:body.index('\n  };')]
body = re.sub(r'//[^\n]*', '', body)
keys = set()
for part in re.split(r',\s*(?![^()]*\))', body):
    m = re.match(r'\s*(?:get\s+)?([A-Za-z_$][\w$]*)', part)
    if m: keys.add(m.group(1))
fails = []
for f in ['shape-tools.js', 'svg-editor.js', 'icon-finder.js']:
    used = set(re.findall(r'\bSB\.([A-Za-z_]\w*)', open(os.path.join(EXT, f)).read()))
    missing = sorted(n for n in used if n not in keys)
    print(('ok   ' if not missing else 'FAIL ') + f + ' uses only exported bridge names' + ('' if not missing else ' :: missing ' + ', '.join(missing)))
    if missing: fails.append(f)
print(len(keys), 'exports;', len(fails), 'failed'); sys.exit(1 if fails else 0)
