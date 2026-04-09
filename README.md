# Fluent Emoji Webfont 🤗

基于 [Fluent Emoji Webfont](https://github.com/tetunori/fluent-emoji-webfont) 的二次修改版本。

在保留原有字体构建能力的基础上，当前版本新增了以下功能：

- **名称关键词过滤**：构建时可按关键词筛选 emoji，只生成需要的子集字体，减少字体体积
- **黑名单过滤**：可通过 `blacklist.json` 排除指定 emoji / unicode，避免不需要的字形被打包
- **更适合按需裁剪使用**：便于为 Web、uni-app、微信小程序等场景生成精简版 emoji 字体

> [!IMPORTANT]
> 本项目使用了 **Git submodule** 管理 `fluentui-emoji` 依赖。
> 如果只执行普通的 `git clone`，子模块内容不会自动下载完整。
>
> 请使用以下命令克隆仓库：
>
> ```bash
> git clone --recurse-submodules https://github.com/xyangsan/fluent-emoji-webfont.git
> ```
>
> 如果已经执行过 `git clone`，请再执行：
>
> ```bash
> git submodule update --init --recursive
> ```

## 关键脚本说明
`prepare.py`
用于准备构建所需的 emoji SVG 资源，是整个字体生成流程的预处理脚本。它的主要职责包括：

- 根据传入的 `fontType` 选择对应风格的 SVG 资源
- 支持按 `include_keywords` 对 emoji 路径或名称做关键词筛选
- 支持读取 `blacklist.json`，排除指定 glyph 或 unicode
- 将筛选后的 SVG 统一复制到 `build/` 目录，并重命名为后续构建工具可识别的格式
- 收集元数据，生成后续构建所需的输入集合
- 对部分 SVG 内容做清理和兼容处理，便于 `nanoemoji` 后续打包使用

简单理解：
`prepare.py` 负责“挑选哪些 emoji 参与构建，并把原始素材整理好”。

---

`build_woff2.sh`

用于构建 WOFF2 Web 字体。这是面向 Web 场景的主构建脚本，主要流程如下：

- 校验参数：支持 `fontType`、可选关键词、可选黑名单文件
- 创建并初始化 Python 虚拟环境
- 安装 `nanoemoji`、`brotli` 等依赖
- 调用 `prepare.py` 预处理 SVG 资源
- 对 `nanoemoji` 打补丁，避免某些不兼容 glyph 直接导致构建中断
- 按分组批量生成 `.ttf`
- 再将 `.ttf` 转换为 `.woff2`
- 最终输出对应的字体文件和 CSS 文件到 `dist/` 目录

支持的命令格式：

``` Bash 
./build_woff2.sh <FONTTYPE> [INCLUDE_KEYWORDS] [BLACKLIST_FILE]
```

简单理解：
`build_woff2.sh` 负责“把筛选后的 emoji 打包成可用于网页的 WOFF2 字体和配套 CSS”。

---

`build_ttf.sh`

用于构建 TTF 字体，适合需要直接使用 TrueType 字体文件的场景。它本身是一个入口脚本，主要职责是：

校验参数是否合法
判断中间产物 `./build/build/*.ttf` 是否已经存在
如果不存在，则先调用第一阶段构建脚本 `build_ttf01.sh`，并把关键词与黑名单参数继续传下去
然后调用第二阶段脚本 `build_ttf02.sh` 完成最终 TTF 输出

支持的命令格式：
``` Bash
./build_ttf.sh <FONTTYPE> [INCLUDE_KEYWORDS] [BLACKLIST_FILE]
```

简单理解：
`build_ttf.sh` 负责“组织并触发 TTF 构建流程”，本身更像一个总入口。

---

## 快速使用

### 1. 仅按字体类型构建

```bash
./build_woff2.sh flat
```

### 2. 按关键词筛选构建

只构建名称或路径中匹配这些关键词的 emoji：

```bash
./build_woff2.sh flat face,smile,hand,walking,running,kiss,heart
```

### 3. 按关键词 + 黑名单构建

在关键词筛选基础上，再排除 `blacklist.json` 中配置的 emoji：

```bash
./build_woff2.sh flat face,smile,hand,walking,running,kiss,heart blacklist.json
```

### 4. 仅按字体类型构建 TTF

```bash
./build_ttf.sh flat
```

### 5. 按关键词筛选构建 TTF

```bash
./build_ttf.sh flat face,smile,hand,walking,running,kiss,heart
```

### 6. 按关键词 + 黑名单构建 TTF

```bash
./build_ttf.sh flat face,smile,hand,walking,running,kiss,heart blacklist.json
```

## 参数说明

```bash
./build_woff2.sh <fontType> [include_keywords] [blacklist_file]
```

- `fontType`：字体类型，可选 `color`、`flat`、`hc`、`hc-inv`
- `include_keywords`：可选，多个关键词用英文逗号分隔，例如 `face,smile,heart`
- `blacklist_file`：可选，黑名单文件路径，默认是 `blacklist.json`

## 适用场景

适合以下场景：

- Web 项目中只需要一部分 emoji
- 需要剔除特定 emoji 或兼容性不好的字形
- 需要为不同业务模块生成不同的 emoji 子集字体

Version 0.8.5

<img src="./images/keyVisual.png" width="640px"/>

You can confirm from [Listing emoji sample](https://tetunori.github.io/fluent-emoji-webfont/sample/list/) or [p5.js sample](https://tetunori.github.io/fluent-emoji-webfont/sample/p5.js_usage).

# Description 🖊️

This repository supplies Webfont version of [`Fluent Emoji`](https://github.com/microsoft/fluentui-emoji) from Microsoft.  
By using this, You can use `Fluent Emoji` anywhere/anytime with any device (even with a non-Windows device)!  
Here you can choose one of four types of `Fluent Emoji`.

- `Fluent Emoji Color`  
  <img src="./images/colorSample.png" width="360px"/>

- `Fluent Emoji Flat`  
  <img src="./images/flatSample.png" width="360px"/>

- `Fluent Emoji High Contrast`  
  <img src="./images/highContrastSample.png" width="360px"/>

- `Fluent Emoji High Contrast Inverted`  
  <img src="./images/highContrastInvertedSample.png" width="360px"/>

Now, there are `.woff2` and `.ttf` fonts in this repository.

# Samples

- [p5.js demo](https://tetunori.github.io/fluent-emoji-webfont/sample/p5.js_usage)
- [Listing emoji](https://tetunori.github.io/fluent-emoji-webfont/sample/list)

<img src="./images/listSampleScreen.png" width="640px"/>

# How to use 🪄

## General usage

Add `@import url('***.css')` and `font-family` in your `.css` file as below:

```css
@import url('https://tetunori.github.io/fluent-emoji-webfont/dist/FluentEmojiColor.css');

html, body {
  ...
  font-family: 'Fluent Emoji Color';
  ...
}
```

Here are the other options for `font-family`:

```css
@import url('https://tetunori.github.io/fluent-emoji-webfont/dist/FluentEmojiFlat.css');
...
font-family: 'Fluent Emoji Flat';
```

```css
@import url('https://tetunori.github.io/fluent-emoji-webfont/dist/FluentEmojiHighContrast.css');
...
font-family: 'Fluent Emoji High Contrast';
```

```css
@import url('https://tetunori.github.io/fluent-emoji-webfont/dist/FluentEmojiHighContrastInverted.css');
...
font-family: 'Fluent Emoji High Contrast Inverted';
```

## p5.js usage

After `@import url('***.css')` in `.css` file as in the section '[General usage](#general-usage)', call `textFont()` as below:

```javascript
function setup() {
  createCanvas(windowWidth, windowHeight);
  textFont('Fluent Emoji Color');
}

function draw() {
  background(0);
  text('🐲🥳🎉👏🎊🍻', width / 2, height / 2);
}
```

**Note: The font might take a time to load, so if it does not work, try reloading it in your browser.**

You can also use this fonts in the web based coding site like [OpenProcessing](https://openprocessing.org/).  
See the samples below:

- [Fluent Emoji Webfont sample 1 in OpenProcessing](https://openprocessing.org/sketch/2498589)
- [Fluent Emoji Webfont sample 2 in OpenProcessing](https://openprocessing.org/sketch/2498586)

## TTF usage

Download following `ttf` fonts and use them as you like 👍:

- [FluentEmojiColor.ttf](https://tetunori.github.io/fluent-emoji-webfont/dist/FluentEmojiColor.ttf)
- [FluentEmojiFlat.ttf](https://tetunori.github.io/fluent-emoji-webfont/dist/FluentEmojiFlat.ttf)
- [FluentEmojiHighContrast.ttf](https://tetunori.github.io/fluent-emoji-webfont/dist/FluentEmojiHighContrast.ttf)
- [FluentEmojiHighContrastInverted.ttf](https://tetunori.github.io/fluent-emoji-webfont/dist/FluentEmojiHighContrastInverted.ttf)

# Environment

Currently, this fonts have a lot of bugs and restrictions. Please refer to the following table and [GitHub Issues](https://github.com/tetunori/fluent-emoji-webfont/issues) for the latest status.  
I am also super welcoming your confirmation. Please feel free to comment for your confirmation result in the issue thread: [(#17) Confirmation results in each environment](https://github.com/tetunori/fluent-emoji-webfont/issues/17).

| Environment | [Listing sample](https://tetunori.github.io/fluent-emoji-webfont/sample/list) | [p5.js sample](https://tetunori.github.io/fluent-emoji-webfont/sample/p5.js_usage) | Ref: [Noto Color Emoji](https://fonts.google.com/noto/specimen/Noto+Color+Emoji) | Note |
| --- | --- | --- | --- | --- |
| 💻Windows 11, Chrome | ✅ | ✅ | ✅ | Windows 11 Home `v10.0.26100`, Chrome `v131.0.6778.205` |
| 💻Windows 11, Edge | ✅ | ✅ | ✅ | Windows 11 Home `v10.0.26100`, Edge `v131.0.2903.112` |
| 💻macOS, Chrome | ✅ | ✅ | ✅ | M2 Mac `Sonoma v14.7.1`, Chrome `v131.0.6778.205` |
| 💻macOS, Safari | ❌ | 🤔 | ❌ | M2 Mac `Sonoma v14.7.1`, Safari `v17.6(19618.3.11.11.5)`. Listing: lots of emojis are not shown or need many time to render. p5.js: Basically good but some characters are not displayed correctly. |
| 📱iOS, Chrome | ❌ | 🤔 | ❌ | iOS `18.1.1`, Chrome `v131.0.6778.154`. Listing: lots of emojis are not shown. p5.js: Basically good but some characters are not displayed. |
| 📱iOS, Safari | ❌ | 🤔 | ❌ | iOS `18.1.1`. Listing: lots of emojis are not shown. p5.js: Basically good but some characters are not displayed. |
| 📱Android, Chrome | ❔ | ❔ | ❔ | Not tested yet. |
| 💻ChromeOS, Chrome | ❔ | ❔ | ❔ | Not tested yet. |

# Maintenance

## Environment

Here is my dev environment:

- OS: Windows 11 Home `v10.0.26100`
- Browser: Google Chrome `v131.0.6778.205`
- Python: `v3.11.9`

## `fluent-emoji` submodule

Basically, a fixed version of `fluent-emoji` submodule is used for this build. You can update the submodule as below:

```bash
git submodule update --remote
```

Then, commit the change after git processing (a few minutes).

## Build

### Web Open Font Format 2.0 (`*.woff2`)

Execute `build_woff2.sh` with a `fontType` option:

```bash
./build_woff2.sh color
```

#### Build with keyword filtering

```bash
./build_woff2.sh flat face,smile,hand,walking,running,kiss,heart
```

#### Build with keyword filtering and blacklist

```bash
./build_woff2.sh flat face,smile,hand,walking,running,kiss,heart blacklist.json
```

- `fontType`: `color`, `flat`, `hc`, or `hc-inv`
- `include_keywords`: optional, comma-separated keywords
- `blacklist_file`: optional, defaults to `blacklist.json`

Then, you can get `FluentEmoji***NNN.woff2` files and a `FluentEmoji***.css` file after a long build time (about half an hour).

### TrueType Font (`*.ttf`)

Execute `build_ttf.sh` with a `fontType` option:

```bash
./build_ttf.sh color
```

- Options: `color`, `flat`, `hc` for `High Contrast`, and `hc-inv` for `High Contrast Inverted`

Then, you can get `FluentEmoji***.ttf` files after a long build time (about half an hour).

### Via GitHub Actions

Now we can build with GitHub Actions! Just access the [build workflow page](https://github.com/tetunori/fluent-emoji-webfont/actions/workflows/buildFont.yml) and press the `Run workflow` button with any Font Format / Font Type as you like. Built artifact will be attached in the result page as a `Font` zip file.

> [!IMPORTANT]
> For only making `color` ttf font, please select `macos-latest` in `runs-on` property. Otherwise, it fails due to the time restriction (6 hours) of GitHub Actions. If it fails even with the `macos-latest` setting, execute twice. The second time the cache will be used and the job time will be reduced.

## Test / Confirm

### Local test

Before a release, we can test with local server. If you execute the commands below:

```bash
chmod 777 ./test/confirmDist/prepare.sh
./test/confirmDist/prepare.sh
```

Test folders `tmp-ttf` and `tmp-woff2` under `./test/confirmDist/` will be made. These folders have 2 samples referring to the fonts in the `dist` folder. Then, launch the `index.html` with `liveServer` in Visual Studio Code.

### Listing emojis

Check the result with the [Listing emoji](https://tetunori.github.io/fluent-emoji-webfont/sample/list) sample.  
You can also update the JS list file `sample/list/glyphs.js` with the command below:

```bash
python makelist.py
```

# License ⚖️

Copyright (c) 2024 [Tetsunori Nakayama](https://github.com/tetunori). MIT License.

# Author 🧙‍♂️

Tetsunori Nakayama

# References 📚

## fluentui-emoji

All of SVG font assets and other images. Huge thanks and 💕 to Microsoft.  
[fluentui-emoji](https://github.com/microsoft/fluentui-emoji) by [microsoft](https://github.com/microsoft). MIT License.

## fluent-color-emoji

Conversion scripts.  
[fluent-color-emoji](https://github.com/GCMarvin/fluent-color-emoji) by [GCMarvin](https://github.com/GCMarvin). The Unlicense.

## p5.js

For sample code.  
[p5.js](https://github.com/processing/p5.js) by [Processing Foundation](https://github.com/processing). GNU Lesser General Public License v2.1.
