#!/usr/bin/env python3
"""把交易所研究报告的 HTML 导出为 Markdown。

用法：
    python3 tools/md_export.py            # 转换全部 */*-research.html
    python3 tools/md_export.py okx/okx-research.html

依赖：beautifulsoup4
"""
import glob
import os
import re
import sys

from bs4 import BeautifulSoup, NavigableString, Tag

WS = re.compile(r"[ \t\r\n]+")


def inline(node):
    """把行内元素转成 Markdown 文本。"""
    out = []
    for c in node.children:
        if isinstance(c, NavigableString):
            out.append(str(c))
        elif isinstance(c, Tag):
            name = c.name
            if name in ("strong", "b"):
                inner = inline(c).strip()
                out.append(f"**{inner}**" if inner else "")
            elif name in ("em", "i"):
                inner = inline(c).strip()
                out.append(f"*{inner}*" if inner else "")
            elif name == "code":
                out.append("`" + c.get_text().strip() + "`")
            elif name == "a":
                text = inline(c).strip()
                href = c.get("href", "")
                out.append(f"[{text}]({href})" if href else text)
            elif name == "br":
                out.append("\n")
            elif name in ("svg", "script", "style"):
                continue
            else:
                out.append(inline(c))
    return WS.sub(" ", "".join(out))


def cell(text):
    return text.replace("|", "\\|").strip()


def table_md(table, out):
    rows = []
    head = table.find("thead")
    body = table.find("tbody")
    if head:
        rows.append([cell(inline(th)) for th in head.find_all("th")])
    if body:
        for tr in body.find_all("tr", recursive=False):
            rows.append([cell(inline(td)) for td in tr.find_all(["td", "th"], recursive=False)])
    if not rows:
        return
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    out.append("| " + " | ".join(rows[0]) + " |")
    out.append("|" + "|".join([" --- "] * width) + "|")
    for r in rows[1:]:
        out.append("| " + " | ".join(r) + " |")
    out.append("")


def render(node, out):
    if isinstance(node, NavigableString):
        return
    if not isinstance(node, Tag):
        return
    name = node.name
    classes = node.get("class") or []

    if name in ("script", "style", "svg", "nav"):
        return

    if name in ("div", "main", "header", "article"):
        if "stat-row" in classes:
            for st in node.select(".stat"):
                sl = inline(st.select_one(".sl")).strip() if st.select_one(".sl") else ""
                sv = inline(st.select_one(".sv")).strip() if st.select_one(".sv") else ""
                sn = inline(st.select_one(".sn")).strip() if st.select_one(".sn") else ""
                line = f"- **{sl}**：{sv}"
                if sn:
                    line += f"（{sn}）"
                out.append(line)
            out.append("")
            return
        if "vc" in classes:
            h4 = node.find("h4")
            p = node.find("p")
            title = inline(h4).strip() if h4 else ""
            text = inline(p).strip() if p else ""
            out.append(f"**{title}**　{text}" if title else text)
            out.append("")
            return
        if "callout" in classes:
            ct = node.select_one(".ct")
            if ct:
                out.append(f"> **{inline(ct).strip()}**")
                out.append(">")
            for p in node.find_all("p", recursive=False):
                out.append("> " + inline(p).strip())
                out.append(">")
            if out and out[-1] == ">":
                out.pop()
            out.append("")
            return
        if "tw" in classes:
            table = node.find("table")
            if table:
                table_md(table, out)
            return
        for child in node.children:
            render(child, out)
        return

    if name == "section":
        h2 = node.find("h2", recursive=False)
        if h2:
            head = inline(h2).strip()
            head = re.sub(r"^(\d{2})(?=\S)", r"\1 ", head)
            out.append(f"## {head}")
            out.append("")
        for child in node.children:
            if isinstance(child, Tag) and child.name == "h2":
                continue
            render(child, out)
        return

    if name == "h1":
        out.append("# " + inline(node).strip())
        out.append("")
    elif name == "h2":
        out.append("## " + inline(node).strip())
        out.append("")
    elif name in ("h3", "h4"):
        out.append("#" * (3 if name == "h3" else 4) + " " + inline(node).strip())
        out.append("")
    elif name == "p":
        text = inline(node).strip()
        if text:
            out.append(text)
            out.append("")
    elif name in ("ul", "ol"):
        for i, li in enumerate(node.find_all("li", recursive=False), 1):
            prefix = f"{i}. " if name == "ol" else "- "
            out.append(prefix + inline(li).strip())
        out.append("")
    elif name == "table":
        table_md(node, out)
    elif name == "blockquote":
        for p in node.find_all("p"):
            out.append("> " + inline(p).strip())
        out.append("")
    elif name == "figure":
        cap = node.find("figcaption")
        if cap:
            out.append(f"*{inline(cap).strip()}*")
            out.append("")
    elif name == "footer":
        out.append("---")
        out.append("")
        out.append(f"*{inline(node).strip()}*")
        out.append("")
    elif name == "hr":
        out.append("---")
        out.append("")
    else:
        for child in node.children:
            render(child, out)


def convert(path):
    soup = BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")
    out = []

    header = soup.find("header")
    if header:
        h1 = header.find("h1")
        if h1:
            out.append("# " + inline(h1).strip())
            out.append("")
        deck = header.select_one(".deck")
        if deck:
            out.append(inline(deck).strip())
            out.append("")
        meta = header.select_one(".meta")
        if meta:
            items = [s.get_text(" ", strip=True) for s in meta.find_all("span")]
            out.append("*" + " · ".join(items) + "*")
            out.append("")

    main = soup.find("main") or soup.body
    for child in main.children:
        render(child, out)

    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    target = os.path.splitext(path)[0] + ".md"
    with open(target, "w", encoding="utf-8") as f:
        f.write(text)
    return target


def main():
    args = sys.argv[1:]
    files = args if args else sorted(glob.glob("*/*-research.html"))
    for f in files:
        print("->", convert(f))


if __name__ == "__main__":
    main()
