# CCF A 科研图表库

把论文截图分成可检索的图表区域，再用论文段落和实验结果匹配风格相近的参考图。Codex Skill 名称为 `$ccfa-figures`。打开本地 **[index.html](index.html)** 可按研究任务、用途、论文简称、指标或编号筛选，点击卡片查看大图、色板和原始截图。GitHub 文件页只显示代码，克隆后直接用浏览器打开。

## 在另一台电脑安装

这是公开仓库，无需登录 GitHub 即可下载。你可以把下面这段话发给另一台电脑上的 Codex。

> 请从 https://github.com/lzeeorno/ccfa-figures 克隆并安装同名 Skill，依照 README 初始化目录和绘图依赖，检查图库及近邻检索是否可用。已有安装时直接更新，保留本地改动。

也可以在 macOS 或 Linux 终端执行

```bash
S="${CODEX_HOME:-$HOME/.codex}/skills/ccfa-figures"
git clone https://github.com/lzeeorno/ccfa-figures.git "$S"
python3 "$S/scripts/library.py" init
python3 -m venv "$S/.venv"
"$S/.venv/bin/python" -m pip install -r "$S/requirements.txt"
```

Windows PowerShell 可执行

```powershell
$S = Join-Path $HOME ".codex/skills/ccfa-figures"
if ($env:CODEX_HOME) { $S = Join-Path $env:CODEX_HOME "skills/ccfa-figures" }
git clone https://github.com/lzeeorno/ccfa-figures.git $S
py -3 "$S/scripts/library.py" init
py -3 -m venv "$S/.venv"
& "$S/.venv/Scripts/python.exe" -m pip install -r "$S/requirements.txt"
```

在 Codex 新对话中输入 `$ccfa-figures`。浏览、检索与生成 LaTeX 表格不需要外部模型密钥。分类、读论文、选取截图区域、方法框架仿绘和人工判断由支持看图的 Codex 完成。Python 负责存档、检索、统计和数值渲染。已有 JPG 分类图在其他系统可直接查看。新增 HEIC 或裁区用 macOS 自带 sips，其他平台安装支持相应格式的 ImageMagick 7。编译表格需要本机 LaTeX。

更新使用 `git -C "$S" pull --ff-only`，再运行一次 init 以补全新增方向的空目录。新素材需要在其所在电脑先提交并推送，其他设备才能拉取。请将未发布的论文与原始实验记录保留在论文项目中。

## 直接使用

- `$ccfa-figures 把“待入库”里的截图分类，同一页的图和表拆开，统计主要风格并更新图库。`
- `$ccfa-figures 读 method.tex，找三个与双流融合最接近的框架，在最贴合的版式上按本文连接关系生成可编辑 SVG。`
- `$ccfa-figures 用 results.csv 做恢复主表和组件消融表。主表参考 1730，消融表自动找，交付 LaTeX 并编译核对。`
- `$ccfa-figures 读实验小节和曲线数据，参考 1724 画三联图，输出 SVG 和 PDF。`

[使用流程](SKILL.md) · [入库说明](references/collect.md) · [绘图与制表](references/render.md) · [六篇会议论文的图表对照](references/papers.md)

## 仿绘示例

输入一段说明三帧低光恢复的示例文字。检索首项 [1727 · 多帧去频闪模型](素材图/图像恢复/figures/模型方法框架图/1727-多帧去频闪模型.jpg) 给出上方主路径、下方两栏和虚线残差的版式。示例按自身计算路径绘制，底部两栏分别解释置信度和归一化加权和。夜景为矢量示意，无实验数据。

![可编辑的三帧低光恢复方法示意图](assets/low-light.svg)

## 文件组织

每个研究方向有七个子类。目录树中的“其他”由标签细分。一个原始截图可有多个区域，重复截屏默认只展示信息完整的一张。

```text
素材图/<研究方向>/
  figures/机制图
  figures/模型方法框架图
  figures/其他
  tables/主结果对比
  tables/组件消融与替换
  tables/泛化性实验
  tables/其他
```

原始截图保存在 `原始截图/`。检索和图库共用 `catalog.js`，同名论文或模块字段供定位画面。库名表示目标风格，收录的二次解读、期刊图和未注明来源的示例不代表已核实为 CCF A 会议论文。参考图只用于版面研究，论文中的方法、图像和数字来自使用者提供的研究材料。
