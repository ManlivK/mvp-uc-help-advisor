"""Advisor page."""
import datetime as dt
import html

import streamlit as st

from advisor import budget, home_plan, stats
from advisor.agent import OPTION_NAMES, AdvisorError, advise, upcoming_checklist
from ui_common import badge

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
EXAMPLES = {
    "Leaking tap": "Bathroom tap leaking",
    "Put up a shelf": "Need a shelf put up on my bedroom wall",
    "AC not cooling": "AC not cooling",
    "Sink blocked (Hinglish)": "kitchen sink ka pani nahi ja raha",
}
PREVIEWS = [
    ("After a completed booking", "Your cleaning is done. Something else at home needs fixing? Ask before you call anyone."),
    ("Before summer", "Summer is coming. AC acting up? Ask whether it's a DIY filter clean or a service visit."),
    ("Before festivals", "Planning a festival clean? Ask whether to do it yourself, call your local help, or book a deep clean."),
]
ss = st.session_state
for k, v in {"need": "", "asked": 0, "result": None, "pending_fu": None, "checklist": None, "feedback": None,
             "error": None, "ctx": {}}.items():
    ss.setdefault(k, v)


def esc(s):
    return html.escape(str(s or ""))


# ---------- How it works + preview ----------
st.markdown('<div class="steps-row"><span><b>1.</b> Describe the job</span><span class="sep">·</span>'
            '<span><b>2.</b> We check safety and options</span><span class="sep">·</span>'
            '<span><b>3.</b> Get an honest recommendation</span></div>', unsafe_allow_html=True)

with st.expander("How you'd see this in the real app"):
    st.markdown('<div class="preview-label">Preview — this prototype sends no notifications.</div>', unsafe_allow_html=True)
    cards = "".join(
        f'<a class="notif" href="#ask" aria-label="Preview card, {esc(w)}: {esc(m)} Go to the advisor">'
        f'<span class="when">In-app card · {esc(w)}</span>{esc(m)}</a>' for w, m in PREVIEWS)
    st.markdown(f'<div class="phone" role="group" aria-label="Phone preview"><div class="bar"></div>{cards}</div>',
                unsafe_allow_html=True)
    st.caption("Shown after a completed booking, or occasionally by season. Tapping a card opens the advisor.")


# ---------- Actions ----------
def set_example(text):
    ss.need = text


def record_answer(r):
    stats.bump("answers_given", *[f"rec_{n['recommendation']}" for n in r["needs"]])
    if any(n.get("plan_b") for n in r["needs"]):
        stats.bump("plan_b_shown")
    if any(n.get("guarantees") for n in r["needs"]):
        stats.bump("guarantees_views")  # counted once per answer, not on every screen refresh
    if any(n.get("inspection") for n in r["needs"]):
        stats.bump("inspection_shown")


def run_advice(text, ctx, follow_up=None):
    ss.asked += 1
    ss.error = None
    try:
        with st.spinner("Checking safety and options..."):
            r = advise(text, follow_up=follow_up, **ctx)
    except AdvisorError as e:
        ss.error = str(e)
        return
    ss.checklist, ss.feedback = None, None
    if r["type"] == "follow_up":
        ss.pending_fu = {"text": text, "ctx": ctx, "question": r["follow_up_question"], "result": r}
        ss.result = None
        stats.bump("follow_up_asked")
    else:
        ss.pending_fu = None
        ss.result = {**r, "question": text, "follow_up": follow_up}
        record_answer(r)


