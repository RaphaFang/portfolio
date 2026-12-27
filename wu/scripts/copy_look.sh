#!/bin/sh
# Copies the look, the letters and the moving dots from Siyu's site again, after something changed there.
# Siyu's folder is only read. Then look at the pages and run the tests.
# Two parts are written by hand in app/static/ and are not copied: the first screen (siyu/site/index.html) and the bar on the home page (siyu/site/home.js).
set -e
cd "$(dirname "$0")/.."
from=../siyu/site
cp "$from/shared/base.css" "$from/shared/fonts.css" "$from/shared/glass.js" "$from/hero.js" app/shared/
cp "$from"/shared/fonts/* app/shared/fonts/
git status --short app/shared
