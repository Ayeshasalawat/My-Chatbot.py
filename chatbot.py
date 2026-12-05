import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import time

# ── Load environment variables ────────────────────────────────────────────────
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ── Page configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Assistant | Powered by Groq",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif; }

/* Dark background */
.stApp {
    background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%);
    min-height: 100vh;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.04);
    border-right: 1px solid rgba(255,255,255,0.08);
    backdrop-filter: blur(20px);
}

[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

/* Main chat area */
.chat-container {
    max-width: 800px;
    margin: 0 auto;
    padding: 1rem;
}

/* Message bubbles */
.user-bubble {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white;
    border-radius: 20px 20px 4px 20px;
    padding: 14px 20px;
    margin: 8px 0;
    max-width: 78%;
    margin-left: auto;
    box-shadow: 0 4px 20px rgba(99,102,241,0.35);
    font-size: 0.95rem;
    line-height: 1.6;
    word-wrap: break-word;
}

.assistant-bubble {
    background: rgba(255,255,255,0.07);
    color: #e2e8f0;
    border-radius: 20px 20px 20px 4px;
    padding: 14px 20px;
    margin: 8px 0;
    max-width: 78%;
    border: 1px solid rgba(255,255,255,0.1);
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    font-size: 0.95rem;
    line-height: 1.6;
    word-wrap: break-word;
}

.msg-wrapper-user {
    display: flex;
    justify-content: flex-end;
    margin: 10px 0;
}

.msg-wrapper-assistant {
    display: flex;
    justify-content: flex-start;
    margin: 10px 0;
}

.avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    margin: 0 8px;
    flex-shrink: 0;
    align-self: flex-end;
}

.avatar-user {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    box-shadow: 0 2px 10px rgba(99,102,241,0.4);
}

.avatar-bot {
    background: linear-gradient(135deg, #06b6d4, #3b82f6);
    box-shadow: 0 2px 10px rgba(6,182,212,0.4);
}

/* Header */
.hero-header {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
}

.hero-title {
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(90deg, #6366f1, #8b5cf6, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.5rem;
}

.hero-subtitle {
    color: #94a3b8;
    font-size: 1rem;
    font-weight: 400;
}

/* Status badge */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(16,185,129,0.15);
    color: #10b981;
    border: 1px solid rgba(16,185,129,0.3);
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 500;
    margin-top: 0.5rem;
}

.dot {
    width: 6px;
    height: 6px;
    background: #10b981;
    border-radius: 50%;
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
}

/* Input styling */
.stTextArea textarea {
    background: #1e1e2e !important;
    border: 1.5px solid rgba(99,102,241,0.4) !important;
    border-radius: 16px !important;
    color: #f1f5f9 !important;
    font-size: 0.97rem !important;
    font-weight: 500 !important;
    padding: 14px 18px !important;
    resize: none !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    caret-color: #8b5cf6 !important;
}

.stTextArea textarea:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.25) !important;
    background: #23233a !important;
}

.stTextArea textarea::placeholder { color: #64748b !important; }

/* Also target Streamlit's newer internal class overrides */
div[data-baseweb="textarea"] textarea,
div[data-baseweb="base-input"] textarea {
    background: #1e1e2e !important;
    color: #f1f5f9 !important;
    border-color: rgba(99,102,241,0.4) !important;
    caret-color: #8b5cf6 !important;
}

/* Buttons */
.stButton button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px 28px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}

.stButton button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(99,102,241,0.4) !important;
}

/* Selectbox */
.stSelectbox > div > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.15); border-radius: 3px; }

/* Divider */
hr { border-color: rgba(255,255,255,0.06) !important; }

/* Remove default streamlit padding */
.block-container { padding-top: 1rem !important; }

