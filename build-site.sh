#!/bin/sh
# Copy the pages into .site-src/ (MkDocs can't use the repository root as its docs folder),
# then build the site into _site/, or serve it locally with:  ./build-site.sh serve
set -e
cd "$(dirname "$0")"
rm -rf .site-src
mkdir -p .site-src
cp README.md [0-9][0-9]-*.md .site-src/
cp -R images notebooks scripts .site-src/
rm -rf .site-src/scripts/__pycache__
if [ "$1" = "serve" ]; then
  mkdocs serve
else
  mkdocs build "$@"
fi
