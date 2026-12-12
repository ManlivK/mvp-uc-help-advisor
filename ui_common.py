"""Shared look and feel: styles, header, footer. Generic icon only; no Urban Company logo or brand colours."""
import streamlit as st

# Okabe-Ito colour-blind-safe hues. Always paired with an icon and a word, never colour alone.
# "card" is the bright recommendation card (white text, large and bold: contrast 3.4-5.2:1, meets WCAG AA for large text).
# fg/bg are the small badges (darkened text on a pale fill, contrast 5:1 or more).
BADGE = {
    "diy": {"fg": "#00664D", "bg": "#E3F4EE", "card": "#009E73", "icon": "🧰", "word": "Do it yourself"},
    "local_person": {"fg": "#A84A00", "bg": "#FBEDE3", "card": "#D55E00", "icon": "🤝", "word": "Call a local person"},
    "urban_company": {"fg": "#005A8C", "bg": "#E3EEF7", "card": "#0072B2", "icon": "🏢", "word": "Use Urban Company"},
    "cannot_help": {"fg": "#374151", "bg": "#F3F4F6", "card": "#4B5563", "icon": "✋", "word": "I can't help with that"},
    "": {"fg": "#374151", "bg": "#F3F4F6", "card": "#4B5563", "icon": "•", "word": "Think about it"},
}

LOGO_SVG = """<svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true" focusable="false">
<rect width="34" height="34" rx="8" fill="#0072B2"/>
<path d="M7 17 L17 8 L27 17" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M10 15.5 V26 H24 V15.5" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M15 25.5 L19.5 21 M19.2 21.3 a2.6 2.6 0 1 0 2.6 -2.6" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
</svg>"""

