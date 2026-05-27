#!/usr/bin/env python3
"""
slides_cli.py — split a multi-slide HTML deck into per-slide files for parallel
                editing, then merge them back.

适用场景:
  - 一个 deck 有 5-10 张 slide,想让多个 subagent / 多个 worktree 并行改不同 slide
  - 改大段 SVG 时想把 slide 单独拿出来在浏览器渲染调试,不被其他 slide 干扰

工作流:
  1. split  把 deck.html 拆成 slide-01.html, slide-02.html, ...
  2. 并行编辑各 slide-NN.html(每个都是独立可渲染的 HTML)
  3. merge  把改后的 slides 合回 deck.html

约束:
  - split-edit-merge 期间不要新增 / 删除 slide(template 的 marker 数量是定的)
  - 如果需要增减 slide,先 merge 回去、改完后再 split

Usage:
    python3 slides_cli.py split /path/to/deck.html [--out-dir DIR]
    python3 slides_cli.py merge /path/to/split-dir [--output PATH]

拆分后的目录:
    <out-dir>/
      _template.html        # 原 deck,每个 <section> 被换成占位 marker
      _manifest.json        # 原文件路径 / slide 顺序 / 各 slide 标题
      slide-01.html         # 第 1 张 slide,独立可在浏览器打开
      slide-02.html
      ...
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# 占位 marker — merge 阶段用同样的字符串定位插入点
MARKER_FMT = "<!-- [SPLIT MARKER] slide-body {idx:02d} -->"
MARKER_RE = re.compile(r"<!-- \[SPLIT MARKER\] slide-body (\d+) -->")

# 抓取 <section ...> ... </section>(non-greedy,假定不嵌套)
SECTION_RE = re.compile(r"(<section\b[^>]*>.*?</section>)", re.DOTALL)


def split_html(deck_path: Path, out_dir: Path) -> None:
    html = deck_path.read_text(encoding="utf-8")

    # 定位 <main> ... </main>:section 都在 main 里
    main_match = re.search(r"(<main\b[^>]*>)(.*?)(</main>)", html, re.DOTALL)
    if not main_match:
        raise SystemExit("No <main>...</main> found — is this an html-ppt deck?")

    prelude = html[: main_match.start(2)]
    main_body = main_match.group(2)
    postlude = html[main_match.end(2) :]

    sections = SECTION_RE.findall(main_body)
    if not sections:
        raise SystemExit("No <section> blocks found inside <main>.")

    out_dir.mkdir(parents=True, exist_ok=True)

    # 构造 template:每个 section → marker
    template_main = main_body
    for i, sec in enumerate(sections, 1):
        marker = MARKER_FMT.format(idx=i)
        # 用 count + replace 替代正则,避免特殊字符踩坑
        if template_main.count(sec) != 1:
            raise SystemExit(
                f"Section #{i} 在 main 内不唯一(出现 {template_main.count(sec)} 次),"
                f"无法可靠 split。检查 deck 结构是否有重复 section。"
            )
        template_main = template_main.replace(sec, marker, 1)

    template_html = prelude + template_main + postlude
    (out_dir / "_template.html").write_text(template_html, encoding="utf-8")

    # 各 slide 独立 HTML:同样的 prelude/postlude + 该 section
    manifest = {"source": str(deck_path.resolve()), "slides": []}

    for i, sec in enumerate(sections, 1):
        title_match = re.search(
            r'<h2[^>]*class="slide-title"[^>]*>(.*?)</h2>', sec, re.DOTALL
        )
        if title_match:
            title = re.sub(r"<[^>]+>", "", title_match.group(1)).strip()
        else:
            title = f"Slide {i}"

        single_html = prelude + sec + postlude
        # 加 banner 提醒这是 split 出来的;不能用字面 &lt;section&gt; 字样,会被 SECTION_RE 误匹配
        banner = (
            f"<!-- AUTO-SPLIT slide {i}/{len(sections)} - "
            f"edit only this slide; do not add or remove slide blocks. "
            f"Re-run slides_cli.py if you need to change deck structure. -->"
        )
        single_html = single_html.replace("<body>", f"<body>\n{banner}", 1)

        slide_path = out_dir / f"slide-{i:02d}.html"
        slide_path.write_text(single_html, encoding="utf-8")
        manifest["slides"].append(
            {"index": i, "file": slide_path.name, "title": title}
        )

    (out_dir / "_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"[split] {len(sections)} slides → {out_dir}")
    for s in manifest["slides"]:
        print(f"  {s['file']}  {s['title']}")
    print(f"\n下一步:并行编辑 {out_dir}/slide-*.html,改完后")
    print(f"  python3 {sys.argv[0]} merge {out_dir}")


def merge_html(split_dir: Path, output: Path | None) -> None:
    template_path = split_dir / "_template.html"
    manifest_path = split_dir / "_manifest.json"
    if not template_path.exists() or not manifest_path.exists():
        raise SystemExit(
            f"{split_dir} 里缺 _template.html 或 _manifest.json — "
            f"这个目录不是 slides_cli.py split 产生的"
        )

    template = template_path.read_text(encoding="utf-8")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    slide_files = sorted(split_dir.glob("slide-*.html"))
    if not slide_files:
        raise SystemExit("No slide-*.html files in split dir.")

    # 取出每个 slide-NN.html 中的 <section>
    sections: list[tuple[int, str]] = []
    for sf in slide_files:
        m = re.search(r"slide-(\d+)\.html", sf.name)
        if not m:
            continue
        idx = int(m.group(1))
        html = sf.read_text(encoding="utf-8")
        secs = SECTION_RE.findall(html)
        if len(secs) != 1:
            raise SystemExit(
                f"{sf.name} 含 {len(secs)} 个 <section>,期望恰好 1 个。"
                f"不要在 split 出的文件里增删 section。"
            )
        sections.append((idx, secs[0]))

    sections.sort(key=lambda x: x[0])

    # 校验 marker 数量 = section 文件数量
    markers_in_template = MARKER_RE.findall(template)
    if len(markers_in_template) != len(sections):
        raise SystemExit(
            f"template 里有 {len(markers_in_template)} 个 marker,"
            f"但只找到 {len(sections)} 个 slide-*.html。"
            f"split 期间不要新增 / 删除 slide;如需结构调整,先 merge → 改 → 再 split。"
        )

    merged = template
    for idx, sec in sections:
        marker = MARKER_FMT.format(idx=idx)
        if marker not in merged:
            raise SystemExit(
                f"template 里找不到 {marker} — slide-{idx:02d}.html 没对应位置"
            )
        merged = merged.replace(marker, sec, 1)

    output = output or Path(manifest["source"])
    output.write_text(merged, encoding="utf-8")
    print(f"[merge] {len(sections)} slides → {output}")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("split", help="拆 deck 成多个 slide-NN.html")
    sp.add_argument("deck", type=Path, help="待拆分的 deck HTML")
    sp.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="输出目录,默认 <deck-basename>-split/",
    )

    mp = sub.add_parser("merge", help="把 split 出的 slide-*.html 合回 deck")
    mp.add_argument("dir", type=Path, help="split 目录(含 _template.html / _manifest.json)")
    mp.add_argument(
        "--output",
        type=Path,
        default=None,
        help="合并输出路径,默认覆盖 manifest 里记录的原 deck",
    )

    args = ap.parse_args()

    if args.cmd == "split":
        out = args.out_dir or args.deck.parent / f"{args.deck.stem}-split"
        split_html(args.deck, out)
    elif args.cmd == "merge":
        merge_html(args.dir, args.output)


if __name__ == "__main__":
    main()
