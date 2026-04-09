#!/bin/bash

# Check arg
if [ "$#" -lt 1 ] || [ "$#" -gt 3 ]; then
  echo "Usage: $0 <FONTTYPE> [INCLUDE_KEYWORDS] [BLACKLIST_FILE]"
  echo "  FONTTYPE: color, flat, hc, or hc-inv"
  exit 1
fi

if [ "$1" = 'color' ]; then
  FONTTYPE='Color'
elif [ "$1" = 'flat' ]; then
  FONTTYPE='Flat'
elif [ "$1" = 'hc' ]; then
  FONTTYPE='High Contrast'
elif [ "$1" = 'hc-inv' ]; then
  FONTTYPE='High Contrast Inverted'
fi

# On error, exit immediately.
set -e

# Remove potential leftovers from older builds.
rm -rf venv build

# Create clean Python environment.
python -m venv --upgrade-deps venv

if [ -f venv/bin/activate ]; then
  source venv/bin/activate # For Mac, Linux
else
  source venv/Scripts/activate # For Windows
fi

INCLUDE_KEYWORDS="${2:-}"
BLACKLIST_FILE="${3:-blacklist.json}"

pip install nanoemoji
pip install brotli # Add for conversion of woff2
python -m prepare "${FONTTYPE}" "${INCLUDE_KEYWORDS}" "${BLACKLIST_FILE}"

if [ -d venv/Lib/site-packages/nanoemoji ]; then
  git apply --directory venv/Lib/site-packages/nanoemoji nanoemoji.patch # For Windows
else
  git apply --directory venv/lib/*/site-packages/nanoemoji nanoemoji.patch # For Mac, Linux
fi

pushd build
FILES=$(find . -maxdepth 1 -name "*.svg" | sort)
for name in ${FILES}; do
  mv ${name} ${name:10:100}
done

FILES=$(find . -maxdepth 1 -name "*.svg" | sort)

TTFFILENAME=$(echo "FluentEmoji${FONTTYPE}.ttf" | sed 's/ //g')

nanoemoji --color_format glyf_colr_1 --family "Fluent Emoji ${FONTTYPE}" --output_file "${TTFFILENAME}" ${FILES}

# clean up.
rm -rf *.svg
popd
rm -rf venv