CSS = """
<style>
/* Hide Streamlit's default menu, deploy button and footer. */
#MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stStatusWidget"] { display: none !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 3.2rem !important; padding-bottom: 2rem; max-width: 860px; }
html, body, [class*="st-"] { font-size: 16px; }
p, li, label, .stMarkdown { font-size: 1rem; line-height: 1.5; }
small, .stCaption, [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { font-size: 0.9rem !important; color: #4B5563 !important; opacity: 1 !important; }

.topbar { display:flex; align-items:center; gap:0.75rem; flex-wrap:wrap; padding:0.2rem 0 0.6rem 0; }
.topbar > div { flex: 1 1 220px; min-width: 0; }
.topbar svg { flex: 0 0 auto; }
.topbar .name { font-size:1.45rem; font-weight:700; color:#111827; line-height:1.2; }
.topbar .promise { font-size:0.95rem; color:#4B5563; line-height:1.3; }
.topbar .tag { margin-left:auto; font-size:0.8rem; font-weight:600; color:#374151; background:#F3F4F6;
               border:1px solid #D1D5DB; border-radius:999px; padding:0.15rem 0.6rem; white-space:nowrap; }
.steps-row { display:flex; flex-wrap:wrap; gap:0.4rem 1rem; font-size:0.92rem; color:#374151;
             background:#F8FAFC; border:1px solid #E5E7EB; border-radius:10px; padding:0.5rem 0.8rem; margin:0.2rem 0 0.9rem 0; }
.steps-row b { color:#0072B2; }

.st-key-inputcard, .st-key-resultcard, .st-key-upcoming, .st-key-morecard {
  border:1px solid #E5E7EB !important; border-radius:14px !important; box-shadow:0 2px 10px rgba(17,24,39,0.06);
  padding:1rem 1.1rem !important; background:#FFFFFF; }
.st-key-examples button p { white-space: normal !important; }
.st-key-examples button { min-height: 2.4rem; }

.badge { display:inline-flex; align-items:center; gap:0.45rem; font-weight:700; font-size:1.2rem;
         border-radius:999px; padding:0.35rem 0.9rem; border:2px solid; }
.badge.small { font-size:0.85rem; padding:0.1rem 0.55rem; border-width:1px; }
.rec-card { display:flex; align-items:center; gap:0.7rem; color:#FFFFFF; border-radius:14px; padding:0.9rem 1.1rem;
            font-size:1.5rem; font-weight:800; line-height:1.25; box-shadow:0 3px 12px rgba(17,24,39,0.15); margin:0.1rem 0 0.2rem 0; }
.rec-card .ico { font-size:1.7rem; line-height:1; background:rgba(255,255,255,0.95); border-radius:10px; padding:0.25rem 0.35rem; }
.sec-h { font-size:0.82rem; font-weight:700; letter-spacing:0.04em; text-transform:uppercase; color:#4B5563;
         margin:1.3rem 0 0.35rem 0; padding-top:0.7rem; border-top:1px solid #EEF0F3; }
.sec-h.first { border-top:none; padding-top:0; margin-top:0.2rem; }
.opt-h { font-size:0.9rem; font-weight:600; color:#4B5563; margin:0.5rem 0 0.1rem 0; }
.need-title { font-size:1.15rem; font-weight:700; color:#111827; margin:0.2rem 0 0.4rem 0; }
.reason { font-weight:700; font-size:1.08rem; color:#111827; margin:0.6rem 0 0.2rem 0; }
.planb { background:#F8FAFC; border:1px dashed #9CA3AF; border-radius:10px; padding:0.6rem 0.8rem; margin:0.6rem 0; font-size:0.95rem; color:#374151; }
.planb ul { margin:0.3rem 0 0 1.1rem; }
.guar { background:#F3F8F4; border:1px solid #9BC4A8; border-radius:10px; padding:0.6rem 0.8rem; margin:0.4rem 0; font-size:0.95rem; color:#1F2937; }
.guar ul, .askq ul { margin:0.3rem 0 0 1.1rem; }
.guar .src { font-size:0.8rem; color:#4B5563; margin-top:0.3rem; }
.askq { background:#FFFFFF; border:1px solid #D1D5DB; border-radius:10px; padding:0.6rem 0.8rem; margin:0.4rem 0; font-size:0.95rem; color:#1F2937; }
.inspect { background:#FFF8E6; border-left:5px solid #B07A00; border-radius:8px; padding:0.55rem 0.8rem; margin:0.6rem 0 0.3rem 0; color:#1F2937; }
.combined { background:#EEF6FC; border-left:5px solid #0072B2; border-radius:8px; padding:0.6rem 0.9rem; margin:0.3rem 0 0.8rem 0; }
.cmp-wrap { overflow-x:auto; margin:0.4rem 0; }
.cmp { border-collapse:collapse; width:100%; min-width:520px; font-size:0.92rem; }
.cmp th, .cmp td { border:1px solid #E5E7EB; padding:0.4rem 0.5rem; text-align:left; vertical-align:top; }
.cmp th { background:#F3F4F6; }
.cmp td.rowh { font-weight:600; background:#FAFAFA; white-space:nowrap; }
.cmp th.chosen { background:#E3EEF7; }
.cmp-mobile { display:none; }
.cmp-card { border:1px solid #E5E7EB; border-radius:10px; padding:0.5rem 0.7rem; margin:0.4rem 0; font-size:0.95rem; }
.cmp-card.chosen { border:2px solid #0072B2; background:#F5FAFE; }
.cmp-card .cmp-title { font-weight:700; margin-bottom:0.2rem; }
.cmp-card .cmp-k { font-weight:600; color:#374151; }
.chip { display:inline-block; font-size:0.85rem; background:#F3F4F6; border:1px solid #D1D5DB; border-radius:999px;
        padding:0.1rem 0.6rem; margin:0.15rem 0.2rem 0.15rem 0; }
.chip.arrow { border:none; background:none; padding:0 0.1rem; color:#6B7280; }


.app-footer { color:#4B5563; font-size:0.9rem; text-align:center; border-top:1px solid #E5E7EB; padding-top:0.8rem; margin-top:2rem; }
.app-footnote { color:#6B7280; font-size:0.8rem; text-align:center; margin-top:0.3rem; }
@media (max-width: 640px) {
  .block-container { padding-left:0.8rem !important; padding-right:0.8rem !important; padding-top:3rem !important; }
  .topbar .tag { margin-left:0; }
  .badge { font-size:1.05rem; }
  .rec-card { font-size:1.3rem; padding:0.8rem 0.9rem; }
  .steps-row { flex-direction:column; gap:0.15rem; }
  .steps-row .sep { display:none; }
  .cmp-desktop { display:none; }
  .cmp-mobile { display:block; }
}
</style>
"""


def apply_styles():
    st.markdown(CSS, unsafe_allow_html=True)


def header():
    st.markdown(
        f"""<div class="topbar" role="banner">{LOGO_SVG}
<div><div class="name">UC Help Advisor</div>
<div class="promise">Honest advice: do it yourself, call someone local, or use Urban Company</div></div>
<span class="tag">Independent prototype</span></div>""",
        unsafe_allow_html=True,
    )


def badge(rec, small=False):
    b = BADGE.get(rec, BADGE[""])
    cls = "badge small" if small else "badge"
    return (f'<span class="{cls}" style="color:{b["fg"]};background:{b["bg"]};border-color:{b["fg"]}" '
            f'role="img" aria-label="Recommendation: {b["word"]}">{b["icon"]} {b["word"]}</span>')


def rec_card(rec):
    """Big, bright recommendation card: icon + words + colour (never colour alone)."""
    b = BADGE.get(rec, BADGE[""])
    return (f'<div class="rec-card" style="background:{b["card"]}" role="img" aria-label="Recommendation: {b["word"]}">'
            f'<span class="ico" aria-hidden="true">{b["icon"]}</span><span>{b["word"]}</span></div>')


def footer():
    st.markdown(
        '<div class="app-footer">Independent student prototype. Not affiliated with Urban Company. '
        "Does not book or contact anyone.</div>"
        '<div class="app-footnote">In the real product, this would appear in the Urban Company app after a completed booking.</div>',
        unsafe_allow_html=True,
    )
