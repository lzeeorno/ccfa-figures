"""Screenshot collection and weighted tag retrieval. No service or model key required."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "catalog.js"
PREFIX = "window.CCFA = "
ROLES = {
    "mechanism": ("figures", "机制图"), "framework": ("figures", "模型方法框架图"),
    "analysis": ("figures", "其他"), "main": ("tables", "主结果对比"),
    "ablation": ("tables", "组件消融与替换"), "transfer": ("tables", "泛化性实验"),
    "other": ("tables", "其他")
}
TOPICS = json.loads((ROOT / "references/topics.json").read_text(encoding="utf-8"))
HINTS = {
    "framework": "框架图 架构图 pipeline architecture framework overview 流程图",
    "mechanism": "机制图 原理图 motivation 动机图 mechanism 示意图",
    "main": "主表 主结果 benchmark sota table1 定性表 定量表 主对比 main-results",
    "transfer": "泛化性 泛化表 跨骨干 跨任务 插件迁移 generalization plug-and-play transfer",
    "ablation": "消融表 消融实验 组件消融 模块消融 替换实验 ablation w/o",
    "other": "参数表 统计表 耗时表 效率表 其他表",
    "analysis": "分析图 定性图 散点图 折线图 柱状图 热力图 结果图 可视化 相关性矩阵 小提琴图 火山图 饼图 注意力图 erf heatmap curve visualization qualitative plot"
}
CHARTS = {"折线图":"曲线|折线|line plot|line chart|curve", "柱状图":"柱状|柱形|bar plot|bar chart",
          "热力图":"热力图|热图|heatmap", "小提琴图":"小提琴|violin", "饼图":"饼图|pie chart",
          "火山图":"火山图|volcano", "散点图":"散点|scatter", "相关性矩阵":"相关性矩阵|correlation matrix",
          "消融可视化":"消融可视化|visual ablation|ablation visualization", "结果可视化":"结果可视化|定性图|qualitative results"}
EQUIV = ["曲线 折线图 line curve", "热力图 热图 heatmap", "勾选 开关 打勾 checkmark",
         "并排 并列 横排", "可视化 定性 qualitative visualization", "主干 骨干 backbone",
         "双流 双分支 双路 dual-stream", "去除 w/o 移除", "柱状图 bar chart",
         "分组表头 多级表头 二级表头 跨列", "多数据集 多基准", "局部放大 局部特写 zoom",
         "注意力 attention", "混淆矩阵 confusion", "多子图 多面板 多联图"]
def read():
    if not CAT.exists():
        return []
    return json.loads(CAT.read_text(encoding="utf-8")[len(PREFIX):])

def save(rows):
    data = ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    pending = CAT.with_suffix(".tmp")
    pending.write_text(PREFIX + "[\n" + data + "\n]\n", encoding="utf-8")
    pending.replace(CAT)

def part(x):
    if not x or Path(x).name != x or x in (".", "..") or re.search(r'[\\/:*?"<>|]', x):
        raise ValueError("需要一个有效的文件名或分类名 " + x)
    return x

def folder(task, role):
    return ROOT / "素材图" / part(task) / Path(*ROLES[role])

def init(tasks):
    for topic in tasks:
        for role in ROLES:
            folder(topic, role).mkdir(exist_ok=True, parents=True)

def extract(src, dest, box):
    # Read coordinates from the oriented screenshot, with the origin at top left.
    if not box and src.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        shutil.copyfile(src, dest)
        return
    if box:
        x, y, w, h = box
        if min(x, y) < 0 or min(w, h) < 1:
            raise ValueError(str(box))
    if shutil.which("sips"):
        crop = ["-c", str(h), str(w), "--cropOffset", str(y), str(x)] if box else []
        fmt = ["-s", "format", "png"] if dest.suffix == ".png" else ["-s", "format", "jpeg", "-s", "formatOptions", "96"]
        cmd = ["sips", *fmt, *crop, str(src), "--out", str(dest)]
    elif shutil.which("magick"):
        crop = ["-crop", f"{w}x{h}+{x}+{y}", "+repage"] if box else []
        cmd = ["magick", str(src), "-auto-orient", *crop, "-quality", "96", str(dest)]
    else:
        raise ValueError("裁区或 HEIC 解码需 macOS sips 或 ImageMagick。也可传入现成 PNG/JPEG。")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)

def sample_colors(path):
    """Estimate frequently used illustration colors without the paper or ink."""
    try:
        from PIL import Image
    except ImportError:
        return []
    bins = Counter()
    with Image.open(path) as im:
        if im.mode not in ("RGB","RGBA"):
            return []
        for y in range(0, im.height, 4):
            for x in range(0, im.width, 4):
                pixel = im.getpixel((x,y))
                if len(pixel)==4 and pixel[3]<192:
                    continue
                rgb = pixel[:3]
                if max(rgb)-min(rgb)>22 and max(rgb)>105:
                    bins[tuple(v//16*16+8 for v in rgb)] += 1
    selected = []
    for rgb,count in bins.most_common():
        if count < 5 or len(selected)==6:
            break
        if all(sum((v-u)**2 for v,u in zip(rgb,other)) > 48**2 for other in selected):
            selected.append(rgb)
    return ["#%02X%02X%02X" % c for c in selected]

def ingest(spec, source):
    rows = read()
    ids = {r["id"] for r in rows}
    for r in json.loads(Path(spec).read_text(encoding="utf-8")):
        key, task, role = part(r["id"]), r["task"], r["role"]
        if not isinstance(r.get("tags"),list) or not r.get("layout"):
            raise ValueError("需要 tags 数组及 layout 描述 " + key)
        if key in ids:
            raise ValueError("编号已存在 " + key)
        name = part(r["source"])
        src = Path(source) / name
        archive = ROOT / "原始截图" / name
        archive.parent.mkdir(exist_ok=True)
        if not src.is_file():
            raise FileNotFoundError(src)
        if archive.exists() and not archive.samefile(src) and archive.read_bytes() != src.read_bytes():
            raise ValueError("原图重名，请换文件名 " + name)
        if not archive.exists():
            shutil.copyfile(src, archive)
        init([task])
        ext = src.suffix.lower()
        if ext not in (".png", ".jpg", ".jpeg", ".webp") or (r.get("box") and ext != ".png"):
            ext = ".jpg"
        target = folder(task, role) / (key + "-" + part(r["title"]) + ext)
        extract(src, target, r.get("box"))
        r["path"] = target.relative_to(ROOT).as_posix()
        if role in ("framework","mechanism") and not r.get("colors"):
            r["colors"] = sample_colors(target)
            if r["colors"]:
                r["sampled"] = True
        rows.append(r)
        ids.add(key)
    save(rows)
    print("累计", len(rows), "条")

def norm(s):
    return re.sub(r"[\s_]+", " ", s.casefold()).strip()

def contains(term, s):
    if not term:
        return False
    if term.isascii():
        return bool(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", s))
    return term in s

def topic_hits(s):
    return {t for t, words in TOPICS.items() if any(contains(norm(a), s) for a in [t] + words)}

def chart_type(s):
    return next((tag for tag, pattern in CHARTS.items() if re.search(pattern,s)),None)

def infer(s, data):
    if chart_type(s) or "可视化" in s:
        return "analysis"
    if any(w in s for w in ["消融表","消融实验表","组件表","替换表","ablation table"]):
        return "ablation"
    if "table" in s and "ablation" in s:
        return "ablation"
    roles = [k for k, words in HINTS.items() if any(contains(norm(a), s) for a in words.split())]
    if "analysis" in roles and any(w in s for w in ["图", "plot", "curve", "visualization", "heatmap"]):
        return "analysis"
    if roles:
        return roles[0]
    if any(w in s for w in ["消融", "组件", "替换"]):
        return "ablation"
    if any(w in s for w in ["泛化", "迁移"]):
        return "transfer"
    if "✓" in s or "✔" in s:
        return "ablation"
    return "main" if data or "表" in s else None

def rank(rows, query="", paper="", data="", task=None, role=None, ratio=None, limit=5):
    q = norm(query)
    body = norm(paper)
    header = norm(data)
    role = role or infer(q, "") or (infer(header, data) if data else infer(body, ""))
    chart = chart_type(q) if role == "analysis" else None
    chart_present = chart and any(chart in r["tags"] and r["role"]=="analysis" for r in rows)
    preferred = ({task} if task in TOPICS else topic_hits(norm(task or ""))) or topic_hits(q)
    if task and not preferred:
        preferred = {task}
    context = topic_hits(body + " " + header)
    wanted = preferred or context
    # Match bilingual tags, with lower weight for terms only in a long manuscript.
    matches = {}
    all_terms = {t for r in rows for t in r.get("tags", []) + [r["id"], r.get("work", ""), r["title"]]}
    for weight, s in [(1, body), (3, header), (5, q)]:
        if not s:
            continue
        for group in EQUIV:
            if any(contains(w, s) for w in group.split()):
                s += " " + group
        for t in all_terms:
            if contains(norm(t), s):
                matches[t] = weight
    results = []
    for r in rows:
        if r.get("same"):
            continue
        if role and role != r["role"] and role not in r.get("also_roles", []):
            continue
        if chart_present and chart not in r["tags"]:
            continue
        score = 0
        why = []
        if chart and not chart_present:
            why.append("库中暂无"+chart+"，仅借用配色或布局")
            if "折线图" in r["tags"] and chart in ("小提琴图","柱状图","饼图","火山图"):
                score += 42
        if r["task"] in wanted:
            score += 36 if preferred else 25
            why.append(r["task"])
        elif wanted.intersection(r.get("related", [])):
            score += 20
            why.append("相关方向")
        elif r["task"] in context:
            score += 6
            why.append("正文方向")
        elif wanted:
            why.append("跨方向借鉴")
        hits = set(matches).intersection(r.get("tags", []) + [r.get("work", ""), r["title"], r["id"]])
        score += min(32, sum(matches[t] * (2 if t == r.get("work") else 1) for t in hits))
        if contains(norm(r["id"]), q):
            score += 100
        why.extend(sorted(hits))
        if role and r["role"] == role:
            score += 3
        if ratio and r.get("box"):
            w, h = r["box"][2:]
            score += 7 * math.exp(-abs(math.log(w / h / ratio)) * 2)
        if "总览" in r.get("tags", []) and "总览" not in hits:
            score -= 40
        results.append((score, r, why))
    results.sort(key=lambda z: -z[0])
    return results[:limit]

def describe(results):
    common = Counter(t for _, r, _ in results for t in set(r.get("tags", [])))
    ratios = sorted(round(r["box"][2]/r["box"][3],2) for _,r,_ in results if r.get("box"))
    return {"aspect_ratios": ratios,
            "common": {k:v for k,v in sorted(common.items(), key=lambda kv:(-kv[1],kv[0])) if v>1},
            "neighbors": [dict(r, matched=why or ["仅版式候选"], score=round(score,1)) for score,r,why in results]}

def summary(rows):
    print(len({r['source'] for r in rows}), "张原图 /", len(rows), "个区域 /",
          len({r['task'] for r in rows}), "个有素材的研究方向")
    for role in ROLES:
        group = [r for r in rows if r["role"] == role and not r.get("same")]
        tags = Counter(t for r in group for t in r['tags'])
        print(role,len(group), " ".join(f"{t}×{n}" for t,n in tags.most_common(8) if n>1))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    sub.add_parser("stats")
    a = sub.add_parser("add")
    a.add_argument("spec")
    a.add_argument("--source", required=True)
    m = sub.add_parser("match")
    m.add_argument("query", nargs="?", default="")
    m.add_argument("--paper", type=Path)
    m.add_argument("--results", type=Path)
    m.add_argument("--task")
    m.add_argument("--role", choices=ROLES)
    m.add_argument("--ratio", type=float)
    m.add_argument("-k", type=int, default=5)
    args = p.parse_args()
    rows = read()
    if args.command == "init":
        init(set(TOPICS) | {r["task"] for r in rows})
        summary(rows)
    elif args.command == "add":
        ingest(args.spec, args.source)
    elif args.command == "stats":
        summary(rows)
    else:
        paper = args.paper.read_text(encoding="utf-8-sig") if args.paper else ""
        data = args.results.read_text(encoding="utf-8-sig") if args.results else ""
        print(json.dumps(describe(rank(rows, args.query, paper, data, args.task, args.role, args.ratio, args.k)),
                         ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
