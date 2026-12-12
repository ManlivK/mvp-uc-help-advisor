"""'My home plan': today's advice, Plan B and the upcoming jobs the customer ticked. Built in memory, never stored."""
import datetime as dt

from fpdf import FPDF

OPTION_NAMES = {"diy": "Do it yourself", "local_person": "Local person", "urban_company": "Urban Company"}
FOOTER = "Independent student prototype. Not affiliated with Urban Company. Does not book or contact anyone."
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def build(r, checklist):
    """The plan as (kind, text) lines; kind is title, meta, h, p, li or small."""
    out = [("title", "My home plan"), ("meta", f"Made on {dt.datetime.now(IST):%d %b %Y} by UC Help Advisor"),
           ("p", f"What I asked: {r['question']}")]
    if r.get("follow_up"):
        out.append(("p", f"Follow-up: {r['follow_up']['question']} - {r['follow_up']['answer']}"))
    if r.get("combined_plan"):
        out.append(("p", f"Plan: {r['combined_plan']}"))
    out.append(("h", "Today's advice"))
    for n in r["needs"]:
        out.append(("h2", f"{n['need']}: {n.get('label', n['recommendation'])}"))
        out.append(("p", n["reason"]))
        for k, v in n["why_not"].items():
            if v and k != n["recommendation"]:
                out.append(("li", f"Why not {OPTION_NAMES[k]}: {v}"))
        for i, s in enumerate(n["next_steps"], 1):
            out.append(("li", f"{i}. {s}"))
        if n.get("diy_steps"):
            out.append(("p", "Simple, safe steps:"))
            out += [("li", f"- {s}") for s in n["diy_steps"]]
        if n.get("local_questions"):
            out.append(("p", "Ask your local person before they start:"))
            out += [("li", f"- {q}") for q in n["local_questions"]]
        if n.get("inspection"):
            out.append(("p", f"{n['inspection']['text']} Official page: {n['inspection']['url']}"))
        if n.get("plan_b"):
            out.append(("p", f"Plan B: {n['plan_b']['text']}"))
            out += [("li", f"- {i}") for i in n["plan_b"]["included"]]
            out.append(("small", f"Official page: {n['plan_b']['url']}"))
        if n.get("uc_facts"):
            out.append(("small", f"Official page: {n['uc_facts']['official_url']} (check the current price there)"))
    out.append(("h", "Coming up for my home"))
    if checklist and checklist.get("items"):
        for it in checklist["items"]:
            rec = OPTION_NAMES.get(it["recommendation"], "")
            out.append(("li", f"- {it['title']}: {rec + ': ' if rec else ''}{it['line']}"))
    elif checklist is not None:
        out.append(("p", "Nothing else to add for the things you ticked: today's advice already covers it."))
    else:
        out.append(("p", "Not added. In the app, tick what you have (AC, water purifier, geyser...) to add recurring jobs."))
    out += [("small", "No prices are included on purpose: check the current price on the official page."), ("small", FOOTER)]
    return out


def to_text(lines):
    out = []
    for kind, t in lines:
        if kind in ("h", "h2"):
            out += ["", f"== {t} ==" if kind == "h" else f"-- {t} --"]
        elif kind == "li":
            out.append(f"  {t}")
        else:
            out.append(t)
    return "\n".join(out)


_SWAP = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-", "\u2026": "...",
         "\u2192": "->", "\u2713": "", "\u2197": "", "\u00a0": " ", "\u2022": "-"}


def _latin(t):
    """The built-in PDF fonts only cover Latin-1; other characters become '?' (the .txt version keeps them)."""
    t = "".join(_SWAP.get(ch, ch) for ch in str(t))
    return t.encode("latin-1", "replace").decode("latin-1")


def to_pdf(lines) -> bytes:
    pdf = FPDF(format="A4")
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, margin=16)
    pdf.add_page()
    styles = {"title": ("B", 18, 9, (0, 0, 0)), "meta": ("", 9, 5, (90, 90, 90)), "h": ("B", 13, 7, (0, 80, 140)),
              "h2": ("B", 11, 6, (0, 0, 0)), "p": ("", 10, 5, (0, 0, 0)), "li": ("", 10, 5, (0, 0, 0)),
              "small": ("", 8, 4, (90, 90, 90))}
    for kind, t in lines:
        style, size, h, color = styles[kind]
        if kind in ("h", "h2"):
            pdf.ln(3 if kind == "h" else 1)
        pdf.set_font("Helvetica", style, size)
        pdf.set_text_color(*color)
        pdf.set_x(pdf.l_margin + (5 if kind == "li" else 0))
        pdf.multi_cell(0, h, _latin(t), align="L", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
