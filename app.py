"""UC Help Advisor - an honest home-help advisor. Independent student prototype."""
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
try:  # Streamlit Community Cloud: key comes from Secrets
    if "ANTHROPIC_API_KEY" in st.secrets:
        os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
except Exception:
    pass

from ui_common import apply_styles, footer, header  # noqa: E402

st.set_page_config(page_title="UC Help Advisor", page_icon="🏠", layout="centered")
apply_styles()

nav = st.navigation(
    [
        st.Page("views/advisor.py", title="Advisor", icon=":material/home_repair_service:", default=True),
        st.Page("views/how_we_tested.py", title="How we tested it", icon=":material/fact_check:"),
    ],
    position="top",
)
header()
nav.run()
footer()