# ---------- Input card ----------
st.markdown('<div id="ask"></div>', unsafe_allow_html=True)
remaining = budget.SESSION_QUESTION_LIMIT - ss.asked
with st.container(key="inputcard"):
    st.markdown("**What needs doing at home?** English or Hinglish is fine. You can list more than one job.")
    with st.container(horizontal=True, key="examples"):
        for label, text in EXAMPLES.items():
            st.button(label, on_click=set_example, args=(text,), help=f'Fill in: "{text}"')
    need = st.text_area("Describe the job", key="need", max_chars=500, height=90, label_visibility="collapsed",
                        placeholder="e.g. bathroom tap leaking, and the fan makes a noise",
                        help="Please don't include your phone number or address. If you do, we remove them before asking the AI.")
    t1, t2, t3 = st.columns(3)
    lives_alone = t1.toggle("I live alone")
    comfortable_diy = t2.toggle("I'm OK with simple DIY")
    has_local = t3.toggle("I have a local person I trust")
    c1, _ = st.columns([1, 2])
    city = c1.text_input("City (optional)", max_chars=60)
    ask = st.button("Get honest advice", type="primary", width="stretch", disabled=remaining <= 0)
    st.caption(f"{max(remaining, 0)} questions left · Nothing you type is stored.")

ctx = {"lives_alone": lives_alone, "comfortable_diy": comfortable_diy, "has_local": has_local, "city": city}
if ask:
    if not need.strip():
        ss.error = "Please describe what needs doing first."
    else:
        ss.ctx = ctx
        run_advice(need, ctx)
        st.rerun()

if ss.error:
    st.error(ss.error)

# ---------- Follow-up question ----------
if ss.pending_fu:
    fu = ss.pending_fu
    with st.container(key="resultcard"):
        st.markdown(f"**One quick question before I advise:**\n\n{esc(fu['question'])}")
        ans = st.text_input("Your answer", key="fu_answer", max_chars=300)
        if st.button("Answer and get advice", type="primary", disabled=remaining <= 0):
            if ans.strip():
                run_advice(fu["text"], fu["ctx"], {"question": fu["question"], "answer": ans})
                st.rerun()
            else:
                st.warning("Please type a short answer.")


# ---------- Result ----------
def comparison_html(rows, chosen):
    head = "".join(f'<th scope="col" class="{"chosen" if k == chosen else ""}">{"✓ " if k == chosen else ""}{esc(v)}</th>'
                   for k, v in OPTION_NAMES.items())
    body = "".join(f'<tr><td class="rowh">{esc(r)}</td>' + "".join(f"<td>{esc(cells[k])}</td>" for k in OPTION_NAMES) + "</tr>"
                   for r, cells in rows.items())
    table = (f'<div class="cmp-wrap cmp-desktop"><table class="cmp" aria-label="Comparison of the three options">'
             f'<thead><tr><th scope="col">Compare</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')
    # Small screens: one stacked card per option, so nothing is hidden off to the side.
    cards = "".join(
        f'<div class="cmp-card{" chosen" if k == chosen else ""}"><div class="cmp-title">{"✓ " if k == chosen else ""}{esc(v)}</div>'
        + "".join(f'<div><span class="cmp-k">{esc(r)}:</span> {esc(cells[k])}</div>' for r, cells in rows.items()) + "</div>"
        for k, v in OPTION_NAMES.items())
    return table + f'<div class="cmp-mobile" role="group" aria-label="Comparison of the three options">{cards}</div>'


def plan_b_html(pb):
    items = "".join(f"<li>{esc(i)}</li>" for i in pb["included"])
    return f'<div class="planb"><b>Plan B:</b> {esc(pb["text"])}<ul>{items}</ul></div>'


def guarantees_html(points, checked_on=None):
    items = "".join(f"<li>{esc(p)}</li>" for p in points)
    src = "As stated on Urban Company's public pages; our own summary" + (f", checked {esc(checked_on)}" if checked_on else "") + "."
    return (f'<div class="guar" role="note" aria-label="What Urban Company guarantees"><b>What Urban Company guarantees</b>'
            f'<ul>{items}</ul><div class="src">{src}</div></div>')


def questions_html(qs):
    items = "".join(f"<li>{esc(q)}</li>" for q in qs)
    return f'<div class="askq"><b>Ask your local person before they start</b><ul>{items}</ul></div>'


