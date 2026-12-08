# Icon library survey (Dec 8, 2026)

How many open-licence icons convert cleanly with the extension's converter.

- `collections-snapshot.json`: Iconify's set list (`@iconify/collections` 1.0.775): name, licence, icon count, palette.
- `sets.txt`: the 259 visible sets under MIT, Apache-2.0, ISC, CC0, Unlicense, BSD-3, OFL, MPL, CC BY 3.0 and CC BY 4.0.
- `survey.py`: 30 random icons per set, converted with `extension/svg-convert.js` and `geo-ops.js` from `tools-1.4`, source and result rendered, silhouettes compared (alpha IoU after cropping to the ink; 0.8 or more counts as a pass). Colour is not compared.
- `survey.json`: the result per set.

To rerun, in an empty folder:

    npm pack @iconify/collections && tar xzf iconify-collections-*.tgz
    mkdir conv && git -C <repo> show origin/tools-1.4:extension/svg-convert.js > conv/svg-convert.js
    git -C <repo> show origin/tools-1.4:extension/geo-ops.js > conv/geo-ops.js
    # each set from sets.txt: npm pack @iconify-json/<prefix>, untar to sets/<prefix>/package/icons.json
    ATH=8 PER=30 python3 survey.py            # or: survey.py lucide tabler ...

`ATH=8` counts faint ink (duotone layers at low opacity) as ink. With the default of 100, duotone sets score low because only the converted side draws those layers solid.
