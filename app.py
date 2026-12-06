
import html
import streamlit as st
import streamlit.components.v1 as components
from pdf_exporter import generate_study_pdf

from pdf_processor import extract_text
from ai_generator import (
    generate_summary,
    generate_key_points,
    generate_flashcards,
    generate_mcqs
)

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Study-Buddy | AI Learning",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 3. SESSION STATE
# ==========================================

defaults = {
    "study_materials": None,
    "quiz_answers": {},
    "quiz_submitted": False,
    "flashcard_index": 0,
    "quiz_run_id": 0,
    "current_page": "Dashboard"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 4. REUSABLE UI FUNCTIONS
# ==========================================

def page_heading(eyebrow, title, description):
    st.markdown(
        f"""
        <div class="page-eyebrow">{eyebrow}</div>
        <h1 style="font-size:30px; margin-bottom:5px;">
            {title}
        </h1>
        <p style="color:#858BA0; margin-top:0;">
            {description}
        </p>
        """,
        unsafe_allow_html=True
    )


def feature_card(icon, title, description):
    st.markdown(
        f"""
        <div class="feature-card">
            <div class="feature-icon">{icon}</div>
            <div class="feature-title">{title}</div>
            <div class="feature-description">{description}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def require_materials():
    if st.session_state.study_materials is None:
        st.info(
            "Your study workspace is empty. "
            "Go to Dashboard and upload a lecture PDF first."
        )
        return False

    return True


# ==========================================
# 5. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    # -----------------------------------------
    # SIDEBAR STYLING
    # -----------------------------------------

    st.markdown("""
    <style>

    [data-testid="stSidebar"] {
        border-right: 1px solid var(--border-color);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    .sidebar-brand {
        padding: 18px 14px;
        border-radius: 16px;
        background:
            radial-gradient(
                circle at 90% 10%,
                rgba(139,92,246,0.3),
                transparent 40%
            ),
            linear-gradient(
                120deg,
                rgba(91,65,180,0.17),
                rgba(59,130,246,0.08)
            );
        border: 1px solid rgba(139,92,246,0.3);
        margin-bottom: 8px;
    }

    .sidebar-logo {
        font-size: 23px;
        font-weight: 850;
        color: var(--text-color);
        letter-spacing: -0.7px;
    }

    .sidebar-subtitle {
        font-size: 9px;
        font-weight: 750;
        letter-spacing: 1.7px;
        color: #9B7BFF;
        margin-top: 7px;
    }

    .sidebar-section {
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
        color: var(--text-color);
        opacity: 0.65;
        margin: 12px 0 8px 0;
    }

    .sidebar-tool {
        padding: 9px 11px;
        border-radius: 9px;
        margin: 4px 0;
        color: var(--text-color);
        font-size: 13px;
        background: var(--secondary-background-color);
        border: 1px solid var(--border-color);
    }

    .sidebar-status {
        padding: 13px;
        border-radius: 12px;
        background: rgba(139,92,246,0.09);
        border: 1px solid rgba(139,92,246,0.25);
        margin-top: 8px;
    }

    .sidebar-status-title {
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1px;
        color: var(--text-color);
        margin-bottom: 6px;
    }

    .sidebar-status-text {
        font-size: 12px;
        color: var(--text-color);
        opacity: 0.75;
    }

    .sidebar-footer {
        border-top: 1px solid var(--border-color);
        margin-top: 25px;
        padding-top: 15px;
        font-size: 11px;
        line-height: 1.7;
        color: var(--text-color);
        opacity: 0.65;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.4px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        gap: 8px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 10px;
        padding: 8px 10px;
        transition: background 0.2s ease;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(139,92,246,0.10);
    }

    @media (prefers-reduced-motion: reduce) {
        [data-testid="stSidebar"] [data-testid="stRadio"] label {
            transition: none;
        }
    }

    </style>
    """, unsafe_allow_html=True)

    # -----------------------------------------
    # BRANDING
    # -----------------------------------------

    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">
            📚 Study-Buddy
        </div>
        <div class="sidebar-subtitle">
            YOUR AI LEARNING COMPANION
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # -----------------------------------------
    # NAVIGATION
    # -----------------------------------------

    pages = [
        "Dashboard",
        "Study Materials",
        "Flashcards",
        "Quiz & Results"
    ]

    selected_page = st.radio(
        "WORKSPACE NAVIGATION",
        pages,
        key="current_page",
        label_visibility="visible"
    )

    st.divider()

    # -----------------------------------------
    # LEARNING TOOLS
    # -----------------------------------------

    st.markdown(
        '<div class="sidebar-section">✦ YOUR LEARNING TOOLS</div>',
        unsafe_allow_html=True
    )

    tools = [
        ("📝", "AI-generated summaries"),
        ("📌", "Important key points"),
        ("🎴", "Interactive flashcards"),
        ("❓", "MCQ practice quizzes")
    ]

    for icon, tool_name in tools:

        st.markdown(
            f"""
            <div class="sidebar-tool">
                {icon}&nbsp;&nbsp; {tool_name}
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # -----------------------------------------
    # STUDY MATERIAL STATUS
    # -----------------------------------------

    if st.session_state.study_materials is not None:

        st.markdown("""
        <div class="sidebar-status">
            <div class="sidebar-status-title">
                🟢 MATERIALS READY
            </div>
            <div class="sidebar-status-text">
                Your lecture has been processed.
                Start learning whenever you're ready.
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:

        st.markdown("""
        <div class="sidebar-status">
            <div class="sidebar-status-title">
                ⚪ WAITING FOR LECTURE
            </div>
            <div class="sidebar-status-text">
                Upload a PDF from the Dashboard
                to begin your learning session.
            </div>
        </div>
        """, unsafe_allow_html=True)

    # -----------------------------------------
    # FOOTER
    # -----------------------------------------

    st.markdown("""
    <div class="sidebar-footer">
        <strong>Study-Buddy</strong><br>
        AI-Powered Learning Platform<br>
        Made with ❤️ using Python and Streamlit
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# 6. DASHBOARD
# ==========================================

if selected_page == "Dashboard":

    # Neon dashboard styling
    st.markdown("""
    <style>

    .stApp {
        background:
            radial-gradient(ellipse at 85% 5%,
                rgba(139,92,246,0.12), transparent 35%),
            radial-gradient(ellipse at 5% 45%,
                rgba(6,182,212,0.08), transparent 35%),
            var(--background-color);
    }

    .neon-hero {
        position: relative;
        overflow: hidden;
        padding: 42px;
        border-radius: 24px;
        background: linear-gradient(
            120deg,
            #17152E,
            #30205B,
            #49308A
        );
        border: 1px solid rgba(167,139,250,0.35);
        box-shadow: 0 12px 40px rgba(75,45,150,0.18);
        margin-bottom: 30px;
    }

    .neon-hero:before {
        content: "";
        position: absolute;
        width: 250px;
        height: 250px;
        right: -70px;
        top: -100px;
        background: #8B5CF6;
        filter: blur(90px);
        opacity: .55;
    }

    .neon-hero h1 {
        color: #FFFFFF !important;
        font-size: clamp(28px, 4vw, 43px);
        font-weight: 800;
        margin: 14px 0;
        position: relative;
    }

    .neon-hero p {
        color: #E3DDF8 !important;
        font-size: 15px;
        max-width: 620px;
        position: relative;
    }

    .hero-tag {
        color: #C4B5FD;
        font-size: 12px;
        letter-spacing: 2px;
        font-weight: 800;
    }

    .neon-card {
        border: 1px solid var(--border-color);
        background: var(--secondary-background-color);
        border-radius: 17px;
        padding: 22px;
        min-height: 150px;
        transition: transform .25s ease,
                    box-shadow .25s ease,
                    border-color .25s ease;
        margin-bottom: 12px;
    }

    .neon-card:hover {
        transform: translateY(-5px);
        border-color: #8B5CF6;
        box-shadow: 0 10px 28px rgba(139,92,246,.16);
    }

    .neon-card .emoji {
        font-size: 28px;
        margin-bottom: 14px;
    }

    .neon-card h3 {
        color: var(--text-color) !important;
        font-size: 17px;
        margin: 0 0 7px;
    }

    .neon-card p {
        color: var(--text-color) !important;
        opacity: .78;
        font-size: 13px;
        margin: 0;
    }

    .neon-heading {
        color: var(--text-color);
        font-size: 22px;
        font-weight: 800;
        margin: 30px 0 16px;
    }

    .neon-upload {
        border: 1px solid rgba(139,92,246,.4);
        border-radius: 20px;
        padding: 25px;
        background: var(--secondary-background-color);
        box-shadow: 0 8px 30px rgba(139,92,246,.06);
    }

    @media (prefers-reduced-motion: reduce) {
        .neon-card {
            transition: none;
        }

        .neon-card:hover {
            transform: none;
        }
    }

    </style>
    """, unsafe_allow_html=True)

    # Welcome banner
    st.markdown("""
    <div class="neon-hero">
        <div class="hero-tag">✦ YOUR PERSONAL AI LEARNING COMPANION</div>
        <h1>Upgrade the way you learn. ✨</h1>
        <p>
            Transform your lecture notes into intelligent summaries,
            interactive flashcards and personalised quizzes.
            Learn faster with your AI-powered study partner.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Feature heading
    st.markdown(
        '<div class="neon-heading">Explore your learning tools</div>',
        unsafe_allow_html=True
    )

    # Feature cards
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown("""
        <div class="neon-card">
            <div class="emoji">📝</div>
            <h3>AI Summary</h3>
            <p>Understand lengthy lectures in less time.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="neon-card">
            <div class="emoji">📌</div>
            <h3>Key Points</h3>
            <p>Discover the most important concepts.</p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="neon-card">
            <div class="emoji">🎴</div>
            <h3>Flashcards</h3>
            <p>Practise with interactive learning cards.</p>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown("""
        <div class="neon-card">
            <div class="emoji">🏆</div>
            <h3>MCQ Quiz</h3>
            <p>Evaluate your knowledge and progress.</p>
        </div>
        """, unsafe_allow_html=True)

    # Upload section
    st.markdown(
        '<div class="neon-heading">Start a new learning session</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown("### 📂 Upload your lecture PDF")

        st.write(
            "Choose your lecture notes and let Study-Buddy "
            "generate personalised study materials."
        )

        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            key="lecture_uploader"
        )

        if uploaded_file is not None:

            st.success(f"Selected: {uploaded_file.name}")

            st.caption(
                f"File size: {uploaded_file.size:,} bytes"
            )

            if st.button(
                "✨ Generate Study Materials",
                type="primary",
                use_container_width=True
            ):

                try:

                    with st.spinner("Extracting PDF text..."):
                        extracted_text = extract_text(uploaded_file)

                    if not extracted_text.strip():

                        st.warning(
                            "No readable text found in this PDF."
                        )

                    else:

                        with st.spinner(
                            "AI is generating your study materials..."
                        ):

                            summary = generate_summary(extracted_text)
                            key_points = generate_key_points(extracted_text)
                            flashcards = generate_flashcards(extracted_text)
                            mcqs = generate_mcqs(extracted_text)

                        st.session_state.study_materials = {
                            "summary": summary,
                            "key_points": key_points,
                            "flashcards": flashcards,
                            "mcqs": mcqs,
                            "extracted_text": extracted_text,
                            "file_name": uploaded_file.name
                        }

                        st.session_state.quiz_answers = {}
                        st.session_state.quiz_submitted = False
                        st.session_state.flashcard_index = 0
                        st.session_state.quiz_run_id += 1

                        st.success(
                            "Your study materials are ready!"
                        )

                        st.info(
                            "Use the sidebar to explore your generated materials."
                        )

                except Exception as e:

                    st.error(f"Something went wrong: {e}")

    # Generated material statistics
    if st.session_state.study_materials is not None:

        materials = st.session_state.study_materials

        st.markdown(
            '<div class="neon-heading">Your learning session</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f"### 📘 {html.escape(materials['file_name'])}"
        )

        a, b, c, d = st.columns(4)

        with a:
            st.metric("AI Summary", "Ready")

        with b:
            st.metric("Key Points", "Ready")

        with c:
            st.metric(
                "Flashcards",
                len(materials["flashcards"])
            )

        with d:
            st.metric(
                "Quiz Questions",
                len(materials["mcqs"])
            )


# ==========================================
# 7. STUDY MATERIALS PAGE
# ==========================================

elif selected_page == "Study Materials":

    page_heading(
        "YOUR LECTURE",
        "Study Materials",
        "Your AI-generated lecture summary and important concepts."
    )

    if require_materials():

        materials = st.session_state.study_materials

        # -----------------------------------------
        # PAGE STYLING
        # -----------------------------------------

        st.markdown("""
        <style>
        .material-file-card {
            background: linear-gradient(
                120deg,
                rgba(139, 92, 246, 0.14),
                rgba(59, 130, 246, 0.08)
            );
            border: 1px solid rgba(139, 92, 246, 0.35);
            border-radius: 14px;
            padding: 18px 22px;
            margin: 12px 0 24px 0;
        }

        .material-file-label {
            color: var(--text-color);
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1.5px;
            opacity: 0.65;
            margin-bottom: 7px;
        }

        .material-file-name {
            color: var(--text-color);
            font-size: 17px;
            font-weight: 650;
            overflow-wrap: anywhere;
        }

        .material-section-label {
            color: var(--text-color);
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1.4px;
            opacity: 0.65;
            margin-bottom: 5px;
        }

        div[data-baseweb="tab-list"] {
            gap: 10px;
            border-bottom: 1px solid var(--border-color);
        }

        button[data-baseweb="tab"] {
            border-radius: 10px 10px 0 0;
            padding: 12px 18px;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            border-bottom: 3px solid #8B5CF6;
        }

        </style>
        """, unsafe_allow_html=True)

        # -----------------------------------------
        # UPLOADED FILE INFORMATION
        # -----------------------------------------

        safe_file_name = html.escape(materials["file_name"])

        st.markdown(f"""
        <div class="material-file-card">
            <div class="material-file-label">
                CURRENT STUDY MATERIAL
            </div>
            <div class="material-file-name">
                📄 {safe_file_name}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # -----------------------------------------
        # MATERIAL TABS
        # -----------------------------------------

        summary_tab, points_tab, original_tab = st.tabs(
            ["📝 Summary", "📌 Key Points", "📄 Original Text"]
        )

        # SUMMARY TAB
        with summary_tab:

            st.markdown("### 📝 Lecture Summary")
            st.caption(
                "A simplified overview of your uploaded lecture."
            )

            st.divider()

            with st.container(border=True):

                st.markdown(
                    materials["summary"]
                )

        # KEY POINTS TAB
        with points_tab:

            st.markdown("### 📌 Important Key Points")
            st.caption(
                "The important concepts extracted from your lecture."
            )

            st.divider()

            with st.container(border=True):

                st.markdown(
                    materials["key_points"]
                )

        # PDF EXPORT BUTTON 
        st.divider()

        st.markdown("### 📥 Export Your Study Materials")

        pdf_data = generate_study_pdf(
            file_name=materials["file_name"],
            summary=materials["summary"],
            key_points=materials["key_points"]
        )

        st.download_button(
            label="📄 Download Study Materials (PDF)",
            data=pdf_data,
            file_name="Study_Buddy_Study_Materials.pdf",
            mime="application/pdf",
            use_container_width=True
        )

        # ORIGINAL TEXT TAB
        with original_tab:

            st.markdown("### 📄 Extracted PDF Content")
            st.caption(
                "The original text extracted from your uploaded PDF."
            )

            st.divider()

            extracted_text = materials["extracted_text"]

            st.markdown(
                f"**Total characters:** {len(extracted_text):,}"
            )

            st.text_area(
                "Original extracted text",
                value=extracted_text,
                height=450,
                disabled=True
            )

# ==========================================
# 8. FLASHCARDS PAGE
# ==========================================

elif selected_page == "Flashcards":

    page_heading(
        "ACTIVE RECALL",
        "Interactive Flashcards",
        "Strengthen your understanding through active recall and repetition."
    )

    if require_materials():

        cards = st.session_state.study_materials["flashcards"]
        
# -----------------------------------------
# GENERATE NEW FLASHCARDS
# -----------------------------------------

        if st.button(
            "✨ Generate New Flashcards",
            use_container_width=True,
            key="generate_new_flashcards"
        ):

            materials = st.session_state.study_materials

            # Retrieve previously generated flashcard history
            previous_cards = materials.get("flashcard_history", [])

            # Include the currently displayed flashcards
            cards_to_avoid = previous_cards + materials["flashcards"]

            try:
                with st.spinner("✨ Generating a fresh set of flashcards..."):

                    new_cards = generate_flashcards(
                        materials["extracted_text"],
                        previous_cards=cards_to_avoid
                    )

                # Validate the generated response
                if not isinstance(new_cards, list) or len(new_cards) != 10:
                    raise ValueError(
                        "The AI did not generate exactly 10 flashcards. Please try again."
                    )

                # Save the old flashcards in history
                materials["flashcard_history"] = (
                    previous_cards + materials["flashcards"]
                )[-30:]

                # Replace the current flashcards
                materials["flashcards"] = new_cards

                # Reset navigation to the first card
                st.session_state.flashcard_index = 0

                st.success("🎉 A fresh set of flashcards has been generated!")

                st.rerun()

            except Exception as e:
                st.error(f"Unable to generate new flashcards: {e}")


        if cards:

            total_cards = len(cards)

            index = min(
                st.session_state.flashcard_index,
                total_cards - 1
            )

            card = cards[index]

            progress = (index + 1) / total_cards
            percentage = int(progress * 100)

            # -----------------------------------------
            # WORKSPACE STYLING
            # -----------------------------------------

            st.markdown("""
            <style>

            .flash-welcome {
                padding: 22px 25px;
                border-radius: 18px;
                background:
                    radial-gradient(
                        circle at 90% 10%,
                        rgba(139,92,246,0.25),
                        transparent 35%
                    ),
                    linear-gradient(
                        120deg,
                        rgba(91,65,180,0.15),
                        rgba(59,130,246,0.08)
                    );
                border: 1px solid rgba(139,92,246,0.3);
                margin: 15px 0 22px 0;
            }

            .flash-welcome-title {
                font-size: 21px;
                font-weight: 750;
                color: var(--text-color);
                margin-bottom: 5px;
            }

            .flash-welcome-subtitle {
                color: var(--text-color);
                opacity: 0.7;
                font-size: 13px;
            }

            .flash-stat {
                padding: 16px;
                border: 1px solid var(--border-color);
                border-radius: 14px;
                background: var(--secondary-background-color);
                min-height: 105px;
            }

            .flash-stat-label {
                font-size: 11px;
                font-weight: 750;
                letter-spacing: 1.2px;
                opacity: 0.65;
                color: var(--text-color);
            }

            .flash-stat-value {
                font-size: 27px;
                font-weight: 800;
                margin-top: 8px;
                color: var(--text-color);
            }

            .flash-stat-accent {
                color: #9B7BFF;
            }

            .flash-workspace-title {
                font-size: 14px;
                font-weight: 750;
                letter-spacing: 1.5px;
                color: var(--text-color);
                opacity: 0.75;
                margin-bottom: 8px;
            }

            .flash-workspace-hint {
                font-size: 12px;
                color: var(--text-color);
                opacity: 0.6;
                text-align: center;
                margin-top: 12px;
            }

            div[data-testid="stProgressBar"] {
                margin-top: 8px;
                margin-bottom: 12px;
            }

            div[data-testid="stProgressBar"] > div > div {
                background: linear-gradient(
                    90deg,
                    #8B5CF6,
                    #3B82F6
                );
            }

            div.stButton > button {
                border-radius: 12px;
                min-height: 46px;
                font-weight: 700;
                transition: all 0.2s ease;
            }

            div.stButton > button:hover {
                transform: translateY(-2px);
                border-color: #8B5CF6;
                color: #9B7BFF;
                box-shadow: 0 5px 18px rgba(139,92,246,0.15);
            }

            @media (prefers-reduced-motion: reduce) {
                div.stButton > button {
                    transition: none;
                }
            }

            </style>
            """, unsafe_allow_html=True)

            # -----------------------------------------
            # WELCOME SECTION
            # -----------------------------------------

            st.markdown("""
            <div class="flash-welcome">
                <div class="flash-welcome-title">
                    ✦ Your Personal Learning Space
                </div>
                <div class="flash-welcome-subtitle">
                    Recall what you know. Discover what you need to learn.
                </div>
            </div>
            """, unsafe_allow_html=True)

            # -----------------------------------------
            # LEARNING STATISTICS
            # -----------------------------------------

            stat1, stat2, stat3 = st.columns(3)

            with stat1:
                st.markdown(f"""
                <div class="flash-stat">
                    <div class="flash-stat-label">TOTAL CARDS</div>
                    <div class="flash-stat-value">{total_cards}</div>
                </div>
                """, unsafe_allow_html=True)

            with stat2:
                st.markdown(f"""
                <div class="flash-stat">
                    <div class="flash-stat-label">CURRENT CARD</div>
                    <div class="flash-stat-value flash-stat-accent">
                        {index + 1}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with stat3:
                st.markdown(f"""
                <div class="flash-stat">
                    <div class="flash-stat-label">PROGRESS</div>
                    <div class="flash-stat-value">{percentage}%</div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")

            # -----------------------------------------
            # PROGRESS SECTION
            # -----------------------------------------

            progress_left, progress_right = st.columns([3, 1])

            with progress_left:
                st.markdown(
                    "**Learning progress**"
                )

            with progress_right:
                st.markdown(
                    f"<div style='text-align:right;color:#9B7BFF;"
                    f"font-weight:700;'>{index + 1}/{total_cards}</div>",
                    unsafe_allow_html=True
                )

            st.progress(progress)

            st.write("")

            # -----------------------------------------
            # FLASHCARD WORKSPACE
            # -----------------------------------------

            with st.container(border=True):

                st.markdown(
                    "<div class='flash-workspace-title'>"
                    "✧ FLASHCARD STUDIO"
                    "</div>",
                    unsafe_allow_html=True
                )

                st.markdown(
                    "<div class='flash-workspace-hint'>"
                    "Think of your answer before revealing the solution."
                    "</div>",
                    unsafe_allow_html=True
                )

                question = html.escape(card["question"])
                answer = html.escape(card["answer"])

                card_html = """
                <!DOCTYPE html>
                <html>
                <head>
                <meta name="viewport"
                      content="width=device-width, initial-scale=1">

                <style>

                    * {
                        box-sizing: border-box;
                    }

                    body {
                        margin: 0;
                        padding: 12px 5px;
                        font-family: Arial, sans-serif;
                        background: transparent;
                    }

                    .flip-card {
                        width: 100%;
                        height: 330px;
                        perspective: 1500px;
                        cursor: pointer;
                    }

                    .inner {
                        position: relative;
                        width: 100%;
                        height: 100%;
                        transition: transform 0.75s ease;
                        transform-style: preserve-3d;
                    }

                    .flip-card.flipped .inner {
                        transform: rotateY(180deg);
                    }

                    .front, .back {
                        position: absolute;
                        inset: 0;
                        display: flex;
                        flex-direction: column;
                        align-items: center;
                        justify-content: center;
                        text-align: center;
                        padding: 35px;
                        border-radius: 22px;
                        color: white;
                        backface-visibility: hidden;
                        -webkit-backface-visibility: hidden;
                        border: 1px solid rgba(255,255,255,0.25);
                        overflow-y: auto;
                    }

                    .front {
                        background:
                            radial-gradient(
                                circle at 85% 10%,
                                rgba(192,132,252,0.45),
                                transparent 35%
                            ),
                            linear-gradient(
                                135deg,
                                #17113B,
                                #4931A3,
                                #7957E8
                            );

                        box-shadow:
                            0 15px 45px rgba(91,58,190,0.3),
                            inset 0 0 40px rgba(255,255,255,0.06);
                    }

                    .back {
                        background:
                            radial-gradient(
                                circle at 85% 10%,
                                rgba(56,189,248,0.4),
                                transparent 35%
                            ),
                            linear-gradient(
                                135deg,
                                #10243D,
                                #15527B,
                                #2879B6
                            );

                        transform: rotateY(180deg);

                        box-shadow:
                            0 15px 45px rgba(20,100,180,0.25),
                            inset 0 0 40px rgba(255,255,255,0.06);
                    }

                    .symbol {
                        width: 48px;
                        height: 48px;
                        border-radius: 15px;
                        display: flex;
                        justify-content: center;
                        align-items: center;
                        font-size: 25px;
                        background: rgba(255,255,255,0.13);
                        margin-bottom: 18px;
                    }

                    .label {
                        font-size: 11px;
                        font-weight: 800;
                        letter-spacing: 3px;
                        margin-bottom: 22px;
                        color: #DDD6FE;
                    }

                    .back .label {
                        color: #BAE6FD;
                    }

                    .content {
                        font-size: clamp(17px, 2.4vw, 23px);
                        line-height: 1.6;
                        font-weight: 650;
                        max-width: 850px;
                        overflow-wrap: anywhere;
                    }

                    .hint {
                        font-size: 12px;
                        margin-top: 28px;
                        opacity: 0.75;
                    }

                    .flip-card:hover .front,
                    .flip-card:hover .back {
                        border-color: rgba(221,214,254,0.8);
                    }

                    @media (prefers-reduced-motion: reduce) {
                        .inner {
                            transition: none;
                        }
                    }

                </style>
                </head>

                <body>

                <div class="flip-card"
                     role="button"
                     tabindex="0"
                     onclick="this.classList.toggle('flipped')"
                     onkeydown="if(event.key === 'Enter' || event.key === ' '){event.preventDefault();this.classList.toggle('flipped')}">

                    <div class="inner">

                        <div class="front">
                            <div class="symbol">✦</div>
                            <div class="label">QUESTION</div>
                            <div class="content">__QUESTION__</div>
                            <div class="hint">
                                ↻ Click to reveal the answer
                            </div>
                        </div>

                        <div class="back">
                            <div class="symbol">✧</div>
                            <div class="label">ANSWER</div>
                            <div class="content">__ANSWER__</div>
                            <div class="hint">
                                ↻ Click to return to the question
                            </div>
                        </div>

                    </div>
                </div>

                </body>
                </html>
                """.replace("__QUESTION__", question).replace(
                    "__ANSWER__", answer
                )

                components.html(
                    card_html,
                    height=355,
                    scrolling=False
                )

                st.markdown(
                    "<div class='flash-workspace-hint'>"
                    "CLICK THE CARD TO FLIP IT"
                    "</div>",
                    unsafe_allow_html=True
                )

                st.write("")

                # -----------------------------------------
                # NAVIGATION CONTROLS
                # -----------------------------------------

                previous, middle, next_col = st.columns(
                    [1, 2, 1]
                )

                with previous:

                    if st.button(
                        "← Previous",
                        disabled=(index == 0),
                        use_container_width=True
                    ):

                        st.session_state.flashcard_index -= 1
                        st.rerun()

                with middle:

                    st.markdown(
                        f"""
                        <div style="
                            text-align:center;
                            padding-top:13px;
                            font-size:13px;
                            font-weight:750;
                            color:var(--text-color);
                        ">
                            CARD {index + 1} OF {total_cards}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                with next_col:

                    if st.button(
                        "Next →",
                        disabled=(index == total_cards - 1),
                        use_container_width=True
                    ):

                        st.session_state.flashcard_index += 1
                        st.rerun()

            # -----------------------------------------
            # COMPLETION STATE
            # -----------------------------------------

            if index == total_cards - 1:

                st.success(
                    "🎉 You've reached the final flashcard! "
                    "Great work completing this deck."
                )

        else:

            st.info(
                "No flashcards were generated for this lecture."
            )

# ==========================================
# 9. QUIZ PAGE
# ==========================================

elif selected_page == "Quiz & Results":

    page_heading(
        "KNOWLEDGE CHECK",
        "MCQ Practice Quiz",
        "Challenge your understanding and evaluate your learning progress."
    )

    if require_materials():

        questions = st.session_state.study_materials["mcqs"]

        if questions:

            total = len(questions)

            # -----------------------------------------
            # QUIZ PAGE STYLING
            # -----------------------------------------

            st.markdown("""
            <style>

            .quiz-welcome {
                padding: 22px 25px;
                border-radius: 18px;
                background:
                    radial-gradient(
                        circle at 90% 10%,
                        rgba(139,92,246,0.25),
                        transparent 35%
                    ),
                    linear-gradient(
                        120deg,
                        rgba(91,65,180,0.15),
                        rgba(59,130,246,0.08)
                    );
                border: 1px solid rgba(139,92,246,0.3);
                margin: 15px 0 22px 0;
            }

            .quiz-welcome-title {
                font-size: 21px;
                font-weight: 750;
                color: var(--text-color);
                margin-bottom: 5px;
            }

            .quiz-welcome-subtitle {
                color: var(--text-color);
                opacity: 0.7;
                font-size: 13px;
            }

            .quiz-stat {
                padding: 16px;
                border: 1px solid var(--border-color);
                border-radius: 14px;
                background: var(--secondary-background-color);
                min-height: 105px;
            }

            .quiz-stat-label {
                font-size: 11px;
                font-weight: 750;
                letter-spacing: 1.2px;
                opacity: 0.65;
                color: var(--text-color);
            }

            .quiz-stat-value {
                font-size: 27px;
                font-weight: 800;
                margin-top: 8px;
                color: var(--text-color);
            }

            .quiz-accent {
                color: #9B7BFF;
            }

            .quiz-section-label {
                font-size: 13px;
                font-weight: 750;
                letter-spacing: 1.4px;
                color: var(--text-color);
                opacity: 0.75;
                margin: 12px 0;
            }

            .quiz-result-hero {
                padding: 28px;
                border-radius: 20px;
                background:
                    radial-gradient(
                        circle at 90% 10%,
                        rgba(139,92,246,0.45),
                        transparent 35%
                    ),
                    linear-gradient(
                        120deg,
                        #24164d,
                        #4933a4,
                        #6751c9
                    );
                color: white;
                margin: 15px 0 22px 0;
                text-align: center;
            }

            .quiz-result-label {
                font-size: 12px;
                font-weight: 750;
                letter-spacing: 2px;
                color: #ddd6fe;
            }

            .quiz-result-title {
                font-size: 27px;
                font-weight: 800;
                margin: 12px 0 6px 0;
                color: white;
            }

            .quiz-result-subtitle {
                font-size: 13px;
                color: #e5e7eb;
            }

            div[data-testid="stProgressBar"] {
                margin: 10px 0 20px 0;
            }

            div[data-testid="stProgressBar"] > div > div {
                background: linear-gradient(
                    90deg,
                    #8B5CF6,
                    #3B82F6
                );
            }

            div.stButton > button {
                border-radius: 12px;
                min-height: 46px;
                font-weight: 700;
                transition: all 0.2s ease;
            }

            div.stButton > button:hover {
                transform: translateY(-2px);
                border-color: #8B5CF6;
                color: #9B7BFF;
                box-shadow: 0 5px 18px rgba(139,92,246,0.15);
            }

            @media (prefers-reduced-motion: reduce) {
                div.stButton > button {
                    transition: none;
                }
            }

            </style>
            """, unsafe_allow_html=True)

            # =========================================
            # QUIZ IN PROGRESS
            # =========================================

            if not st.session_state.quiz_submitted:

                answered = len(st.session_state.quiz_answers)
                remaining = total - answered
                percentage = (answered / total) * 100

                # -------------------------------------
                # WELCOME BANNER
                # -------------------------------------

                st.markdown("""
                <div class="quiz-welcome">
                    <div class="quiz-welcome-title">
                        ✦ Your Assessment Workspace
                    </div>
                    <div class="quiz-welcome-subtitle">
                        Take your time, analyse each question
                        and select the best answer.
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # -------------------------------------
                # QUIZ STATISTICS
                # -------------------------------------

                stat1, stat2, stat3 = st.columns(3)

                with stat1:
                    st.markdown(f"""
                    <div class="quiz-stat">
                        <div class="quiz-stat-label">TOTAL QUESTIONS</div>
                        <div class="quiz-stat-value">{total}</div>
                    </div>
                    """, unsafe_allow_html=True)

                with stat2:
                    st.markdown(f"""
                    <div class="quiz-stat">
                        <div class="quiz-stat-label">ANSWERED</div>
                        <div class="quiz-stat-value quiz-accent">
                            {answered}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                with stat3:
                    st.markdown(f"""
                    <div class="quiz-stat">
                        <div class="quiz-stat-label">REMAINING</div>
                        <div class="quiz-stat-value">{remaining}</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.write("")

                # -------------------------------------
                # PROGRESS
                # -------------------------------------

                progress_left, progress_right = st.columns([3, 1])

                with progress_left:
                    st.markdown("**Quiz completion**")

                with progress_right:
                    st.markdown(
                        f"<div style='text-align:right;"
                        f"color:#9B7BFF;font-weight:700;'>"
                        f"{percentage:.0f}%</div>",
                        unsafe_allow_html=True
                    )

                st.progress(answered / total)

                st.divider()

                st.markdown(
                    '<div class="quiz-section-label">'
                    '✧ ANSWER THE FOLLOWING QUESTIONS'
                    '</div>',
                    unsafe_allow_html=True
                )

                # -------------------------------------
                # QUESTIONS
                # -------------------------------------

                run_id = st.session_state.quiz_run_id

                for i, mcq in enumerate(questions):

                    with st.container(border=True):

                        question_left, question_right = st.columns([3, 1])

                        with question_left:
                            st.markdown(
                                f"**QUESTION {i + 1}**"
                            )

                        with question_right:

                            if i in st.session_state.quiz_answers:
                                st.markdown(
                                    "<div style='text-align:right;"
                                    "color:#16A34A;font-weight:700;"
                                    "font-size:12px;'>✓ ANSWERED</div>",
                                    unsafe_allow_html=True
                                )
                            else:
                                st.markdown(
                                    "<div style='text-align:right;"
                                    "color:#9B7BFF;font-weight:700;"
                                    "font-size:12px;'>PENDING</div>",
                                    unsafe_allow_html=True
                                )

                        st.markdown(f"### {mcq['question']}")

                        selected_option = st.radio(
                            "Select your answer:",
                            mcq["options"],
                            key=f"quiz_{run_id}_{i}",
                            index=None
                        )

                        if selected_option is not None:
                            st.session_state.quiz_answers[i] = (
                                selected_option
                            )

                # -------------------------------------
                # SUBMISSION
                # -------------------------------------

                st.divider()

                st.markdown(
                    f"**Quiz status:** {answered} of {total} "
                    "questions answered."
                )

                if st.button(
                    "Submit My Quiz  →",
                    type="primary",
                    use_container_width=True
                ):

                    if len(st.session_state.quiz_answers) < total:

                        st.warning(
                            "Please answer all questions before submitting."
                        )

                    else:

                        st.session_state.quiz_submitted = True
                        st.rerun()

            # =========================================
            # QUIZ RESULTS
            # =========================================

            else:

                score = sum(
                    1
                    for i, mcq in enumerate(questions)
                    if st.session_state.quiz_answers.get(i) == mcq["answer"]
                )

                incorrect = total - score
                percentage = (score / total) * 100

                # -------------------------------------
                # RESULT BANNER
                # -------------------------------------

                if percentage >= 80:
                    result_title = "Outstanding Performance!"
                    result_message = "You've demonstrated a strong understanding."

                elif percentage >= 50:
                    result_title = "Good Effort!"
                    result_message = "You're making progress. Keep practising."

                else:
                    result_title = "Keep Learning!"
                    result_message = "Review the explanations and strengthen your concepts."

                st.markdown(f"""
                <div class="quiz-result-hero">
                    <div class="quiz-result-label">
                        ✦ QUIZ COMPLETED ✦
                    </div>
                    <div class="quiz-result-title">
                        {result_title}
                    </div>
                    <div class="quiz-result-subtitle">
                        {result_message}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # -------------------------------------
                # RESULT STATISTICS
                # -------------------------------------

                stat1, stat2, stat3 = st.columns(3)

                with stat1:
                    st.markdown(f"""
                    <div class="quiz-stat">
                        <div class="quiz-stat-label">YOUR SCORE</div>
                        <div class="quiz-stat-value quiz-accent">
                            {score}/{total}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                with stat2:
                    st.markdown(f"""
                    <div class="quiz-stat">
                        <div class="quiz-stat-label">PERCENTAGE</div>
                        <div class="quiz-stat-value">
                            {percentage:.1f}%
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                with stat3:
                    st.markdown(f"""
                    <div class="quiz-stat">
                        <div class="quiz-stat-label">INCORRECT</div>
                        <div class="quiz-stat-value">
                            {incorrect}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                st.write("")

                st.markdown("**Overall performance**")
                st.progress(percentage / 100)

                if percentage >= 80:
                    st.success(
                        "Excellent! You have a strong understanding."
                    )

                elif percentage >= 50:
                    st.info(
                        "Good effort! Keep practising to improve."
                    )

                else:
                    st.warning(
                        "Keep learning. Review the explanations and try again."
                    )

                # -------------------------------------
                # ANSWER REVIEW
                # -------------------------------------

                st.divider()

                st.markdown(
                    '<div class="quiz-section-label">'
                    '✧ REVIEW YOUR ANSWERS'
                    '</div>',
                    unsafe_allow_html=True
                )

                for i, mcq in enumerate(questions):

                    user_answer = st.session_state.quiz_answers.get(i)

                    is_correct = user_answer == mcq["answer"]

                    with st.container(border=True):

                        review_left, review_right = st.columns([3, 1])

                        with review_left:
                            st.markdown(
                                f"**QUESTION {i + 1}**"
                            )

                        with review_right:

                            if is_correct:
                                st.markdown(
                                    "<div style='text-align:right;"
                                    "color:#16A34A;font-weight:750;'>"
                                    "✓ CORRECT</div>",
                                    unsafe_allow_html=True
                                )
                            else:
                                st.markdown(
                                    "<div style='text-align:right;"
                                    "color:#EF4444;font-weight:750;'>"
                                    "✕ INCORRECT</div>",
                                    unsafe_allow_html=True
                                )

                        st.markdown(f"### {mcq['question']}")

                        if is_correct:
                            st.success("You selected the correct answer.")
                        else:
                            st.error("Your selected answer was incorrect.")

                        st.write(
                            f"**Your answer:** {user_answer}"
                        )

                        st.write(
                            f"**Correct answer:** {mcq['answer']}"
                        )

                        st.info(
                            f"**Explanation:** {mcq['explanation']}"
                        )

                
# -----------------------------------------
# GENERATE FRESH QUIZ
# -----------------------------------------

                st.divider()

                if st.button(
                    "↻ Generate New Quiz",
                    type="primary",
                    use_container_width=True
                ):

                    materials = st.session_state.study_materials

                    # Retrieve previous MCQ history
                    previous_mcqs = materials.get("mcq_history", [])

                    # Include the currently completed quiz
                    mcqs_to_avoid = previous_mcqs + materials["mcqs"]

                    try:

                        with st.spinner("✨ Generating a fresh set of MCQs..."):

                            new_mcqs = generate_mcqs(
                                materials["extracted_text"],
                                previous_mcqs=mcqs_to_avoid
                            )

                        # Validate the generated response
                        if not isinstance(new_mcqs, list) or len(new_mcqs) != 10:
                            raise ValueError(
                                "The AI did not generate exactly 10 MCQs. Please try again."
                            )

                        # Save the completed quiz in history
                        materials["mcq_history"] = (
                            previous_mcqs + materials["mcqs"]
                        )[-30:]

                        # Replace the old questions
                        materials["mcqs"] = new_mcqs

                        # Reset quiz state
                        st.session_state.quiz_answers = {}
                        st.session_state.quiz_submitted = False
                        st.session_state.quiz_run_id += 1

                        st.success("🎉 Your new quiz is ready!")

                        st.rerun()

                    except Exception as e:

                        st.error(f"Unable to generate a new quiz: {e}")

# ==========================================
# 10. FOOTER
# ==========================================

st.markdown(
    """
    <div class="footer">
        Made with ❤️ using Python, Streamlit and AI
        <br>
        Study-Buddy · Your Personal Learning Companion
    </div>
    """,
    unsafe_allow_html=True
)
