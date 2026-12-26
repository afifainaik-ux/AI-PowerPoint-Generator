"""Web interface: streamlit run app.py"""
import io
import re

import streamlit as st
from dotenv import load_dotenv

from agent import run_agent
from builder import build
from preview import render
from themes import THEMES

load_dotenv()
st.set_page_config(page_title="AI PowerPoint Generator", page_icon="📊", layout="wide")

st.markdown("""
<style>
.block-container {max-width: 1150px; padding-top: 3rem;}
.hero {background: linear-gradient(120deg, #0F172A, #1D4ED8); color: white;
       padding: 2rem 2.2rem; border-radius: 16px; margin-bottom: 1.5rem;}
.hero h1 {color: white; margin: 0; padding: 0; font-size: 2.2rem;}
.hero p {margin: .5rem 0 0; opacity: .85;}
</style>
<div class="hero">
  <h1>📊 AI PowerPoint Generator</h1>
  <p>Enter a topic. The agent researches it, writes the slides and reviews them.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Settings")
    n = st.slider("Content slides", 3, 12, 6)
    theme = st.selectbox("Theme", list(THEMES), format_func=str.title)
    t = THEMES[theme]
    swatches = "".join(
        f"<span style='display:inline-block;width:32px;height:32px;margin-right:6px;"
        f"border-radius:8px;border:1px solid #8886;background:#{t[k]}'></span>"
        for k in ("bg", "card", "accent", "title"))
    st.markdown(swatches, unsafe_allow_html=True)
    st.caption("You can change the theme after generating.")
    st.divider()
    st.markdown("**How it works**\n\n1. Plans research\n2. Searches the web\n"
                "3. Writes slides\n4. Reviews the draft")

with st.form("topic_form"):
    topic = st.text_input("Presentation topic", placeholder="e.g. Solar energy in India")
    submitted = st.form_submit_button("✨ Generate presentation", type="primary")

if submitted:
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        st.session_state.pop("result", None)
        try:
            with st.status("Agent working...", expanded=True) as status:
                st.session_state.result = run_agent(topic.strip(), n, log=st.write)
                status.update(label="Presentation ready", state="complete", expanded=False)
        except Exception as e:
            st.error(str(e))

if "result" not in st.session_state:
    st.info("Your slide preview will appear here.")
    st.stop()

deck, sources = st.session_state.result
pages = render(deck, sources, theme)
buffer = io.BytesIO()
build(deck, sources, theme, buffer)
filename = re.sub(r"\W+", "_", deck.title).strip("_")[:50] or "presentation"

left, middle, right = st.columns([1, 1, 2], vertical_alignment="bottom")
left.metric("Slides", len(pages))
middle.metric("Sources", len(sources))
right.download_button("⬇️ Download PPTX", buffer.getvalue(), f"{filename}.pptx", type="primary")

slides_tab, notes_tab, sources_tab = st.tabs(["Slides", "Speaker notes", "Sources"])

with slides_tab:
    for row in range(0, len(pages), 2):
        for column, page in zip(st.columns(2), pages[row:row + 2]):
            column.html(page)

with notes_tab:
    for number, slide in enumerate(deck.slides, 2):  # slide 1 is the title slide
        with st.expander(f"Slide {number}: {slide.title}"):
            st.write(slide.notes)

with sources_tab:
    for number, source in enumerate(sources, 1):
        st.link_button(f"{number}. {source['title'][:90]}", source["url"])