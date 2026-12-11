// Copies the site's converter into vendor/ for the npm package. In the repo, src/convert.js reads
// cloud/static/icons/vendor directly, so vendor/ is only needed when packing.
import { copyFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
const from = join(here, '..', '..', 'cloud', 'static', 'icons', 'vendor');
const to = join(here, '..', 'vendor');
mkdirSync(to, { recursive: true });
for (const f of ['svg-convert.js', 'geo-ops.js']) copyFileSync(join(from, f), join(to, f));
copyFileSync(join(here, '..', '..', 'LICENSE.md'), join(here, '..', 'LICENSE.md'));
console.log('vendor/ synced from cloud/static/icons/vendor');
