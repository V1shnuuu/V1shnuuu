"""Write README.md from the panels: python panels/readme.py"""
import re

from panels import BUTTONS, QUESTIONS
from svgkit import ROOT

NARROWER = 'width="94%"'
GITHUB = "https://github.com/V1shnuuu"
SITE = "https://v1shnuuu.github.io/V1shnuuu/"
LINKS = {
    "linkedin": "https://www.linkedin.com/in/thevishnupriyan/", "email": "mailto:vishnupriyan.dev@gmail.com",
    "leetcode": "https://leetcode.com/u/V1shnuuu/", "x": "https://x.com/Vishnu_gleam", "cases": "#user-content-cases", "chain": "#user-content-chain",
    "tuladhara-demo": "https://tuladhara.vercel.app/", "tuladhara-video": "https://youtu.be/zOD0Uz90a98", "tuladhara-code": f"{GITHUB}/Tuladhara",
    "fever-oracle-code": f"{GITHUB}/Fever_Oracle", "credora-code": f"{GITHUB}/Credora",
    "duepilot-demo": "https://duepilot.fly.dev", "duepilot-video": "https://youtu.be/mxuY0GHUWfI", "duepilot-code": f"{GITHUB}/DuePilot",
    "rev-code": f"{GITHUB}/REV", "aegis-code": f"{GITHUB}/AEGIS",
    "evoarena-code": f"{GITHUB}/EvoArena", "circlepact-code": f"{GITHUB}/Orange",
    "ciphernet-demo": "https://cipher-net-eight.vercel.app/", "ciphernet-code": f"{GITHUB}/CipherNet", "praxis-code": f"{GITHUB}/praxis-protocol",
}
PROOF = {
    "credora": ("The rule that compares the amounts", f"{GITHUB}/Credora/blob/95acfad51c47ca1f7a7243869fba09deb2a646fb/lib/settle.ts#L135-L136"),
    "tuladhara": ("The check in the contract", f"{GITHUB}/Tuladhara/blob/0e7c6c645b88d57ce929885556020539b1b5752d/contracts/rate_guard/src/lib.rs#L136-L149"),
    "aegis": ("The withdrawal test", f"{GITHUB}/AEGIS/blob/3af490a6ba1f56f24a7d5a01238c22021b1c428a/packages/contracts/test/integration/CircuitBreaker.t.sol#L45-L100"),
    "sentinel": ("The walk upstream", f"{GITHUB}/Sentinel/blob/0345dc9f1b49ef41cef60761c99b8ddd804d53e5/sentinel/lineage.py#L48-L86"),
}
MORE = [
    ("Sentinel", "Sentinel", "Spots data changes that would quietly break an ML model, then drafts the fix."),
    ("Verbatim", "Verbatim", "Checks every claim in a draft against the sources you give it."),
    ("Dental Appointment", "Dental-Appointment", "Booking app with patient, dentist and admin dashboards."),
]


def label(path):
    return re.search(r'aria-label="([^"]*)"', (ROOT / "assets" / f"{path}.svg").read_text()).group(1)


def picture(path, attributes='width="100%"'):
    return (f'<picture><source media="(max-width: 700px)" srcset="assets/{path}-mobile.svg">'
            f'<img src="assets/{path}.svg" {attributes} alt="{label(path)}"></picture>')


def centered(*parts):
    return '<p align="center">\n' + "\n".join(parts) + "\n</p>"


def linked(target, content):
    return f'<a href="{target}">{content}</a>'


def buttons(*keys):
    return centered(*(linked(LINKS[key], f'<img src="assets/buttons/{key}.svg" alt="{label(f"buttons/{key}")}">') for key in keys))


def keys_for(case):
    return [key for key in BUTTONS if key.startswith(f"{case}-")]


def wide(case):
    keys = keys_for(case)
    return [centered(linked(LINKS[keys[0]], picture(f"cases/{case}"))), buttons(*keys)]


def pair(folder, first, second):
    cards = [linked(LINKS[keys_for(case)[0]], f'<img src="assets/{folder}/{case}.svg" alt="{label(f"{folder}/{case}")}">') for case in (first, second)]
    return [centered(*cards), buttons(*keys_for(first), *keys_for(second))]


def question(item):
    key = item["key"]
    title, link = PROOF[key]
    answers = []
    for word in ("Yes", "No"):
        result = "right" if word == item["truth"] else "wrong"
        answers.append(
            f'<details name="{key}">\n<summary><img src="assets/questions/{word.lower()}.svg" align="middle" alt="I say {word.lower()}"></summary>\n'
            f'<p>{picture(f"questions/{key}-{result}", NARROWER)}</p>\n'
            f'<p>See the evidence: {linked(link, title)}</p>\n</details>')
    summary = picture(f"questions/{key}", 'width="94%" align="middle"')
    return f"<details>\n<summary>{summary}</summary>\n<br>\n\n" + "\n\n".join(answers) + "\n\n</details>"


def readme():
    rows = "\n".join(f"| **[{name}]({GITHUB}/{repo})** | {line} |" for name, repo, line in MORE)
    return "\n\n".join([
        "<!-- Written by panels/readme.py. Edit that file, then run it again. -->",
        centered(linked(SITE, picture("hero"))),
        centered(linked(SITE, picture("office"))),
        centered(picture("about")),
        buttons("linkedin", "email", "leetcode", "cases", "chain"),
        '<a name="cases"></a>',
        centered(picture("cases")),
        *wide("tuladhara"), *wide("fever-oracle"), *pair("cases", "credora", "duepilot"), *pair("cases", "rev", "aegis"),
        "<br>",
        '<a name="chain"></a>',
        centered(picture("chain")),
        *pair("blocks", "evoarena", "circlepact"), *pair("blocks", "ciphernet", "praxis"),
        f"<details>\n<summary><b>Open the archive</b>: three more builds</summary>\n<br>\n\n| Project | What it does |\n| :--- | :--- |\n{rows}\n\n</details>",
        "<br>",
        centered(picture("interrogation")),
        *(question(item) for item in QUESTIONS),
        "<br>",
        centered(picture("city")),
        centered(picture("board")),
        centered(picture("rooftop")),
        buttons("linkedin", "email", "leetcode", "x"),
    ]) + "\n"


if __name__ == "__main__":
    (ROOT / "README.md").write_text(readme())