def render_need(n, multi, idx=0):
    with st.container(border=multi):
        if multi:
            st.markdown(f"#### {esc(n['need'])}")
        st.markdown(badge(n["recommendation"]), unsafe_allow_html=True)
        st.markdown(f'<div class="reason">{esc(n["reason"])}</div>', unsafe_allow_html=True)
        if n["recommendation"] == "cannot_help":
            for s in n["next_steps"]:
                st.markdown(f"- {s}")
            return
        others = [(k, v) for k, v in n["why_not"].items() if v and k != n["recommendation"]]
        if others:
            st.markdown("**Why not the others**")
            st.markdown("\n".join(f"- **{OPTION_NAMES[k]}:** {v}" for k, v in others))
        if n["next_steps"]:
            st.markdown("**What to do next**")
            st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(n["next_steps"], 1)))
        if n.get("diy_steps"):
            with st.expander("Simple, safe steps", expanded=not multi):
                st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(n["diy_steps"], 1)))
        if n.get("comparison_rows"):
            st.markdown("**Compare the options**")
            st.markdown(comparison_html(n["comparison_rows"], n["recommendation"]), unsafe_allow_html=True)
        if n.get("local_questions"):
            if n.get("guarantees"):
                q1, q2 = st.columns(2)
                q1.markdown(questions_html(n["local_questions"]), unsafe_allow_html=True)
                q2.markdown(guarantees_html(n["guarantees"]), unsafe_allow_html=True)
            else:
                st.markdown(questions_html(n["local_questions"]), unsafe_allow_html=True)
        facts = n.get("uc_facts")
        if facts and facts.get("found"):
            f1, f2 = st.columns([3, 2]) if n.get("guarantees") else (st.container(), None)
            with f1:
                st.markdown(f"**Urban Company {esc(facts['label'])}: what's usually included**")
                st.markdown("\n".join(f"- {i}" for i in facts["usually_included"]))
                if facts["common_exclusions"]:
                    st.caption("Usually not included: " + "; ".join(facts["common_exclusions"]))
            if f2 is not None:
                f2.markdown(guarantees_html(n["guarantees"], facts["checked_on"]), unsafe_allow_html=True)
            st.caption(f"Our own short summary, last checked {facts['checked_on']}. Check the current price and details on the official page.")
            if not n.get("inspection"):
                st.link_button(f"Open Urban Company's official page ({facts['label']}) ↗", facts["official_url"])
        insp = n.get("inspection")
        if insp:
            st.markdown(f'<div class="inspect">🔍 {esc(insp["text"])} Check what it includes and the current price on the official page.</div>',
                        unsafe_allow_html=True)
            st.link_button(f"See the inspection visit on Urban Company's official page ({insp['label']}) ↗", insp["url"],
                           key=f"insp_{idx}", on_click=stats.bump, args=("inspection_clicks",))
        if n.get("plan_b"):
            st.markdown(plan_b_html(n["plan_b"]), unsafe_allow_html=True)
            st.link_button(f"See {n['plan_b']['label']} on Urban Company's official page ↗", n["plan_b"]["url"])


