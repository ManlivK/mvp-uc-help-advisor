"""UC Help Advisor - an honest home-help advisor. Independent student prototype."""
import html
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
try:  # Streamlit Community Cloud: key comes from Secrets
    if "ANTHROPIC_API_KEY" in st.secrets:
        os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
except Exception:
    pass

from advisor import budget  # noqa: E402
from advisor.agent import AdvisorError, advise  # noqa: E402

st.set_page_config(page_title="UC Help Advisor", page_icon="🏠", layout="centered")

# Okabe-Ito colour-blind-safe palette; every colour is paired with an icon and a text label.
COLOURS = {"diy": "#009E73", "local_person": "#0072B2", "urban_company": "#D55E00", "cannot_help": "#555555"}
ICONS = {"diy": "🧰", "local_person": "🤝", "urban_company": "🏢", "cannot_help": "✋"}

st.markdown(
    """
<style>
html, body, [class*="css"] { font-size: 18px; }
.preview-label { font-size: 0.9rem; font-weight: 600; color: #444; margin-bottom: 0.3rem; }
.notif { display:block; text-decoration:none !important; color:#111 !important; background:#F4F6FA;
         border:2px solid #0072B2; border-radius:14px; padding:0.9rem 1rem; margin-bottom:0.4rem; }
.notif:hover, .notif:focus { background:#E6EEF7; outline:3px solid #E69F00; }
.notif small { color:#444; font-size:0.85rem; }
.notif b { font-size:1.05rem; }
.result { border-radius:14px; padding:1.1rem 1.2rem; border-left:10px solid; background:#FAFAFA; margin:0.5rem 0 1rem; }
.result h2 { margin:0 0 0.3rem 0; font-size:1.7rem; }
.result p { font-size:1.1rem; margin:0.2rem 0; }
.footer { color:#444; font-size:0.9rem; text-align:center; border-top:1px solid #ccc; padding-top:0.8rem; margin-top:2rem; }
</style>
""",
    unsafe_allow_html=True,
)

st.title("UC Help Advisor")
st.markdown(
    "<p style='font-size:1.2rem'>Tell us what needs doing at home. We'll honestly tell you whether to do it yourself, "
    "call someone local, or use Urban Company.</p>",
    unsafe_allow_html=True,
)

# ---------- How people would reach it (preview only) ----------
PREVIEWS = [
    ("After a completed booking", "Your cleaning is done. Something else at home needs fixing? Ask before you call anyone."),
    ("Before summer", "Summer is coming. AC acting up? Ask whether it's a DIY filter clean or a service visit."),
    ("Before festivals", "Planning a festival clean? Ask whether to do it yourself, call your local help, or book a deep clean."),
]
st.session_state.setdefault("preview_i", 0)
st.markdown("#### How you'd see this in the real app")
st.markdown('<div class="preview-label">Preview — this prototype sends no notifications.</div>', unsafe_allow_html=True)
when, msg = PREVIEWS[st.session_state.preview_i]
st.markdown(
    f'<a class="notif" href="#ask-the-advisor" aria-label="Preview card: {html.escape(msg)} Go to the advisor">'
    f"<small>In-app card · {html.escape(when)}</small><br><b>{html.escape(msg)}</b><br>"
    f"<small>Tap to ask the advisor ↓</small></a>",
    unsafe_allow_html=True,
)
c1, c2 = st.columns([1, 2])
if c1.button("Show another example", help="Rotate between the three example cards"):
    st.session_state.preview_i = (st.session_state.preview_i + 1) % len(PREVIEWS)
    st.rerun()
c2.caption(f"Example {st.session_state.preview_i + 1} of {len(PREVIEWS)}: {when.lower()}.")

st.divider()

# ---------- Advisor ----------
st.header("Ask the advisor", anchor="ask-the-advisor")

EXAMPLES = [
    "Bathroom tap leaking",
    "Need a shelf put up, I live alone",
    "AC not cooling",
    "kitchen sink ka pani nahi ja raha",
]


def _use_example(text):
    st.session_state.need = text


st.session_state.setdefault("need", "")
st.session_state.setdefault("asked", 0)

