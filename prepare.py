import sys
import re
from functools import partial
from json import loads, dumps
from operator import ne
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import parse, register_namespace, tostring
import subprocess


NUMBER_RE = re.compile(r"-?\d+(?:\.\d+)?(?:e[-+]?\d+)?", re.IGNORECASE)

SVG_NS = "{http://www.w3.org/2000/svg}"


def normalize_unicode(value: str) -> str:
    return " ".join(filter(partial(ne, "fe0f"), str(value).lower().split()))


def load_blacklist(blacklist_path: str = "blacklist.json"):
    path = Path(blacklist_path)
    if not path.exists():
        return set(), set()

    data = loads(path.read_text(encoding="utf-8"))

    blacklist_glyphs = set()
    blacklist_unicodes = set()

    if isinstance(data, list):
        for item in data:
            # 支持 blacklist.json = ["😀", "😎", ...]
            if isinstance(item, str):
                blacklist_glyphs.add(item)
            # 兼容旧格式: [{"glyph": "...", "unicode": "..."}]
            elif isinstance(item, dict):
                glyph_value = item.get("glyph")
                unicode_value = item.get("unicode")

                if glyph_value:
                    blacklist_glyphs.add(glyph_value)
                if unicode_value:
                    blacklist_unicodes.add(normalize_unicode(unicode_value))

    return blacklist_glyphs, blacklist_unicodes


def parse_keywords(arg_index: int) -> list[str]:
    if len(args) <= arg_index or not args[arg_index].strip():
        return []
    return [item.strip().lower() for item in args[arg_index].split(",") if item.strip()]


def parse_optional_arg(arg_index: int, default_value: str = "") -> str:
    if len(args) <= arg_index or not args[arg_index].strip():
        return default_value
    return args[arg_index].strip()


def matches_keywords(path: Path, keywords: list[str]) -> bool:
    if not keywords:
        return True
    text = str(path).lower()
    return any(keyword in text for keyword in keywords)


def is_blacklisted(glyph_value: str | None, unicode_value: str | None) -> bool:
    glyph_hit = glyph_value in blacklist_glyphs if glyph_value else False
    unicode_hit = normalize_unicode(unicode_value) in blacklist_unicodes if unicode_value else False
    return glyph_hit or unicode_hit


def format_number(value: float, precision: int = 3) -> str:
    text = f"{value:.{precision}f}".rstrip("0").rstrip(".")
    if text == "-0":
        return "0"
    return text or "0"


def round_numeric_string(text: str, precision: int = 3) -> str:
    def repl(match):
        raw = match.group(0)
        try:
            return format_number(float(raw), precision)
        except ValueError:
            return raw

    return NUMBER_RE.sub(repl, text)


def clean_svg_tree(tree, precision: int = 3):

    removable_tags = {
        f"{SVG_NS}metadata",
        f"{SVG_NS}desc",
        f"{SVG_NS}title",
    }

    removable_attr_names = {
        "data-name",
        "version",
    }

    numeric_attr_names = {
        "x", "y", "x1", "y1", "x2", "y2",
        "cx", "cy", "r", "rx", "ry",
        "width", "height",
        "stroke-width", "stroke-dashoffset",
        "opacity", "fill-opacity", "stroke-opacity",
        "font-size",
    }

    parent_map = {child: parent for parent in tree.iter() for child in parent}

    for elem in list(tree.iter()):
        if elem.tag in removable_tags:
            has_children = len(list(elem)) > 0
            has_text = bool((elem.text or "").strip())
            if not has_children and not has_text:
                parent = parent_map.get(elem)
                if parent is not None:
                    parent.remove(elem)
                continue

        for attr_name in list(elem.attrib.keys()):
            local_name = attr_name.split("}")[-1]

            if local_name in removable_attr_names:
                del elem.attrib[attr_name]
                continue

            value = elem.attrib[attr_name]

            if local_name in numeric_attr_names and value:
                try:
                    elem.attrib[attr_name] = format_number(float(value), precision)
                except ValueError:
                    pass
                continue

    return tree


def getCodePoint(glyph_dir: Path):
    glyph_metadata_path = glyph_dir / "metadata.json"
    glyph_metadata: dict[str, Any] = loads(glyph_metadata_path.read_text(encoding="utf-8"))

    codepoint: str = glyph_metadata["unicode"]
    codepoint = "_".join(filter(partial(ne, "fe0f"), codepoint.split(" ")))
    return codepoint


