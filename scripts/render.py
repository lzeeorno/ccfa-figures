"""Use catalog references to render an editable table or quantitative figure from CSV."""
import argparse
import csv
from decimal import Decimal
from itertools import groupby
from pathlib import Path
import re
from library import read, rank, infer, norm, ROLES

def parse_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        lines = [r for r in csv.reader(f) if r]
    if len(lines) < 2 or any(len(r) != len(lines[0]) for r in lines):
        raise ValueError(f"{path} 需要表头及等宽数据行")
    return lines[0], lines[1:]

def escape(s):
    trans = {"\\":r"\textbackslash{}", "~":r"\textasciitilde{}", "^":r"\textasciicircum{}",
             "↑":r"$\uparrow$", "↓":r"$\downarrow$", "±":r"$\pm$", "→":r"$\rightarrow$",
             "✓":r"$\checkmark$", "✔":r"$\checkmark$", "×":r"$\times$", "−":"-", "—":"---", "–":"--"}
    return "".join(trans.get(ch, "\\"+ch if ch in "&%_{}#$" else ch) for ch in s)

def number(s):
    # Only an explicitly marked metric column is eligible for ranking.
    value = s.split("±")[0].strip().replace("−","-").rstrip("%")
    if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", value):
        return Decimal(value)

def table(headers, rows, ref, ours=None, within=None):
    groups, cols = zip(*(h.split("|",1) if "|" in h else ("", h) for h in headers))
    ranks = {}
    block = headers.index(within) if within else None
    for j, col in enumerate(cols):
        if not col.endswith(("↑","↓")):
            continue
        keys = {r[block] for r in rows} if within else {None}
        for k in keys:
            values = {i:number(r[j]) for i,r in enumerate(rows) if not within or r[block]==k}
            order = sorted({v for v in values.values() if v is not None}, reverse=col.endswith("↑"))
            for i,v in values.items():
                if v in order:
                    ranks[i,j] = order.index(v)+1
    label = ref["id"]
    shade = {"1738b":"FBE9D6", "1738c":"FBE9D6", "1753a":"FFFAD8","1753b":"FFFAD8",
             "1744b":"EEEEEE","1745a":"EEEEEE","1745b":"EEEEEE","1746":"EEEEEE"}.get(label)
    color_rank = ref.get("colors", []) if "三色排名" in ref["tags"] else []
    lines = ["% Reference "+label+" | booktabs, amssymb, xcolor[table]",
             r"\begingroup", r"\small", r"\setlength{\tabcolsep}{"+("3" if len(cols)>7 else "5")+"pt}",
             r"\renewcommand{\arraystretch}{1.1}", r"\begin{tabular}{@{}l"+"c"*(len(cols)-1)+r"@{}}",r"\toprule"]
    if any(groups):
        top, rules, pos = [], [], 1
        for name, part in groupby(groups):
            n=len(list(part))
            top.append(r"\multicolumn{"+str(n)+"}{c}{"+escape(name)+"}")
            if name:
                rules.append(r"\cmidrule(lr){%s-%s}"%(pos,pos+n-1))
            pos+=n
        lines += [" & ".join(top)+r" \\", " ".join(rules)]
    lines += [" & ".join(escape(c) for c in cols)+r" \\",r"\midrule"]
    for i,r in enumerate(rows):
        mark = ours is not None and ours in r
        if i and ((within and rows[i-1][block]!=r[block]) or (mark and ours not in rows[i-1])):
            lines.append(r"\midrule")
        if mark and shade:
            lines.append(r"\rowcolor[HTML]{"+shade+"}")
        cells=[]
        for j,value in enumerate(r):
            cell = escape(value)
            place = ranks.get((i,j))
            if place == 1:
                cell = r"\textbf{"+cell+"}"
                if label=="1746":
                    cell = r"\textcolor[HTML]{AE3931}{"+cell+"}"
            if place == 2 and "下划线" in ref["tags"]:
                cell = r"\underline{"+cell+"}"
            if place and place <= len(color_rank):
                cell = r"\textcolor[HTML]{"+color_rank[place-1].lstrip("#")+"}{"+cell+"}"
            cells.append(cell)
        lines.append(" & ".join(cells)+r" \\")
    return "\n".join(lines + [r"\bottomrule",r"\end{tabular}",r"\endgroup",""])

