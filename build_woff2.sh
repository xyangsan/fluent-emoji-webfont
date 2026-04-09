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

pip install nanoemoji
pip install brotli # Add for conversion of woff2

# Prepare the emoji SVG files for nanoemoji by:
# 1) Renaming them from 'glyph_name.svg' to 'emoji_uxxxx.svg'.
# 2) Removing SVG masks them, as these are not compatible with picosvg.
#    When this happens, a message is printed, specifying the glyph. This
#    will slightly change how the glyph looks. This is preferred over not
#    including the glyph at all.
# 3) Moving them all into one common directory.
INCLUDE_KEYWORDS="${2:-}"
BLACKLIST_FILE="${3:-blacklist.json}"

python -m prepare "${FONTTYPE}" "${INCLUDE_KEYWORDS}" "${BLACKLIST_FILE}"

# Patch the nanoemoji package to exclude glyphs with incompatibilites
# instead of aborting completely.
if [ -d venv/Lib/site-packages/nanoemoji ]; then
  git apply --directory venv/Lib/site-packages/nanoemoji nanoemoji.patch # For Windows
else
  git apply --directory venv/lib/*/site-packages/nanoemoji nanoemoji.patch # For Mac, Linux
fi

# Build the ttf font file using the COLR1 format for the colored glyphs.
pushd build
LASTFILE=$(ls *.svg -r -1 | head -n 1)
echo ${LASTFILE}
NUMGROUP=$(( 10#${LASTFILE:0:3} ))
echo ${NUMGROUP}

CSSFILENAME=$(echo "FluentEmoji${FONTTYPE}.css" | sed 's/ //g')
echo -n >| "${CSSFILENAME}"

for i in $(seq $NUMGROUP -1 0); do
# for i in $(seq 1 3); do
  echo ${i}
  FILENUM=`printf "%03d" "${i}"`
  FILENAME=$(echo "FluentEmoji${FONTTYPE}${FILENUM}.ttf" | sed 's/ //g')
  echo "${FILENAME}"
  FILES=$(find . -maxdepth 1 -name "${FILENUM}*.svg" | sort)
  echo ${FILES}
  # 如果没有 face 文件，直接跳过，不生成空字体
  if [ -z "$FILES" ]; then
    echo "跳过空分组: ${FILENUM}"
    continue
  fi
  
  for name in ${FILES}; do
    mv ${name} ${name:10:100}
  done
  
  ORGFILES=$(echo "${FILES}" | sed 's/..._..._emoji_u/emoji_u/g')
  echo ${ORGFILES}
  
  if [ -z "${ORGFILES}" ]; then
	echo "跳过空 ORGFILES: ${FILENUM}"
	continue
  fi

  nanoemoji --color_format glyf_colr_1 --family "Fluent Emoji ${FONTTYPE}" --output_file "${FILENAME}" $(echo "${ORGFILES}")
  
  pushd build
  maximum_color --bitmaps --output_file "${FILENAME}" "${FILENAME}"
  mv build/"${FILENAME}" ..
  popd
  
  # WOFFFILENAME=$(echo "FluentEmoji${FONTTYPE}${FILENUM}.woff" | sed 's/ //g')
  # fonttools ttLib ${FILENAME} --flavor woff -o ${WOFFFILENAME}
  WOFF2FILENAME=$(echo "FluentEmoji${FONTTYPE}${FILENUM}.woff2" | sed 's/ //g')
  fonttools ttLib "${FILENAME}" --flavor woff2 -o ../dist/"${WOFF2FILENAME}"

  UNICODERANGE=$( \
    echo $(echo "${ORGFILES}") \
    | sed "s/.\/emoji_u/U+/g" \
    | sed "s/_/, U+/g" \
    | sed "s/.svg/,/g" \
    | sed "s/U+0*/U+/g" \
    | sed -z "s/,\n/;\n/g" \
  )

  echo "
  /* [${FILENUM}] */
  @font-face {
    font-family: 'Fluent Emoji ${FONTTYPE}';
    font-display: swap;
    src: url('https://tetunori.github.io/fluent-emoji-webfont/dist/${WOFF2FILENAME}') format('woff2');
    unicode-range: ${UNICODERANGE}
  }" >> "${CSSFILENAME}"
done

mv "${CSSFILENAME}" ../dist 

# Move the final font file to the build directory and clean up.
rm -rf build *.svg
popd
rm -rf venv