def isCodepointWorkAroundTarget(codePointText: str):
    targetList = ['🏃', '🏄', '🏊', '🏋', '🏌', '👮', '👰', '👱', '👳', '👷', '💁', '💂', '💆', '💇', '🕵', '🙅', '🙆', '🙇', '🙋', '🙍', '🙎', '🚣', '🚴', '🚵', '🚶', '🤦', '🤵', '🤷', '🤸', '🤹', '🤽', '🤾', '🦸', '🦹', '🧍', '🧎', '🧏', '🧖', '🧗', '🧘', '🧙', '🧚', '🧛', '🧜', '🧝', '🧞', '🧟', '🫃', '⛹']

    # to prevent each font file from getting too big.
    removeTargetList = ['🏃🏿‍➡️', '🏄🏿‍♂️', '🏊🏿‍♂️', '🏋🏿‍♂️', '🏌🏿‍♂️', '👮🏿‍♂️', '👰🏿‍♂️', '👱🏿‍♂️', '👳🏿‍♂️', '👷🏿‍♂️', '💁🏿‍♂️', '💂🏿‍♂️', '💆🏿‍♂️', '💇🏿‍♂️', '🕵🏿‍♂️', '🙅🏿‍♂️', '🙆🏿‍♂️', '🙇🏿‍♂️', '🙋🏿‍♂️', '🙍🏿‍♂️', '🙎🏿‍♂️', '🚣🏿‍♂️', '🚴🏿‍♂️', '🚵🏿‍♂️', '🚶🏿‍➡️', '🤦🏿‍♂️', '🤵🏿‍♂️', '🤷🏿‍♂️', '🤸🏿‍♂️', '🤹🏿‍♂️', '🤽🏿‍♂️', '🤾🏿‍♂️', '🦸🏿‍♂️', '🦹🏿‍♂️', '🧍🏿‍♂️', '🧎🏿‍➡️', '🧏🏿‍♂️', '🧖🏿‍♂️', '🧗🏿‍♂️', '🧘🏿‍♂️', '🧙🏿‍♂️', '🧚🏿‍♂️', '🧛🏿‍♂️', '🧜🏿‍♂️', '🧝🏿‍♂️', '🧞‍♂️', '🧟‍♂️', '🫄🏿', '⛹🏿‍♂️']

    for removeTarget in removeTargetList:
        removeTargetCodePointText = ''
        for removeTargetCP in removeTarget:
            removeTargetCodePointText += format(ord(removeTargetCP), 'x') + '_'
        removeTargetCodePointText = removeTargetCodePointText[:-len('_')]
        removeTargetCodePointText = removeTargetCodePointText.replace('_fe0f', '')
        if codePointText == removeTargetCodePointText:
            return False

    for target in targetList:
        targetCodePoint = format(ord(target), 'x')
        if targetCodePoint in codePointText:
            return True

    return False


args = sys.argv
fonttype = args[1]

# args[2]: include keywords, comma separated, e.g. "face,smile"
# args[3]: blacklist json file, e.g. "blacklist.json"
include_keywords = parse_keywords(2)
blacklist_file = parse_optional_arg(3, "blacklist.json")

dest_dir = Path("build")
glyph_map: dict[Path, Path] = {}
numElementsGroupCriteria = 20

blacklist_glyphs, blacklist_unicodes = load_blacklist(blacklist_file)

metadata_entries: list[dict[str, Any]] = []
glyph_entries: list[dict[str, Any]] = []

skintone_map = {
    "1f3fb": "Light",
    "1f3fc": "Medium-Light",
    "1f3fd": "Medium",
    "1f3fe": "Medium-Dark",
    "1f3ff": "Dark",
}

# Replace target SVGs
subprocess.run("patch -N -p0 < replaceSVG.diff", shell=True)

numGroup = 1
numElementsGroup = 0
gCodePoint = ''

pathList = [
    p for p in Path("fluentui-emoji/assets").iterdir()
    if matches_keywords(p, include_keywords)
]

sortedPathList = sorted(pathList, key=getCodePoint)

prioritizedGlyphs = ["💻", "🔥", "🔬", "🗨️", "🚀", "🚒", "🟩", "🟫", "🦺", "🦼", "🦽", "↔️", "↕️", "☠️", "♀️", "♂️", "⚕️", "⚖️", "⚧️", "✈️", "❄️", "➡️", "⬛", "💼", "🔧", "🦯"]
prioritizedGlyphDirPathList = []


def collect_metadata_entry(glyph_metadata: dict[str, Any], unicode_value: str):
    metadata_entry = dict(glyph_metadata)
    metadata_entries.append(metadata_entry)

    glyph_entries.append({
        "tts": glyph_metadata.get("tts"),
        "glyph": glyph_metadata.get("glyph"),
        "group": glyph_metadata.get("group"),
        "unicode": unicode_value,
    })


