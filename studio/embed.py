"""Run from studio after exporting C-Nereid.blend with export.py."""
from pathlib import Path
import json, re, gzip, base64
root = Path(__file__).resolve().parent
bundle, groups = json.loads((root/'bundle.json').read_text())
assert len(gzip.decompress(base64.b64decode(bundle))) == 39 * sum(row[1] for row in groups)
page = root.parent/'index.html'
s = page.read_text()
for key, value in [('assets', bundle), ('ranges', groups)]:
    match = re.search('const '+key+r'=(\[.*?\]);',s)
    rows = json.loads(match.group(1))
    assert len(rows) == 3
    rows[2] = value
    s = s[:match.start(1)]+json.dumps(rows,separators=(',',':'))+s[match.end(1):]
page.write_text(s)
