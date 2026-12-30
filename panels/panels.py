"""Build every picture in the README except the contribution city: python panels/panels.py"""
import json
from pathlib import Path

from svgkit import AMBER, INK, MUTED, PAPER, PINK, VIOLET, Panel, measure, wrap

ICONS = json.loads((Path(__file__).parent / "icons.json").read_text())
WIDE, NARROW = 846, 440

STROKES = {  # 24 x 24 line icons
    "linkedin": "M5 9v10M5 5v.01M10 19V9M10 13c0-5 9-5.500 9 0v6",
    "play": "M8 5l11 7-11 7z", "code": "M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16",
    "globe": "M12 3a9 9 0 100 18 9 9 0 000-18M3 12h18M12 3c5 5 5 13 0 18M12 3c-5 5-5 13 0 18",
    "chain": "M10 14a4 4 0 006 0l3-3a4 4 0 00-6-6l-1 1M14 10a4 4 0 00-6 0l-3 3a4 4 0 006 6l1-1",
    "folder": "M3 6h6l2 2h10v11H3z", "mail": "M3 6h18v12H3zM3 7l9 7 9-7",
}


def fade(panel, key, x, width, height, stops, y=0, vertical=False):
    panel.gradient(key, stops, 0, 0, 0 if vertical else 1, 1 if vertical else 0)
    panel.add(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="url(#{key})"/>')


def hero(narrow):
    label = "VISHNU in violet neon over a wet Chennai street at night. A mime in a trench coat and fedora waits under an umbrella. He never speaks. The evidence does."
    width = NARROW if narrow else WIDE
    picture = round(width * 0.62)
    panel = Panel(width, picture + 112 if narrow else picture, label)
    panel.image("hero", 0, 0, width, picture, quality=84)
    panel.style("@keyframes neon{0%,3%,6%,100%{opacity:0}1%,2%,4.500%,5.200%{opacity:1}}.off{animation:neon 9s 1.500s linear infinite;opacity:0}")
    panel.image("hero_dark", 0, 0, width, picture, quality=72, extra='class="off"')
    panel.style("@keyframes storm{0%,88%,90%,92%,100%{opacity:0}89%{opacity:.30}91%{opacity:.16}}.storm{animation:storm 13s linear infinite;opacity:0}")
    panel.add(f'<rect class="storm" width="{width}" height="{picture}" fill="#cdb8ff"/>')
    panel.rain(50 if narrow else 90, height=picture)
    if narrow:
        fade(panel, "floor", 0, width, 80, [(0, INK, 0), (1, INK, 1)], picture - 79, True)
        panel.text(24, picture + 26, "He never speaks.", 30, "deco")
        panel.text(24, picture + 60, "The evidence does.", 30, "deco", VIOLET)
        panel.text(24, picture + 90, "AI and blockchain builder. Co-founder, Verix AI.", 15, "body", MUTED)
    else:
        fade(panel, "floor", 0, width, 230, [(0, INK, 0), (1, INK, .88)], picture - 230, True)
        panel.text(38, picture - 92, "He never speaks.", 32, "deco")
        panel.text(38, picture - 55, "The evidence does.", 32, "deco", "#d3a4ff")
        panel.text(38, picture - 27, "AI and blockchain builder. Co-founder, Verix AI.", 14.5, "body", "#d5c8ee")
    return panel


def office(narrow):
    """The door to the website. The whole panel is a link."""
    title, line = "Step inside the office", "It's a real 3D room. Look around, open a case and play with the evidence."
    width, height = (NARROW, 420) if narrow else (WIDE, 400)
    panel = Panel(width, height, f"{title}. {line} Opens the interactive website.")
    if narrow:
        panel.image("office", 0, 0, 440, 262, (0.5, 0.6), 1.25)
        fade(panel, "floor", 0, 440, 90, [(0, INK, 0), (1, INK, 1)], 173, True)
        x, y = 24, 290
        panel.text(x, y, title, 31, "deco")
        y = panel.paragraph(x, y + 28, line, 15.5, 392, fill="#d5c8ee", leading=1.4)
    else:
        panel.image("office", 0, 0, 846, 400, quality=84)
        fade(panel, "floor", 0, 846, 210, [(0, INK, 0), (.75, INK, .92), (1, INK, .96)], 190, True)
        x, y = 38, 326
        panel.text(x, y, title, 40, "deco")
        panel.text(x, y + 32, line, 15.5, "body", "#d9cdf0")
    wide = 172
    left, top = (x, y - 4) if narrow else (width - 38 - wide, 316)
    panel.style(f"@keyframes glint{{0%,55%{{transform:translateX(-60px)}}100%{{transform:translateX({wide + 40}px)}}}}.glint{{animation:glint 3.600s ease-in-out infinite}}")
    panel.gradient("shine", [(0, "#fff", 0), (.5, "#fff", .45), (1, "#fff", 0)])
    panel.add(f'<svg x="{left}" y="{top}" width="{wide}" height="46"><rect width="{wide}" height="46" rx="11" fill="#7c3aed"/><path class="glint" d="M18 0h26L26 46H0z" fill="url(#shine)"/><rect x=".75" y=".75" width="{wide - 1.5}" height="44.500" rx="10.500" fill="none" stroke="#b388ff" stroke-width="1.500"/></svg>')
    panel.text(left + wide / 2, top + 29, "Enter the office", 16, "bold", PAPER, "middle")
    return panel


FACTS = [
    ("Verix AI", "Co-founder"),
    ("iCon Studio, Egypt", "AR/VR and full-stack, Sep to Oct 2026"),
    ("Revature, Chennai", "UI/UX, May to Jun 2025"),
    ("Chennai Institute of Technology", "B.E. Computer Science, AI Center of Excellence, 2028"),
    ("LeetCode", "500+ problems solved"),
]
INTRO = "I build AI and blockchain tools that check a claim before anyone acts on it. Away from the keyboard I direct mime, where every idea has to be clear without a word."


def about(narrow):
    label = f"Hi, I'm Vishnu. {INTRO} " + " ".join(f"{a}: {b}." for a, b in FACTS) + " Open to software engineering and applied AI internships."
    if narrow:
        panel = Panel(NARROW, 838, label)
        panel.image("portrait", 0, 0, 440, 372, (0.5, 0.42))
        fade(panel, "floor", 0, 440, 130, [(0, INK, 0), (1, INK, 1)], 243, True)
        x, y, limit, title, copy = 24, 392, 392, 36, 16.5
    else:
        panel = Panel(WIDE, 476, label)
        panel.image("portrait", 0, 0, 372, 476, (0.5, 0.5))
        fade(panel, "side", 232, 142, 476, [(0, INK, 0), (1, INK, 1)])
        x, y, limit, title, copy = 398, 66, 412, 38, 15
    panel.text(x, y, "Hi, I'm Vishnu.", title, "deco")
    y = panel.paragraph(x, y + 34, INTRO, copy, limit, fill="#cfc2e8") + 8
    for head, detail in FACTS:
        panel.add(f'<path d="M{x} {y - 8}h{limit}" stroke="#c084fc" stroke-opacity=".2"/>')
        panel.text(x, y + 14, head, 15.5 if narrow else 14.5, "bold")
        panel.text(x, y + 33, detail, 14.5 if narrow else 13, "body", MUTED)
        y += 51
    panel.style("@keyframes blink{50%{opacity:.25}}.live{animation:blink 2s ease-in-out infinite}")
    panel.add(f'<circle class="live" cx="{x + 5}" cy="{y + 9}" r="4.500" fill="{AMBER}"/>')
    panel.text(x + 18, y + 14, "Open to software engineering and AI internships", 14.5 if narrow else 14, "bold", AMBER)
    return panel


def strip(title, line, narrow):
    """Section heading with light sweeping through a blind."""
    width, height = (NARROW, 118) if narrow else (WIDE, 132)
    panel = Panel(width, height, f"{title}. {line}")
    panel.gradient("wall", [(0, "#12081f", 1), (1, "#2c1354", 1)])
    panel.add(f'<rect width="{width}" height="{height}" fill="url(#wall)"/>')
    slats = "".join(f"M0 {y}h260l-46 9H-46z" for y in range(-10, height + 20, 21))
    panel.gradient("beam", [(0, AMBER, 0), (.5, "#ff9ad0", .30), (1, VIOLET, 0)])
    panel.style(f"@keyframes sweep{{0%{{transform:translateX(-320px)}}100%{{transform:translateX({width + 80}px)}}}}.sweep{{animation:sweep 9s -4s ease-in-out infinite alternate}}")
    panel.add(f'<g class="sweep"><path d="{slats}" fill="url(#beam)"/></g>')
    panel.text(24 if narrow else 38, 62 if narrow else 68, title, 32 if narrow else 40, "deco")
    panel.text(24 if narrow else 38, 90 if narrow else 98, line, 15, "body", "#cfc2e8")
    return panel


CASES = {
    "tuladhara": dict(art="scales", number="Case 01", field="Remittance", name="Tuladhara", ask="Is this a fair rate?",
        copy="Sends USDC on Stellar to family in Thailand. The sender sets the worst rate they will accept, and the contract refuses anything below it.",
        note="Runs on testnet. The baht payout is simulated.", chips=["React", "TypeScript", "Rust", "Soroban"], wide=True),
    "fever-oracle": dict(art="oracle", number="Case 02", field="Public health", name="Fever Oracle", ask="Where does it spread next?",
        copy="A team prototype that brings outbreak signals and patient risk scores into one dashboard.",
        note="Top 15, Micro Labs Fever Hackathon", chips=["Python", "Flask", "Kafka", "React"], wide=True),
    "credora": dict(art="padlock", number="Case 03", field="Finance", name="Credora", ask="Did they really pay?",
        copy="Checks what a buyer says about an overdue invoice against the bank statement, then drafts the reply.",
        note="Prototype, fictional data", chips=["TypeScript", "Next.js", "Claude"]),
    "duepilot": dict(art="invoices", number="Case 04", field="Finance", name="DuePilot", ask="Who do you chase first?",
        copy="Ranks unpaid invoices by payment history, says why, and cancels reminders once a bill is paid.",
        note="Sandbox, simulated payments", chips=["TypeScript", "Node.js", "SQLite"]),
    "rev": dict(art="heart", number="Case 05", field="Emergency care", name="REV", ask="What if there's no signal?",
        copy="A CPR coach whose core works offline. I extended yogesh4216's original app with AI triage and more.",
        note="Prototype. Always call for help first", chips=["Flutter", "Dart", "Edge AI"]),
    "aegis": dict(art="dominoes", number="Case 06", field="DeFi", name="AEGIS", ask="Who falls next?",
        copy="Maps how one crash spreads between DeFi protocols, then slows forced selling. Withdrawals stay open.",
        note="Tested against mock protocols", chips=["Solidity", "TypeScript"]),
}


BLOCKS = {
    "evoarena": dict(art="block_bnb", number="Block 01", field="BNB Chain", name="EvoArena", ask="Can an agent run a market?", color="#ffb45e", commit="abb79010dfa8",
        copy="AI agents compete to tune a token exchange. The contracts cap every change they can make and slash bad behaviour.",
        note="Team project", chips=["Solidity", "Next.js", "Node.js"]),
    "circlepact": dict(art="block_stellar", number="Block 02", field="Stellar", name="CirclePact", ask="Can friends save without a banker?", color="#86d4ff", commit="ec8f69197995",
        copy="A savings circle run by a contract. Everyone pays in each round, and the pot goes to one member at a time.",
        note="Testnet prototype", chips=["Rust", "Soroban", "Next.js"]),
    "ciphernet": dict(art="block_midnight", number="Block 03", field="Midnight", name="CipherNet", ask="Can you prove it without showing it?", color="#ff9dc9", commit="9e6bea3a429e",
        copy="Checks that a credential is valid with a zero-knowledge proof, so nobody sees what is written on it.",
        note="Prototype. The demo is simulated", chips=["Compact", "TypeScript", "Next.js"]),
    "praxis": dict(art="block_polygon", number="Block 04", field="Polygon", name="Praxis Protocol", ask="Who answers for an AI agent?", color="#c9a2ff", commit="dfd8ebd23c95",
        copy="An agent posts a bond and records a hash of each decision. Break its own policy and it can lose the bond.",
        note="Prototype, not deployed yet", chips=["Solidity", "Python"]),
}


def chain(narrow):
    title, line = "The chain of evidence", "Four builds on four blockchains. Each block carries a real commit from its repo and points back to the one before it."
    label = f"{title}. {line}"
    if narrow:
        panel = Panel(NARROW, 420, label)
        panel.image("chain", 0, 0, 440, 270, (0.72, 1.0), 1.12)
        fade(panel, "floor", 0, 440, 90, [(0, INK, 0), (1, INK, 1)], 181, True)
        panel.text(24, 304, title, 31, "deco")
        panel.paragraph(24, 334, line, 16, 392, fill="#d5c8ee")
        return panel
    panel = Panel(WIDE, 457, label)
    panel.image("chain", 0, 0, 846, 457, quality=84)
    fade(panel, "sky", 0, 846, 220, [(0, INK, .72), (1, INK, 0)], 0, True)
    panel.text(38, 74, title, 46, "deco")
    panel.paragraph(38, 108, line, 16, 480, fill="#d9cdf0")
    route = "M733 338L515 306L357 284L234 268"
    panel.style(f"@keyframes run{{0%{{offset-distance:0%;opacity:0}}8%,92%{{opacity:1}}100%{{offset-distance:100%;opacity:0}}}}.spark{{offset-path:path('{route}');animation:run 5s ease-in-out infinite;opacity:0}}")
    panel.defs.append('<radialGradient id="spark"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#ffd9f0" stop-opacity=".8"/><stop offset="1" stop-color="#ff7ab8" stop-opacity="0"/></radialGradient>')
    for delay in (0, 1.7, 3.4):
        panel.add(f'<circle class="spark" style="animation-delay:{delay}s" r="15" fill="url(#spark)"/>')
    return panel


def block(case, previous):
    width, picture = 414, 250
    panel = Panel(width, 508, f"{case_label(case)} Commit {case['commit']}, previous block {previous}.")
    panel.image(case["art"], 0, 0, width, picture, (0.5, 0.5))
    fade(panel, "floor", 0, width, 80, [(0, INK, 0), (1, INK, 1)], picture - 79, True)
    x, color = 24, case["color"]
    panel.text(x, 262, f"{case['number']}  /  {case['field']}", 13.5, "type", color)
    panel.text(x, 301, case["name"], 33, "deco")
    panel.text(x, 328, case["ask"], 17, "bold", color)
    y = panel.paragraph(x, 354, case["copy"], 14.2, 366, fill="#d9cdf0", leading=1.42) + 6
    note(panel, x, y, case["note"], 12.8)
    panel.chips(x, y + 13, case["chips"], 366)
    panel.style("@keyframes blink{50%{opacity:.3}}.live{animation:blink 2.400s ease-in-out infinite}")
    panel.add(f'<rect y="474" width="{width}" height="34" fill="{color}" fill-opacity=".10"/><path d="M0 474h{width}" stroke="{color}" stroke-opacity=".45"/><circle class="live" cx="{x + 4}" cy="491" r="3.500" fill="{color}"/>')
    panel.text(x + 16, 496, f"commit {case['commit']}", 12.5, "type", "#e6d8ff")
    panel.text(width - x, 496, f"prev {previous}", 12.5, "type", MUTED, "end")
    return panel


def case_label(case):
    return f"{case['number']}, {case['field']}. {case['name']}. {case['ask']} {case['copy']} {case['note']}. Built with {', '.join(case['chips'])}."


def dust(panel, x, y, width, height, count=16):
    """Specks drifting through the lamp light."""
    import random
    rng = random.Random(panel.label)
    panel.style("@keyframes drift{0%{opacity:0;transform:translate(0,14px)}40%{opacity:.75}100%{opacity:0;transform:translate(16px,-34px)}}.dust{animation:drift 7s linear infinite;opacity:0}")
    for _ in range(count):
        panel.add(f'<circle class="dust" style="animation-delay:-{rng.uniform(0, 7):.1f}s" cx="{rng.uniform(x, x + width):.0f}" cy="{rng.uniform(y, y + height):.0f}" r="{rng.uniform(.7, 1.7):.1f}" fill="#ffd9a8"/>')


def note(panel, x, y, text, size, color=AMBER):
    panel.add(f'<path d="M{x + 1.5} {y - size}v{size * 1.35}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
    panel.text(x + 13, y, text, size, "bold", color)


def wide_case(case, narrow):
    if narrow:
        return small_case(case, NARROW, 1.0)
    panel = Panel(WIDE, 452, case_label(case))
    panel.image(case["art"], 200, 0, 646, 452, quality=84)
    fade(panel, "side", 200, 330, 452, [(0, INK, 1), (.25, INK, .93), (1, INK, 0)])
    dust(panel, 420, 60, 380, 300)
    panel.text(38, 62, f"{case['number']}  /  {case['field']}", 15, "type", PINK)
    panel.text(38, 116, case["name"], 46, "deco")
    panel.text(38, 152, case["ask"], 20, "bold", "#d3a4ff")
    y = panel.paragraph(38, 188, case["copy"], 15, 300, fill="#d9cdf0") + 14
    note(panel, 38, y, case["note"], 13.5)
    panel.chips(38, y + 24, case["chips"], 330)
    return panel


def small_case(case, width=414, scale=0.93):
    picture = round(width * 0.62)
    panel = Panel(width, picture + round(222 * scale) + 12, case_label(case))
    panel.image(case["art"], 0, 0, width, picture, (0.5, 0.2), quality=80)
    fade(panel, "floor", 0, width, 90, [(0, INK, 0), (1, INK, 1)], picture - 89, True)
    dust(panel, 60, 30, width - 120, picture - 60, 10)
    x, y, limit = 24, picture + 2, width - 48
    panel.text(x, y, f"{case['number']}  /  {case['field']}", 14 * scale, "type", PINK)
    panel.text(x, y + 42 * scale, case["name"], 36 * scale, "deco")
    panel.text(x, y + 70 * scale, case["ask"], 18 * scale, "bold", "#d3a4ff")
    y = panel.paragraph(x, y + 98 * scale, case["copy"], 15 * scale, limit, fill="#d9cdf0", leading=1.45) + 8
    note(panel, x, y, case["note"], 13.5 * scale)
    panel.chips(x, y + 15 * scale, case["chips"], limit, 12)
    return panel


def button(label, icon, over=None):
    """Clickable key. `over` is the small line above the label."""
    text = max(measure(label, "bold", 15), measure(over, "body", 11) if over else 0)
    width, height = round(text + 66), 48
    panel = Panel(width, height, f"{over} {label}" if over else label, radius=10)
    panel.gradient("key", [(0, "#2a1450", 1), (1, "#140a26", 1)], 0, 0, 0, 1)
    panel.gradient("shine", [(0, "#fff", 0), (.5, "#e3c8ff", .30), (1, "#fff", 0)])
    panel.add(f'<rect width="{width}" height="{height}" fill="url(#key)"/>')
    panel.style(f"@keyframes shine{{0%,62%{{transform:translateX(-70px)}}100%{{transform:translateX({width + 30}px)}}}}.shine{{animation:shine 6s ease-in-out infinite}}")
    panel.add(f'<path class="shine" d="M20 0h26L26 {height}H0z" fill="url(#shine)"/>')
    if icon in ICONS:
        panel.add(f'<path transform="translate(15 15) scale(.75)" d="{ICONS[icon]}" fill="{VIOLET}"/>')
    else:
        panel.add(f'<path transform="translate(14 14) scale(.83)" d="{STROKES[icon]}" fill="none" stroke="{VIOLET}" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/>')
    if over:
        panel.text(46, 19, over, 11, "body", MUTED)
        panel.text(46, 36, label, 15, "bold")
    else:
        panel.text(46, 29.5, label, 15, "bold")
    return panel


QUESTIONS = [
    dict(key="credora", project="Credora", ask="The buyer's bank reference is real, but the amount is lower than they said. Is the claim proven?", truth="No",
         why="A real reference is not enough. If the bank shows a different amount from the one the buyer gave, Credora marks the claim contradicted."),
    dict(key="tuladhara", project="Tuladhara", ask="An offer is a fraction worse than your limit. Can the payment still go through?", truth="No",
         why="There is no rounding up and no override. Past your limit, the contract returns SpreadExceeded and the payment stops."),
    dict(key="aegis", project="AEGIS", ask="Markets hit the highest stress level. Can you still take your money out?", truth="Yes",
         why="AEGIS may slow new borrowing, but never withdrawals. One test runs through all four stress levels and checks that people can still get out."),
    dict(key="sentinel", project="Sentinel", ask="A column was renamed three steps upstream. Can you tell that your model is affected?", truth="Yes",
         why="Sentinel walks the data lineage up to three hops from the model, compares each table with its saved schema, and names the path to the break."),
]


def interrogation(narrow):
    title, line = "You be the detective.", "Four cases from my own code. Pick yes or no, then check your answer against the evidence."
    label = f"{title} {line}"
    if narrow:
        panel = Panel(NARROW, 396, label)
        panel.image("interrogation", 0, 0, 440, 268, (0.92, 0.5))
        fade(panel, "floor", 0, 440, 110, [(0, INK, 0), (1, INK, 1)], 159, True)
        panel.text(24, 296, title, 32, "deco")
        panel.paragraph(24, 326, line, 16, 392, fill="#d5c8ee")
    else:
        panel = Panel(WIDE, 440, label)
        panel.image("interrogation", 0, 0, 846, 440, quality=84)
        fade(panel, "side", 0, 470, 440, [(0, INK, .82), (1, INK, 0)])
        for i, words in enumerate(("You be", "the detective.")):
            panel.text(38, 190 + i * 50, words, 46, "deco")
        panel.paragraph(38, 276, line, 16, 330, fill="#d9cdf0")
    panel.style("@keyframes lamp{0%,41%,43%,46%,100%{opacity:0}42%,44.500%{opacity:.5}}.lamp{animation:lamp 8s linear infinite;opacity:0}")
    panel.add(f'<rect class="lamp" width="{panel.width}" height="{panel.height}" fill="{INK}"/>')
    return panel


def question(index, item, narrow):
    width, size = (400, 16.5) if narrow else (786, 17)
    lines = wrap(item["ask"], "bold", size, width - 86)
    height = 54 + len(lines) * 24
    panel = Panel(width, height, f"Question {index}, {item['project']}. {item['ask']}", radius=12)
    panel.gradient("slab", [(0, "#241044", 1), (1, "#10081e", 1)])
    panel.add(f'<rect width="{width}" height="{height}" fill="url(#slab)"/>')
    panel.text(30, height / 2 + 13, str(index), 36, "deco", PINK, "middle")
    panel.text(60, 29, item["project"], 13.5, "type", VIOLET)
    for i, words in enumerate(lines):
        panel.text(60, 53 + i * 24, words, size, "bold")
    return panel


def choice(word):
    panel = Panel(112, 42, f"I say {word.lower()}", radius=21)
    panel.add(f'<rect width="112" height="42" fill="#2a1450"/>')
    panel.text(56, 27, f"I say {word.lower()}", 15, "bold", "#e9d8ff", "middle")
    return panel


def verdict(item, right, narrow):
    stamp, color = ("CASE SOLVED", "#7ef0c0") if right else ("LOOK AGAIN", "#ff6f86")
    answer = f"{'Correct' if right else 'Not quite'}. The answer is {item['truth'].lower()}."
    width = 400 if narrow else 786
    limit = width - 48 if narrow else 510
    lines = wrap(item["why"], "body", 15.5, limit)
    height = (150 if narrow else 76) + len(lines) * 24
    panel = Panel(width, height, f"{stamp.capitalize()}. {answer} {item['why']}", radius=12)
    panel.gradient("slab", [(0, "#170b2b", 1), (1, "#0d0619", 1)])
    panel.add(f'<rect width="{width}" height="{height}" fill="url(#slab)"/>')
    panel.style("@keyframes stamp{0%{opacity:0;transform:scale(2.200)}60%{opacity:1;transform:scale(.94)}100%{opacity:1;transform:scale(1)}}.stamp{animation:stamp .5s .25s cubic-bezier(.2,.8,.3,1) both}")
    cx, cy = (112, 46) if narrow else (width - 122, height / 2)
    wide = measure(stamp, "type", 22) + 30
    panel.add(f'<g transform="translate({cx} {cy}) rotate(-7)"><g class="stamp"><rect x="{-wide / 2:.1f}" y="-22" width="{wide:.1f}" height="44" rx="5" fill="none" stroke="{color}" stroke-width="3"/>')
    panel.text(0, 8, stamp, 22, "type", color, "middle")
    panel.add("</g></g>")
    top = 112 if narrow else 42
    panel.text(24, top, answer, 19, "bold")
    for i, words in enumerate(lines):
        panel.text(24, top + 29 + i * 24, words, 15.5, "body", "#d5c8ee")
    return panel


BOARD = {
    "AI": [("python", "Python"), ("pytorch", "PyTorch")],
    "Interface": [("nextdotjs", "Next.js"), ("react", "React"), ("typescript", "TypeScript"), ("tailwindcss", "Tailwind"), ("figma", "Figma")],
    "Blockchain": [("solidity", "Solidity"), ("rust", "Rust"), ("ethereum", "Ethereum"), ("bnbchain", "BNB Chain"), ("stellar", "Stellar"), ("ethers", "Ethers.js"), ("wagmi", "wagmi")],
    "Backend": [("nodedotjs", "Node.js"), ("fastapi", "FastAPI"), ("postgresql", "PostgreSQL"), ("mongodb", "MongoDB")],
    "Tools": [("git", "Git"), ("github", "GitHub"), ("vercel", "Vercel"), ("netlify", "Netlify")],
}


def string(panel, points, sag):
    """Red thread between pins with a spark running along it."""
    path = f"M{points[0][0]} {points[0][1]}"
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        path += f"Q{(ax + bx) / 2:.0f} {(ay + by) / 2 + sag:.0f} {bx} {by}"
    panel.add(f'<path d="{path}" transform="translate(2 5)" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="2.500"/><path d="{path}" fill="none" stroke="#e0204e" stroke-width="2.200"/>')
    panel.add(f'<path class="trace" d="{path}" fill="none" stroke="#ffd0dc" stroke-width="2.600" stroke-linecap="round" stroke-dasharray="36 564"/>')


def board(narrow):
    label = "The evidence board. " + " ".join(f"{group}: {', '.join(n for _, n in items)}." for group, items in BOARD.items())
    if narrow:
        panel = Panel(NARROW, 900, label)
        panel.image("corkboard", 0, 0, 440, 900, (0.5, 0.5), 1.12)
        places = {"AI": (40, 112, -3), "Interface": (232, 128, 2.5), "Blockchain": (40, 306, 2), "Backend": (232, 398, -2.5), "Tools": (40, 640, -2)}
    else:
        panel = Panel(WIDE, 560, label)
        panel.image("corkboard", 0, 0, 846, 560, quality=78)
        places = {"AI": (64, 126, -4), "Interface": (252, 92, 2.5), "Blockchain": (442, 116, -2), "Backend": (630, 82, 3), "Tools": (92, 316, 3)}
    if narrow:
        panel.text(220, 72, "The evidence board", 30, "deco", anchor="middle")
    else:
        panel.text(286, 456, "The evidence board", 40, "deco")
        panel.text(288, 488, "What I reach for, and how it connects.", 15.5, "body", "#eadcff")
    panel.style("@keyframes trace{to{stroke-dashoffset:-600}}.trace{animation:trace 7s linear infinite}")
    pins = {group: (x + 84, y + 4) for group, (x, y, _) in places.items()}
    across = ["AI", "Interface", "Blockchain", "Backend"]
    if narrow:
        string(panel, [pins["AI"], pins["Blockchain"], pins["Tools"]], 0)
        string(panel, [pins["Interface"], pins["Backend"]], 0)
    else:
        string(panel, [pins["AI"], pins["Tools"]], 0)
    for group, (x, y, tilt) in places.items():
        items = BOARD[group]
        width, height = 168, 60 + len(items) * 30
        panel.add(f'<g transform="rotate({tilt} {x + 84} {y})"><rect x="{x + 5}" y="{y + 8}" width="{width}" height="{height}" fill="#000" opacity=".42"/><rect x="{x}" y="{y}" width="{width}" height="{height}" fill="#eee2cf"/><rect x="{x}" y="{y}" width="{width}" height="{height}" fill="#7a3cc8" opacity=".10"/>')
        panel.text(x + 16, y + 42, group, 18, "type", "#9b1540")
        for i, (icon, name) in enumerate(items):
            top = y + 57 + i * 30
            panel.add(f'<path transform="translate({x + 16} {top}) scale(.75)" d="{ICONS[icon]}" fill="#2b1050"/>')
            panel.text(x + 44, top + 14, name, 15, "bold", "#22103d")
        panel.add("</g>")
    if narrow:
        string(panel, [pins["AI"], pins["Interface"]], 12)
    else:
        string(panel, [pins[group] for group in across], 9)
    for x, y in pins.values():
        panel.add(f'<circle cx="{x + 2}" cy="{y + 4}" r="8" fill="#000" opacity=".4"/><circle cx="{x}" cy="{y}" r="8" fill="#c4163f"/><circle cx="{x - 2.5}" cy="{y - 2.5}" r="2.500" fill="#ffc2d0"/>')
    return panel


def rooftop(narrow):
    label = "Case closed. Got a harder one? The detective stands on a rooftop at night, facing the Chennai skyline, a floodlit temple tower, the lighthouse and a full moon."
    width = NARROW if narrow else WIDE
    picture = round(width * 0.56) if not narrow else 300
    panel = Panel(width, picture + 104 if narrow else picture, label)
    if narrow:
        panel.image("rooftop", 0, 0, width, picture, (0.72, 0.5))
    else:
        panel.image("rooftop", 0, 0, width, picture, quality=84)
        fade(panel, "sky", 0, 520, picture, [(0, INK, .45), (1, INK, 0)])
    # the lighthouse sits at the same spot in the render
    lamp = ((0.550 if narrow else 0.5806) * width, 0.399 * picture)
    panel.gradient("ray", [(0, "#ffe3b0", .55), (1, "#ffe3b0", 0)])
    panel.style("@keyframes turn{0%{transform:rotate(-24deg) scaleX(1)}50%{transform:rotate(10deg) scaleX(.18)}100%{transform:rotate(24deg) scaleX(-1)}}.ray{animation:turn 6s ease-in-out infinite alternate}")
    panel.add(f'<g transform="translate({lamp[0]:.0f} {lamp[1]:.0f})"><path class="ray" d="M0 0L430 -34V34z" fill="url(#ray)"/></g>')
    panel.rain(46 if narrow else 80, height=picture, opacity=.26)
    if narrow:
        fade(panel, "floor", 0, width, 90, [(0, INK, 0), (1, INK, 1)], picture - 89, True)
        panel.text(24, picture + 22, "Case closed.", 32, "deco")
        panel.text(24, picture + 57, "Got a harder one?", 32, "deco", VIOLET)
        panel.text(24, picture + 85, "I'm open to internships and collaborations.", 15.5, "body", MUTED)
    else:
        panel.text(38, 82, "Case closed.", 42, "deco")
        panel.text(38, 130, "Got a harder one?", 42, "deco", "#d3a4ff")
        panel.text(38, 162, "I'm open to internships and collaborations.", 15.5, "body", "#d9cdf0")
    return panel


def both(path, builder, *args):
    builder(*args, False).save(f"{path}.svg")
    builder(*args, True).save(f"{path}-mobile.svg")


BUTTONS = {
    "linkedin": ("LinkedIn", "linkedin"), "email": ("Email", "mail"), "leetcode": ("LeetCode", "leetcode"), "x": ("Twitter / X", "x"), "cases": ("Case files", "folder"), "chain": ("Blockchain", "chain"),
    "tuladhara-demo": ("Live demo", "globe", "Tuladhara"), "tuladhara-video": ("Video", "play", "Tuladhara"), "tuladhara-code": ("Code", "code", "Tuladhara"),
    "fever-oracle-code": ("Code", "code", "Fever Oracle"), "credora-code": ("Code", "code", "Credora"),
    "duepilot-demo": ("Live demo", "globe", "DuePilot"), "duepilot-video": ("Video", "play", "DuePilot"), "duepilot-code": ("Code", "code", "DuePilot"),
    "rev-code": ("Code", "code", "REV"), "aegis-code": ("Code", "code", "AEGIS"),
    "evoarena-code": ("Code", "code", "EvoArena"), "circlepact-code": ("Code", "code", "CirclePact"),
    "ciphernet-demo": ("Live demo", "globe", "CipherNet"), "ciphernet-code": ("Code", "code", "CipherNet"), "praxis-code": ("Code", "code", "Praxis"),
}


if __name__ == "__main__":
    both("hero", hero)
    both("office", office)
    both("about", about)
    both("cases", strip, "The case files", "Six projects, each one built around a question.")
    for key, item in CASES.items():
        if item.get("wide"):
            both(f"cases/{key}", wide_case, item)
        else:
            small_case(item).save(f"cases/{key}.svg")
    both("chain", chain)
    previous = "genesis"
    for key, item in BLOCKS.items():
        block(item, previous).save(f"blocks/{key}.svg")
        previous = item["commit"]
    both("interrogation", interrogation)
    for number, item in enumerate(QUESTIONS, 1):
        both(f"questions/{item['key']}", question, number, item)
        both(f"questions/{item['key']}-right", verdict, item, True)
        both(f"questions/{item['key']}-wrong", verdict, item, False)
    for word in ("Yes", "No"):
        choice(word).save(f"questions/{word.lower()}.svg")
    both("board", board)
    both("rooftop", rooftop)
    for key, parts in BUTTONS.items():
        button(*parts).save(f"buttons/{key}.svg")