st.write("Try an example:")
cols = st.columns(len(EXAMPLES))
for col, ex in zip(cols, EXAMPLES):
    col.button(ex, on_click=_use_example, args=(ex,), use_container_width=True)

need = st.text_area(
    "What needs doing at home? (English or Hinglish)",
    key="need",
    max_chars=500,
    placeholder="e.g. bathroom tap leaking",
    help="Please don't include your phone number or address. If you do, we remove them before asking the AI.",
)
o1, o2, o3 = st.columns(3)
lives_alone = o1.checkbox("I live alone")
comfortable_diy = o2.checkbox("I'm comfortable with simple DIY")
has_local = o3.checkbox("I have a local person I trust")
city = st.text_input("City (optional)", max_chars=60)

remaining = budget.SESSION_QUESTION_LIMIT - st.session_state.asked
ask = st.button("Get honest advice", type="primary", disabled=remaining <= 0)
st.caption(f"You can ask {max(remaining, 0)} more question(s) in this visit. Nothing you type is stored.")

if ask:
    if not need.strip():
        st.warning("Please type what needs doing first.")
    else:
        st.session_state.asked += 1
        with st.spinner("Thinking it through honestly..."):
            try:
                st.session_state.result = advise(need, lives_alone, comfortable_diy, has_local, city)
                st.session_state.feedback = None
            except AdvisorError as e:
                st.session_state.result = None
                st.error(str(e))

result = st.session_state.get("result")
if result:
    a = result["answer"]
    rec = a["recommendation"]
    colour = COLOURS[rec]
    st.markdown(
        f'<div class="result" style="border-color:{colour}" role="region" aria-label="Recommendation">'
        f'<p style="color:#333;font-size:0.95rem">Our recommendation</p>'
        f'<h2 style="color:{colour}">{ICONS[rec]} {html.escape(result["label"])}</h2>'
        f"<p>{html.escape(a['reason'])}</p></div>",
        unsafe_allow_html=True,
    )
    if result["removed_personal_data"]:
        st.info("We removed your " + ", ".join(result["removed_personal_data"]) + " before asking the AI.")

    others = {k: v for k, v in a["why_not"].items() if v and k != rec}
    if others:
        st.subheader("Why not the others")
        names = {"diy": "Do it yourself", "local_person": "A local person", "urban_company": "Urban Company"}
        for k, v in others.items():
            st.markdown(f"- **{names[k]}:** {v}")

    if a["next_steps"]:
        st.subheader("What to do next")
        for step in a["next_steps"]:
            st.markdown(f"- {step}")

    facts = result.get("uc_facts")
    if facts and facts.get("found"):
        st.subheader(f"Urban Company {facts['label']}: what's usually included")
        for item in facts["usually_included"]:
            st.markdown(f"- {item}")
        st.caption("Usually not included: " + "; ".join(facts["common_exclusions"]))
        st.caption(
            f"Our own short summary, last checked {facts['checked_on']}. It may be out of date. "
            "Check the current price and details on the official page."
        )
        st.markdown(f"[Open the official Urban Company website (opens in a new tab)]({facts['official_url']})")

    with st.expander("How this was decided"):
        if result["tool_calls"]:
            st.write("The AI chose to use these tools, in this order:")
            for i, c in enumerate(result["tool_calls"], 1):
                st.markdown(f"{i}. `{c['name']}`")
                st.json(c["output"], expanded=False)
        else:
            st.write("No tools were needed for this one.")
        if result["corrections"]:
            st.write("Safety checks in our code changed the AI's answer:")
            for c in result["corrections"]:
                st.markdown(f"- {c}")
        st.caption(f"Model: Claude Haiku · took {result['seconds']:.1f}s")

    f1, f2, _ = st.columns([1, 1, 2])
    if f1.button("👍 Helpful?"):
        st.session_state.feedback = "Thanks! Glad it helped. (We don't store feedback.)"
    if f2.button("😬 Felt pushy?"):
        st.session_state.feedback = "Thanks for telling us. We want this to be honest, not salesy. (We don't store feedback.)"
    if st.session_state.get("feedback"):
        st.success(st.session_state.feedback)

st.markdown(
    '<div class="footer">Independent student prototype. Not affiliated with Urban Company. '
    "Does not book or contact anyone.</div>",
    unsafe_allow_html=True,
)
