#!/bin/sh
# Build the Material for MkDocs site into _site/, or preview it with:  ./build-site.sh serve
#
# MkDocs can't use the repository root as its docs folder, so the pages are copied into
# .site-src/ first. On the site the Introduction is the home page (the sidebar has the
# contents), so README.md becomes contents.md there, and the site root redirects to
# 00-Introduction.html. On GitHub, README.md is still the front page.
set -e
cd "$(dirname "$0")"
rm -rf .site-src
mkdir -p .site-src
cp [0-9][0-9]-*.md Annex*.md bpmn-viewer.html .site-src/
cp README.md .site-src/contents.md
cp -R images infrastructure notebooks scripts site-assets .site-src/
rm -rf .site-src/scripts/__pycache__
# {:.grid} is a kramdown table class for the FHIR IG (Jekyll); MkDocs would show it as text
find .site-src -name "*.md" -exec perl -ni -e 'print unless /^\{:\.grid\}\s*$/' {} +
# links to README.md point at contents.md on the site
find .site-src -name "*.md" -exec perl -pi -e 's/\]\(((?:\.\.\/)?)README\.md/](${1}contents.md/g' {} +
if [ "$1" = "serve" ]; then
  mkdocs serve
else
  mkdocs build "$@"
  cat > _site/index.html <<'HTML'
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Health Interoperability Handbook</title>
<link rel="canonical" href="00-Introduction.html">
<meta http-equiv="refresh" content="0; url=00-Introduction.html">
</head><body><p><a href="00-Introduction.html">Health Interoperability Handbook: Introduction</a></p></body></html>
HTML
fi
