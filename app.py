import streamlit as st

import config
from agent import generate_draft, send_approved_email

st.set_page_config(page_title="AI Email Assistant", page_icon="✉️", layout="centered")

st.markdown(
    """
    <style>
        /* Page layout: enough top padding so nothing hides under the header */
        .block-container { max-width: 780px; padding-top: 4.5rem; padding-bottom: 3rem; }
        header[data-testid="stHeader"] { background: transparent; }
        #MainMenu, footer { visibility: hidden; }
        [data-testid="stAppDeployButton"], .stDeployButton { display: none; }

        /* Hero banner */
        .hero {
            background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
            border-radius: 14px;
            padding: 1.6rem 1.8rem;
            margin-bottom: 1.6rem;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.25);
        }
        .hero-title { color: #FFFFFF; font-size: 1.9rem; font-weight: 700; margin: 0; line-height: 1.25; }
        .hero-sub { color: #DBEAFE; font-size: 1rem; margin: 0.4rem 0 0 0; }

        /* Input fields */
        div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 8px !important;
        }
        div[data-baseweb="input"]:focus-within, div[data-baseweb="textarea"]:focus-within {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15) !important;
        }
        label p { font-weight: 600 !important; color: #1E293B !important; }

        /* Buttons */
        div.stButton > button {
            border-radius: 8px;
            font-weight: 600;
            padding: 0.6rem 1rem;
            border: 1px solid #CBD5E1;
        }
        div.stButton > button[kind="primary"] { border: none; }
        div.stButton > button[kind="primary"]:hover { background-color: #1D4ED8; }

        /* Info card */
        .meta-box {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #2563EB;
            border-radius: 10px;
            padding: 0.85rem 1.1rem;
            margin-bottom: 1.1rem;
            font-size: 0.95rem;
            line-height: 1.7;
            color: #0F172A;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] { border-right: 1px solid #E2E8F0; }
    </style>
    """,
    unsafe_allow_html=True,
)

TONES = ["Professional", "Formal", "Friendly", "Polite and respectful", "Short and direct"]

# ---------- Session state ----------
defaults = {
    "stage": "compose",  # compose -> review -> sent
    "inputs": {"sender": "", "receiver": "", "purpose": "", "tone": TONES[0]},
    "draft_subject": "",
    "draft_body": "",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_app():
    st.session_state.stage = "compose"
    st.session_state.inputs = {"sender": "", "receiver": "", "purpose": "", "tone": TONES[0]}
    st.session_state.draft_subject = ""
    st.session_state.draft_body = ""


def make_draft() -> bool:
    """Call the agent and store the draft. Returns True on success."""
    data = st.session_state.inputs
    try:
        with st.spinner("Writing your email..."):
            draft = generate_draft(data["sender"], data["receiver"], data["purpose"], data["tone"])
    except ValueError as e:
        st.error(str(e))
        return False
    except Exception as e:
        st.error(f"Could not generate the draft: {e}")
        return False
    st.session_state.draft_subject = draft["subject"]
    st.session_state.draft_body = draft["body"]
    return True


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### ⚙️ Settings status")
    missing = config.get_missing_settings()
    if missing:
        st.error("Missing in .env:\n\n" + "\n".join(f"- {m}" for m in missing))
    else:
        st.success("All settings loaded")
    st.caption(f"Model: `{config.GROQ_MODEL}`")
    st.caption(f"Sending via: `{config.SMTP_USERNAME or 'not set'}`")
    st.divider()
    st.caption(
        "Emails are sent from the account in your .env file. "
        "The sender address you enter is used as the Reply-To address."
    )

# ---------- Header ----------
st.markdown(
    """
    <div class="hero">
        <p class="hero-title">✉️ AI Email Assistant</p>
        <p class="hero-sub">Describe why you are writing. The AI drafts it, you review it, then it is sent.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Screen 1: Compose ----------
if st.session_state.stage == "compose":
    saved = st.session_state.inputs

    sender = st.text_input("Sender email", value=saved["sender"], placeholder="you@example.com")
    receiver = st.text_input("Receiver email", value=saved["receiver"], placeholder="manager@company.com")
    tone = st.selectbox("Tone", TONES, index=TONES.index(saved["tone"]))
    purpose = st.text_area(
        "Purpose of the email",
        value=saved["purpose"],
        height=150,
        placeholder="Example: Request 2 days of leave next week for a family event.",
    )

    if st.button("Generate Draft", type="primary", use_container_width=True):
        if config.get_missing_settings():
            st.error("Some settings are missing. Check the sidebar and your .env file.")
        elif not sender.strip() or not receiver.strip() or not purpose.strip():
            st.warning("Please fill in all three fields.")
        else:
            st.session_state.inputs = {
                "sender": sender.strip(),
                "receiver": receiver.strip(),
                "purpose": purpose.strip(),
                "tone": tone,
            }
            if make_draft():
                st.session_state.stage = "review"
                st.rerun()

# ---------- Screen 2: Review ----------
elif st.session_state.stage == "review":
    data = st.session_state.inputs

    st.subheader("Review your draft")
    st.markdown(
        f'<div class="meta-box"><b>From (reply-to):</b> {data["sender"]}<br>'
        f'<b>To:</b> {data["receiver"]}</div>',
        unsafe_allow_html=True,
    )

    st.text_input("Subject", key="draft_subject")
    st.text_area("Email body", key="draft_body", height=320)
    st.caption("You can edit the subject and body above before sending.")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("✅ Approve & Send", type="primary", use_container_width=True):
            subject = st.session_state.draft_subject.strip()
            body = st.session_state.draft_body.strip()
            if not subject or not body:
                st.warning("Subject and body cannot be empty.")
            else:
                with st.spinner("Sending email..."):
                    result = send_approved_email(data["sender"], data["receiver"], subject, body)
                if result.get("success"):
                    st.session_state.stage = "sent"
                    st.rerun()
                else:
                    st.error(f"Email was not sent: {result.get('error', 'Unknown error')}")

    with col2:
        if st.button("🔄 Regenerate", use_container_width=True):
            if make_draft():
                st.rerun()

    with col3:
        if st.button("⬅️ Edit details", use_container_width=True):
            st.session_state.stage = "compose"
            st.rerun()

# ---------- Screen 3: Sent ----------
elif st.session_state.stage == "sent":
    data = st.session_state.inputs
    st.success("✅ Email sent successfully!")
    st.markdown(
        f'<div class="meta-box"><b>To:</b> {data["receiver"]}<br>'
        f'<b>Subject:</b> {st.session_state.draft_subject}</div>',
        unsafe_allow_html=True,
    )
    if st.button("Write another email", type="primary", use_container_width=True):
        reset_app()
        st.rerun()