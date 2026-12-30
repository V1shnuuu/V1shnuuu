"""Write docs/content.json, so the website and the README share one set of words: python panels/site.py"""
import json

from panels import BLOCKS, BOARD, CASES, FACTS, INTRO, QUESTIONS
from readme import GITHUB, LINKS, MORE, PROOF
from svgkit import ROOT

NODES = {"fever-oracle": "fever"}  # case key -> name of its model


def links(key):
    titles = {"demo": "Live demo", "video": "Watch the video", "code": "Read the code"}
    return [{"title": titles[name.removeprefix(f"{key}-")], "url": url} for name, url in LINKS.items() if name.startswith(f"{key}-")]


def project(key, item):
    return {**{field: item[field] for field in ("number", "field", "name", "ask", "copy", "note", "chips")}, "links": links(key)}


content = {
    "intro": INTRO,
    "facts": FACTS,
    "cases": {NODES.get(key, key): project(key, item) for key, item in CASES.items()},
    "blocks": [{**project(key, item), "color": item["color"], "commit": item["commit"]} for key, item in BLOCKS.items()],
    "questions": [{**item, "proof": dict(zip(("title", "url"), PROOF[item["key"]]))} for item in QUESTIONS],
    "board": {group: [name for _, name in items] for group, items in BOARD.items()},
    "archive": [{"name": name, "url": f"{GITHUB}/{repo}", "copy": line} for name, repo, line in MORE],
    "contact": [{"title": title, "url": LINKS[key]} for key, title in (("linkedin", "LinkedIn"), ("email", "Email"), ("leetcode", "LeetCode"), ("x", "Twitter / X"))] + [{"title": "GitHub", "url": GITHUB}],
}

if __name__ == "__main__":
    (ROOT / "docs" / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n")
