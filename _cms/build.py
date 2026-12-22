"""Rebuild the editable parts of index.html from content/site.yml.

Paul edits content/site.yml through Pages CMS (https://app.pagescms.org).
A GitHub Action runs this script after each save and commits index.html.
Only the text between <!--edit:NAME--> and <!--/edit:NAME--> markers is
replaced; everything else in index.html is left alone.

Run locally: uv run --no-project --with pyyaml python _cms/build.py
"""
import html
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
DATA = ROOT / "content" / "site.yml"


def esc(text):
    return html.escape(str(text or "").strip(), quote=False)


def needs(note):
    return f'<span class="needs">NEEDS CLIENT: {esc(note)}</span>'


def paragraphs(text, indent="      "):
    parts = [p.strip() for p in re.split(r"\n\s*\n", str(text or "")) if p.strip()]
    return "\n".join(f"{indent}<p>{esc(' '.join(p.split()))}</p>" for p in parts)


def render(c):
    out = {}
    out["hero_intro"] = f'<p class="lead">{esc(c["hero_intro"])}</p>'
    for key in ("who_kids", "who_adults", "who_experienced"):
        out[key] = f"<p>{esc(c[key])}</p>"
    out["lesson_length"] = esc(c["lesson_length"]) if c.get("lesson_length") else needs("how long is a lesson?")
    out["price"] = esc(c["price"]) if c.get("price") else needs("Paul's price, or his choice to leave it off the site.")
    out["about"] = "\n" + paragraphs(c["about"]) + "\n      "
    out["studio"] = "\n" + paragraphs(c["studio"]) + "\n      "
    out["book_intro"] = f"<p>{esc(c['book_intro'])}</p>"
    faq = []
    for item in c.get("faq") or []:
        q = esc(item.get("question"))
        if not q:
            continue
        a = paragraphs(item.get("answer"), indent="      ").strip()
        note = str(item.get("note_for_paul") or "").strip()
        if note:
            tail = " " + needs(note)
            a = a[:-4] + tail + "</p>" if a else f"<p>{needs(note)}</p>"
        elif not a:
            a = f"<p>{needs('Paul to answer this question.')}</p>"
        faq.append(f"    <details>\n      <summary>{q}</summary>\n      {a}\n    </details>")
    out["faq"] = "\n" + "\n\n".join(faq) + "\n    "
    return out


def main():
    content = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    page = PAGE.read_text(encoding="utf-8")
    for name, value in render(content).items():
        pattern = re.compile(rf"(<!--edit:{name}-->).*?(<!--/edit:{name}-->)", re.S)
        if len(pattern.findall(page)) != 1:
            sys.exit(f"marker edit:{name} missing or repeated in index.html")
        page = pattern.sub(lambda m: m.group(1) + value + m.group(2), page)
    PAGE.write_text(page, encoding="utf-8", newline="\n")
    print("index.html rebuilt from content/site.yml")


if __name__ == "__main__":
    main()