r = ss.result
if r:
    multi = len(r["needs"]) > 1
    with st.container(key="resultcard"):
        if r["removed_personal_data"]:
            st.info("We removed your " + ", ".join(r["removed_personal_data"]) + " before asking the AI.")
        if multi:
            st.markdown("### Your plan")
            if r.get("combined_plan"):
                st.markdown(f'<div class="combined">{esc(r["combined_plan"])}</div>', unsafe_allow_html=True)
        for i, n in enumerate(r["needs"]):
            render_need(n, multi, i)
        tips = r.get("home_visit_tips")
        if tips:
            with st.expander("Safety tips for a home visit (you live alone)" if ss.ctx.get("lives_alone") else "Safety tips for a home visit"):
                st.markdown("\n".join(f"- {t}" for t in tips["general_tips"]))
                st.caption("What Urban Company states publicly: " + "; ".join(tips["urban_company_public_safety_points"]))

        with st.expander("How this was decided"):
            if r["tool_calls"]:
                chips = '<span class="chip arrow">→</span>'.join(
                    f'<span class="chip">{i}. {esc(c["name"])}</span>' for i, c in enumerate(r["tool_calls"], 1))
                st.markdown(f"The AI chose these tools, in order:<br>{chips}", unsafe_allow_html=True)
                for c in r["tool_calls"]:
                    st.json({"tool": c["name"], "result": c["output"]}, expanded=False)
            else:
                st.write("No tools were needed for this one.")
            if r["corrections"]:
                st.write("Our code's safety checks changed or added:")
                st.markdown("\n".join(f"- {c}" for c in r["corrections"]))
            st.caption(f"Model: Claude Haiku · {r['seconds']:.1f}s")

        f1, f2, _ = st.columns([1, 1, 2])
        if f1.button("👍 Helpful?"):
            ss.feedback = "Thanks! Glad it helped. (We only count clicks; nothing else is stored.)"
            stats.bump("helpful")
        if f2.button("😬 Felt pushy?"):
            ss.feedback = "Thanks for telling us. We want this to be honest, not salesy. (We only count clicks.)"
            stats.bump("felt_pushy")
        if ss.feedback:
            st.success(ss.feedback)

    # ---------- What's coming up (added to My home plan) ----------
    if any(n["recommendation"] != "cannot_help" for n in r["needs"]):
        with st.container(key="upcoming"):
            st.markdown("### What's coming up for your home?")
            st.caption("Optional. Tick only what you have: we show up to 4 jobs, only for those things, and add them to your home plan.")
            u = st.columns(5)
            facts = {
                "has_ac": u[0].toggle("Have AC", key="u_ac"),
                "has_purifier": u[1].toggle("Have water purifier", key="u_pur"),
                "has_geyser": u[2].toggle("Have geyser", key="u_gey"),
                "had_pests": u[3].toggle("Had pests this year", key="u_pest"),
                "festival_or_guests": u[4].toggle("Festival or guests soon", key="u_guests"),
            }
            ticked = any(facts.values())
            label = "Update my checklist" if ss.checklist is not None else "Show my checklist"
            if st.button(label, disabled=remaining <= 0 or not ticked,
                         help=None if ticked else "Tick at least one thing you have."):
                today = [n["category"] for n in r["needs"] if n["recommendation"] != "cannot_help"]
                try:
                    with st.spinner("Checking the season..."):
                        ck = upcoming_checklist(dt.datetime.now(IST).month, facts,
                                                has_local=ss.ctx.get("has_local", False), skip_categories=today)
                    if ck["tool_calls"]:
                        ss.asked += 1  # only AI calls count towards the question limit
                    ss.checklist = ck
                    stats.bump("checklist_used")
                except AdvisorError as e:
                    ss.error = str(e)
                st.rerun()
            if ss.checklist is not None:
                if not ss.checklist["items"]:
                    st.info("Nothing else to add for what you ticked: today's advice already covers it, or it isn't due now.")
                for it in ss.checklist["items"]:
                    st.markdown(f"**{esc(it['title'])}** &nbsp; {badge(it['recommendation'], small=True)}", unsafe_allow_html=True)
                    st.markdown(it["line"])
                    if it.get("plan_b"):
                        st.caption(it["plan_b"]["text"].split(". Here")[0] + ". Check what's included on the official page.")

    # ---------- My home plan ----------
    plan = home_plan.build(r, ss.checklist)
    d1, d2, _ = st.columns([2, 2, 3])
    d1.download_button("⬇ Download My home plan (PDF)", home_plan.to_pdf(plan), file_name="my-home-plan.pdf",
                       mime="application/pdf", type="primary", on_click=stats.bump, args=("home_plan_downloads",),
                       help="Today's advice, Plan B and what's coming up. Made in your browser session; we don't keep a copy.")
    d2.download_button("Text version (.txt)", home_plan.to_text(plan), file_name="my-home-plan.txt", mime="text/plain",
                       on_click=stats.bump, args=("home_plan_downloads",),
                       help="Same plan as plain text. Keeps Hindi script if you typed any.")