def makeGlyphMap(glyph_dir: Path):
    global numGroup
    global numElementsGroup
    global gCodePoint

    glyph_metadata_path = glyph_dir / "metadata.json"
    glyph_metadata: dict[str, Any] = loads(glyph_metadata_path.read_text(encoding="utf-8"))

    if "unicodeSkintones" not in glyph_metadata:
        unicode_value: str = glyph_metadata["unicode"]
        if is_blacklisted(glyph_metadata.get("glyph"), unicode_value):
            return

        codepoint = "_".join(filter(partial(ne, "fe0f"), unicode_value.split(" ")))
        gCodePoint = codepoint
        svg_fonttype = fonttype if fonttype != 'High Contrast Inverted' else 'High Contrast'
        src_path = next(glyph_dir.glob(f"{svg_fonttype}/*.svg"))
        glyph_map[src_path] = dest_dir / f"{numGroup:03}_{numElementsGroup:03}_emoji_u{codepoint}.svg"

        collect_metadata_entry(glyph_metadata, unicode_value)
        numElementsGroup += 1
    else:
        var_metadata: list[str] = glyph_metadata["unicodeSkintones"]
        for unicode_value in var_metadata:
            if is_blacklisted(glyph_metadata.get("glyph"), unicode_value):
                continue

            codepoint = "_".join(filter(partial(ne, "fe0f"), unicode_value.split(" ")))
            skintone = (
                skintone_map.get(codepoint.split("_")[1], "Default")
                if "_" in codepoint
                else "Default"
            )

            if fonttype in ['High Contrast', 'High Contrast Inverted']:
                src_path = next(glyph_dir.glob("Default/High Contrast/*.svg"))
                src_path = Path(f"HC{skintone}" + str(src_path))
            else:
                src_path = next(glyph_dir.glob(f"{skintone}/{fonttype}/*.svg"))

            glyph_map[src_path] = dest_dir / f"{numGroup:03}_{numElementsGroup:03}_emoji_u{codepoint}.svg"
            gCodePoint = codepoint

            collect_metadata_entry(glyph_metadata, unicode_value)
            numElementsGroup += 1

    if numElementsGroup > numElementsGroupCriteria:
        if isCodepointWorkAroundTarget(gCodePoint):
            print(f"continue as workaround, {numGroup}, {numElementsGroup}")
        else:
            numGroup += 1
            numElementsGroup = 0


for glyph_dir in sortedPathList:
    glyph_metadata_path = glyph_dir / "metadata.json"
    glyph_metadata: dict[str, Any] = loads(glyph_metadata_path.read_text(encoding="utf-8"))

    glyph_value = glyph_metadata.get("glyph")
    unicode_value = glyph_metadata.get("unicode")

    if "unicodeSkintones" not in glyph_metadata and is_blacklisted(glyph_value, unicode_value):
        continue

    prioritizedGlyphFound = False
    for prioritizedGlyph in prioritizedGlyphs:
        if glyph_metadata["glyph"] == prioritizedGlyph:
            prioritizedGlyphDirPathList.append(glyph_dir)
            prioritizedGlyphFound = True

    if prioritizedGlyphFound:
        continue

    makeGlyphMap(glyph_dir)

numGroup = 0
numElementsGroup = 0

for glyph_dir in prioritizedGlyphDirPathList:
    makeGlyphMap(glyph_dir)

dest_dir.mkdir()
register_namespace("", "http://www.w3.org/2000/svg")

for src_path, dest_path in glyph_map.items():
    if fonttype in ['High Contrast', 'High Contrast Inverted']:
        for skintone in ["Default", "Light", "Medium-Light", "Medium", "Medium-Dark", "Dark"]:
            src_path_str = str(src_path)
            if skintone in src_path_str:
                src_path = Path(src_path_str.replace(f"HC{skintone}fluentui-emoji", 'fluentui-emoji'))

    tree = parse(src_path)

    if fonttype in ['High Contrast', 'High Contrast Inverted']:
        for elem in tree.iter():
            for attr in elem.attrib:
                if elem.attrib[attr] == "black":
                    elem.attrib[attr] = "#212121"

    if fonttype == 'High Contrast Inverted':
        def invert_hex_color(hex_color):
            if len(hex_color) == 7 and hex_color.startswith('#'):
                r = 255 - int(hex_color[1:3], 16)
                g = 255 - int(hex_color[3:5], 16)
                b = 255 - int(hex_color[5:7], 16)
                return '#{:02X}{:02X}{:02X}'.format(r, g, b)
            return hex_color

        for elem in tree.iter():
            for attr in elem.attrib:
                val = elem.attrib[attr]
                if isinstance(val, str) and val.startswith('#') and len(val) == 7:
                    elem.attrib[attr] = invert_hex_color(val)

    for elem in tree.iter():
        for mask in elem.findall("{http://www.w3.org/2000/svg}mask"):
            elem.remove(mask)
            print(
                f"Removed incompatible mask from {src_path.stem} ({dest_path.stem})."
                " Resulting SVG may look different."
            )

    tree = clean_svg_tree(tree, precision=3)

    dest_path.write_text(
        tostring(tree.getroot(), encoding="unicode"),
        encoding="utf-8"
    )

dist_dir = Path("dist")
dist_dir.mkdir(exist_ok=True)

metadata_js_path = dist_dir / "metadata.json"
glyph_js_path = dist_dir / "glyph.json"

metadata_js_path.write_text(
    dumps(metadata_entries, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

glyph_js_path.write_text(
    dumps(glyph_entries, ensure_ascii=False, indent=2),
    encoding="utf-8"
)