/* Token counter */
.token-info {
    color: #64748b;
    font-size: 0.78rem;
    text-align: right;
    padding-top: 4px;
}
</style>
""", unsafe_allow_html=True)

# ── Available Groq Models ─────────────────────────────────────────────────────
MODELS = {
    "⚡ Llama 3.3 70B (Fast)":        "llama-3.3-70b-versatile",
    "🧠 Llama 3.1 70B (Smart)":       "llama-3.1-70b-versatile",
    "🚀 Llama 3.1 8B (Fastest)":      "llama-3.1-8b-instant",
    "🔮 Mixtral 8x7B (Balanced)":     "mixtral-8x7b-32768",
    "💎 Gemma 2 9B (Precise)":        "gemma2-9b-it",
}

SYSTEM_PROMPTS = {
    "🤖 General Assistant":     "You are a highly intelligent, helpful, and friendly AI assistant. Provide accurate, concise, and well-structured answers. Use markdown formatting when helpful.",
    "💻 Code Expert":           "You are an expert software engineer and code reviewer. Help users write clean, efficient, and bug-free code. Always explain your code clearly and suggest best practices.",
    "✍️ Creative Writer":       "You are a creative writing assistant with a flair for storytelling, poetry, and imaginative content. Be expressive, original, and engaging.",
    "📊 Data Analyst":          "You are a data analysis expert skilled in statistics, data visualization, and interpretation. Help users understand data trends, patterns, and insights.",
    "🎓 Tutor / Teacher":       "You are a patient and knowledgeable tutor. Break down complex topics into simple, understandable explanations. Use examples, analogies, and step-by-step guidance.",
}

# ── Session State Initialization ──────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0

# ── Groq Client ───────────────────────────────────────────────────────────────
@st.cache_resource
def get_groq_client():
    return Groq(api_key=GROQ_API_KEY)

client = get_groq_client()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    st.markdown("---")

    selected_model_name = st.selectbox(
        "🤖 AI Model",
        list(MODELS.keys()),
        index=0,
        help="Choose the Groq model to power your chat"
    )
    selected_model = MODELS[selected_model_name]

    selected_persona_name = st.selectbox(
        "🎭 Assistant Persona",
        list(SYSTEM_PROMPTS.keys()),
        index=0,
        help="Change how the assistant behaves"
    )
    system_prompt = SYSTEM_PROMPTS[selected_persona_name]

    st.markdown("---")
    temperature = st.slider("🌡️ Creativity", 0.0, 1.0, 0.7, 0.05,
                            help="Higher = more creative, Lower = more focused")
    max_tokens = st.slider("📏 Max Response Length", 256, 4096, 1024, 128)

    st.markdown("---")
    st.markdown(f"**💬 Messages:** {len(st.session_state.messages)}")
    st.markdown(f"**🔢 Total Tokens Used:** {st.session_state.total_tokens:,}")

    st.markdown("---")
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.session_state.total_tokens = 0
        st.rerun()

    st.markdown("---")
    st.markdown("""
    <div style='color:#64748b; font-size:0.78rem; text-align:center;'>
        Powered by <strong style='color:#8b5cf6;'>Groq</strong> ultra-fast LLM inference<br>
        Built with ❤️ using Streamlit
    </div>
    """, unsafe_allow_html=True)

# ── Main Content ──────────────────────────────────────────────────────────────
st.markdown("""
<div class='hero-header'>
    <div class='hero-title'>🤖 AI Chat Assistant</div>
    <div class='hero-subtitle'>Powered by Groq's lightning-fast inference engine</div>
    <div class='status-badge'><div class='dot'></div> Online & Ready</div>
</div>
""", unsafe_allow_html=True)

# ── Chat History ──────────────────────────────────────────────────────────────
chat_placeholder = st.container()

with chat_placeholder:
    if not st.session_state.messages:
        st.markdown("""
        <div style='text-align:center; padding:3rem 0; color:#475569;'>
            <div style='font-size:3rem;'>💬</div>
            <div style='font-size:1.1rem; margin-top:1rem; font-weight:500;'>Start a conversation!</div>
            <div style='font-size:0.9rem; margin-top:0.5rem;'>Ask me anything — I'm here to help.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class='msg-wrapper-user'>
                    <div class='user-bubble'>{msg['content']}</div>
                    <div class='avatar avatar-user'>👤</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class='msg-wrapper-assistant'>
                    <div class='avatar avatar-bot'>🤖</div>
                    <div class='assistant-bubble'>{msg['content']}</div>
                </div>
                """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Input Area ────────────────────────────────────────────────────────────────
with st.container():
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_area(
            label="Your message",
            placeholder="💬  Type your message here... (Shift+Enter for new line)",
            key="user_input",
            height=80,
            label_visibility="collapsed"
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        send_clicked = st.button("Send ➤", key="send_btn", use_container_width=True)

# ── Handle Send ───────────────────────────────────────────────────────────────
if send_clicked and user_input.strip():
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input.strip()})

    # Build messages for API
    api_messages = [{"role": "system", "content": system_prompt}] + [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]

    # Call Groq
    with st.spinner("🤔 Thinking..."):
        try:
            response = client.chat.completions.create(
                model=selected_model,
                messages=api_messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            reply = response.choices[0].message.content
            usage = response.usage
            st.session_state.total_tokens += usage.total_tokens if usage else 0
        except Exception as e:
            reply = f"⚠️ **Error:** {str(e)}\n\nPlease check your API key or try again."

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()
 