def plot(datasets, ref, args):
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.ticker import MaxNLocator
    families={f.name for f in font_manager.fontManager.ttflist}
    cn = any(re.search("[\u3400-\u9fff]", str(v)) for v in [datasets,args.titles,args.ylabel,args.xlabel])
    preferred = (["Noto Sans CJK SC","PingFang SC","Microsoft YaHei","SimHei","Heiti TC","Arial Unicode MS"]
                 if cn else ["Arial","Liberation Sans","DejaVu Sans"])
    font=next((f for f in preferred if f in families),None)
    if not font:
        raise ValueError("请安装支持当前标签的字体，如 Noto Sans CJK SC")
    plt.rcParams.update({"font.family":font,"font.size":8, "axes.titlesize":9, "legend.fontsize":6.6,
                        "svg.fonttype":"none", "pdf.fonttype":42, "axes.linewidth":.55,"lines.linewidth":1.1})
    n = len(datasets)
    if args.titles and len(args.titles)!=n:
        raise ValueError("--titles 数目应匹配 CSV 数目")
    fig,axes=plt.subplots(1,n,figsize=(args.width or (3.45 if n==1 else 7.1),args.height or 2.4),
                         squeeze=False,constrained_layout=True)
    colors=ref.get("colors") or ["#24769A","#C66936","#41835F","#A34353","#785197"]
    for i,(headers,rows) in enumerate(datasets):
        ax=axes[0][i]
        x=[r[0] for r in rows]
        names=headers[1:]
        vals=np.array([[float(v) if v.strip() not in ("","NA","—","-") else np.nan for v in r[1:]] for r in rows])
        pos=np.arange(len(x))
        if args.kind=="heatmap":
            cmap=args.cmap or {"1751a":"Reds","1752":"Reds","1744a":"magma"}.get(ref["id"],"viridis")
            im=ax.imshow(vals,cmap=cmap,aspect="auto")
            fig.colorbar(im,ax=ax,shrink=.8)
            ax.set_xticks(range(len(names)))
            ax.set_xticklabels(names,rotation=35,ha="right")
            ax.set_yticks(pos)
            ax.set_yticklabels(x)
        else:
            categorical=args.kind=="bar"
            if not categorical:
                try:
                    pos=np.array([float(v) for v in x])
                except ValueError:
                    categorical=True
            for j,name in enumerate(names):
                highlight=name==args.ours
                color="#C43336" if highlight else colors[j%len(colors)]
                marker="*" if highlight else "os^D+"[j%5]
                y=vals[:,j]
                if args.kind=="bar":
                    w=.78/len(names)
                    ax.bar(pos+(j-(len(names)-1)/2)*w,y,w,color=color,label=name)
                elif args.kind=="scatter":
                    ax.scatter(pos,y,s=33 if highlight else 14,color=color,label=name,marker=marker)
                else:
                    ax.plot(pos,y,color=color,label=name,marker=marker,markersize=5 if highlight else 3)
            if categorical:
                ax.set_xticks(pos)
                ax.set_xticklabels(x)
            else:
                ax.xaxis.set_major_locator(MaxNLocator(6))
            ax.set_axisbelow(True)
            ax.grid(True,axis="y" if args.kind=="bar" else "both",color="#E2E6E8",linewidth=.45)
            ax.legend(loc="best",frameon=True,framealpha=.88,edgecolor="#d5d5d5")
            ax.set_xlabel(args.xlabel or headers[0])
            ax.set_ylabel(args.ylabel or "")
        if args.titles:
            ax.set_title(args.titles[i])
    for ext in (".svg",".pdf",".png"):
        fig.savefig(args.out.with_suffix(ext),dpi=220)
    plt.close(fig)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind",choices=["table","line","scatter","bar","heatmap"])
    p.add_argument("csv",type=Path,nargs="+")
    p.add_argument("--query",default="")
    p.add_argument("--task")
    p.add_argument("--paper",type=Path)
    p.add_argument("--role",choices=["main","ablation","other","transfer"])
    p.add_argument("--ref")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--ours",help="以完整单元格内容指定作者行，或以列名指定待强调的绘图序列")
    p.add_argument("--within",help="按此列分组计算名次")
    p.add_argument("--xlabel")
    p.add_argument("--ylabel")
    p.add_argument("--titles",nargs="+")
    p.add_argument("--cmap")
    p.add_argument("--width",type=float)
    p.add_argument("--height",type=float)
    a=p.parse_args()
    tables=[parse_csv(f) for f in a.csv]
    if a.kind=="table" and len(tables)!=1:
        p.error("一张表使用一个 CSV")
    rows=read()
    paper=a.paper.read_text(encoding="utf-8-sig") if a.paper else ""
    data=" ".join(" ".join(h) for h,_ in tables)
    if a.kind=="table":
        query=a.query
        role=a.role or infer(norm(query), "") or infer(norm(str(tables[0])),data)
        if role not in ("main","ablation","transfer","other"):
            role="main"
        if "|" in data:
            query+=" 分组表头 多数据集"
        if "✓" in str(tables):
            query+=" 勾选"
    else:
        query=a.query+" "+{"line":"折线图 曲线","bar":"柱状图","scatter":"散点图","heatmap":"热力图"}[a.kind]
        role="analysis"
    candidates=rank(rows,query,paper,data,a.task,role,limit=1)
    ref=next((r for r in rows if r["id"]==a.ref),None) if a.ref else (candidates[0][1] if candidates else None)
    if not ref or ROLES[ref["role"]][0]!=ROLES[role][0]:
        p.error("参考编号不存在或图表类型不匹配")
    print("参考",ref["id"],ref["path"],ref["layout"])
    if not a.ref:
        print("匹配依据", " / ".join(candidates[0][2]) or "同类版式")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    if a.kind=="table":
        a.out.with_suffix(".tex").write_text(table(*tables[0],ref,a.ours,a.within),encoding="utf-8")
    else:
        plot(tables,ref,a)

if __name__=="__main__":
    main()
