import asyncio
import base64
import os
import sys
from pathlib import Path


# Windows pe "ConnectionResetError [WinError 10054]" warning se bachne ke liye
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# Streamlit Cloud: key comes from st.secrets, locally from .env
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

# ----------------------------- EDIT THIS SECTION -----------------------------
NAME = "Rajat"
TAGLINE = "B.Tech CSE | Aspiring ML Engineer"
LINKS = {  # empty string = link hide ho jayega
    "GitHub": "https://github.com/rajatcse9-a11y",
    "LinkedIn": "https://www.linkedin.com/in/rajat-maurya-6a6b72354?utm_source=share_via&utm_content=profile&utm_medium=member_android",
    "Kaggle": "https://www.kaggle.com/itsrajatmaurya",
    "LeetCode": "https://leetcode.com/u/rajatcse",
    "Portfolio": "https://rajat-portfol342.netlify.app/",
    "Email": "itsrajatmaurya@gmail.com",
}
SUGGESTIONS = [
    "Who is Rajat and what role is he looking for?",
    "What projects has Rajat built?",
    "Tell me about Rajat's education and college",
    "What are Rajat's technical skills?",
    "Has Rajat worked on RAG or AI agents?",
    "How can I contact Rajat?",
]
WELCOME = (
    f"Hi! I'm {NAME}'s portfolio assistant. "
    f"Ask me anything about {NAME}'s projects, skills, education or experience."
)
PHOTO_CANDIDATES = ["assests/Photot.jpg", "assests/photo.jpeg", "assests/photo.png"]
MAX_USER_MESSAGES = 25  # per session, API key ko abuse se bachane ke liye
MAX_QUESTION_CHARS = 500
# -----------------------------------------------------------------------------

st.set_page_config(page_title=f"Ask about {NAME}", page_icon="💬", layout="centered")

BASE_DIR = Path(__file__).resolve().parent
PHOTO_DIRS = [BASE_DIR / "assets", BASE_DIR / "assests", BASE_DIR / "data" / "assests", BASE_DIR / "data" / "assets"]


def find_photo():
    for folder in PHOTO_DIRS:
        if folder.exists():
            for p in sorted(folder.iterdir()):
                if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                    return p
    return None

def round_photo_html(path: Path, size: int = 150) -> str:
    ext = path.suffix.lower()
    mime = {".png": "image/png", ".webp": "image/webp"}.get(ext, "image/jpeg")
    # mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    data = base64.b64encode(path.read_bytes()).decode()
    return (
        '<div style="text-align:center;margin-bottom:8px">'
        f'<img src="data:{mime};base64,{data}" '
        f'style="width:{size}px;height:{size}px;border-radius:50%;'
        'object-fit:cover;border:3px solid rgba(128,128,128,0.35)"/></div>'
    )


PHOTO = find_photo()


@st.cache_resource(
    show_spinner="Loading the knowledge base for the first time, this may take a minute or two..."
)
def load_backend():
    # heavy imports yahin hote hain, taaki page turant dikhe (black screen na aaye)
    import rag

    db = rag.get_vectorstore()
    llm = rag.get_llm()
    return db, llm


# ------------------------------- Sidebar -------------------------------------
clicked_question = None
with st.sidebar:
    # st.caption(f"Photo: {PHOTO.name if PHOTO else 'NOT FOUND'}")
    if PHOTO:
        st.markdown(round_photo_html(PHOTO), unsafe_allow_html=True)
    st.markdown(
        f"<h3 style='text-align:center;margin-bottom:0'>{NAME}</h3>"
        f"<p style='text-align:center;opacity:0.7;margin-top:2px'>{TAGLINE}</p>",
        unsafe_allow_html=True,
    )
    

    link_html = " · ".join(
        f'<a href="{url}" target="_blank" rel="noopener noreferrer">{label}</a>'
        for label, url in LINKS.items()
        if url
    )
    if link_html:
        st.markdown(
            f"<div style='text-align:center;line-height:2'>{link_html}</div>",
            unsafe_allow_html=True,
        )

    resume = next((BASE_DIR / "data").glob("*.pdf"), None)
    if resume:
        st.download_button(
            "📄 Download Resume",
            resume.read_bytes(),
            file_name="Rajat_Resume.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    st.divider()
    st.caption("Try asking:")
    for q in SUGGESTIONS:
        if st.button(q, use_container_width=True):
            clicked_question = q

    st.divider()
    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.pop("messages", None)
        st.rerun()

    # Admin controls only when SHOW_ADMIN=1 (local use)
    if os.getenv("SHOW_ADMIN") == "1":
        if st.button("♻️ Rebuild knowledge base", use_container_width=True):
            import rag

            with st.spinner("Index rebuild ho raha hai..."):
                rag.get_vectorstore(rebuild=True)
            st.cache_resource.clear()
            st.rerun()

# ------------------------------- Main chat -----------------------------------
st.title(f"💬 Ask about {NAME}")
# st.caption("AI assistant jo Rajat ke resume aur portfolio data se jawab deta hai.")
st.caption("AI assistant that answers from Rajat's resume and portfolio data.")

try:
    db, llm = load_backend()
except Exception as e:
    st.error(f"Setup error: {e}")
    st.stop()

import rag  # noqa: E402  (already loaded by load_backend, so this is instant)

if os.getenv("SHOW_ADMIN") == "1":
    st.sidebar.caption(f"Model: {getattr(llm, 'model_name', 'unknown')}")

assistant_avatar = str(PHOTO) if PHOTO else "🤖"

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME}]

for m in st.session_state.messages:
    avatar = assistant_avatar if m["role"] == "assistant" else None
    with st.chat_message(m["role"], avatar=avatar):
        st.markdown(m["content"])
        if m.get("sources"):
            st.caption("Sources: " + ", ".join(m["sources"]))

prompt = st.chat_input(f"Ask anything about {NAME}...") or clicked_question


if prompt:
    prompt = prompt.strip()[:MAX_QUESTION_CHARS]
    user_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
    if user_count >= MAX_USER_MESSAGES:
        st.warning("Is session ki limit khatam ho gayi. Page refresh karke dobara try karo.")
        st.stop()

    history = list(st.session_state.messages[1:])  # welcome message skip
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar=assistant_avatar):
        sources = []
        try:
            stream, sources = rag.answer_stream(llm, db, prompt, history)
            reply = st.write_stream(stream)
            if sources:
               st.caption("📄 Answered from Rajat's resume and portfolio data")
        except Exception as e:
            reply = "Please try again"
            st.error(f"{reply}\n\n{e}")
            sources = []

    st.session_state.messages.append(
        {"role": "assistant", "content": reply, "sources": sources}
    )