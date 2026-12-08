
import streamlit as st
from pathlib import Path
from src.qa_pipeline import generate_answer


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="Nepal Election Assistant",
    page_icon="🗳️",
    layout="centered",
    initial_sidebar_state="expanded"
)


# ==================================================
# PATHS AND REFERENCE DOCUMENTS
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent
PDF_DIR = PROJECT_DIR / "data" / "raw"

SOURCE_DOCUMENTS = {
    "1618_np_electionmanualPDF_5.pdf": {
        "title": "Resource Manual on Electoral Systems in Nepal",
        "pages": 54
    },
    "2026_Nepal_General Elections FAQs.pdf": {
        "title": "2026 Nepal General Elections FAQs",
        "pages": 10
    },
    "Constitution of Nepal (2nd amd. English)_xf33zb3.pdf": {
        "title": "Constitution of Nepal (Second Amendment)",
        "pages": 202
    },
    "English version- YFD Handbook.pdf": {
        "title": "Youth in Federal Discourse (YFD) Handbook",
        "pages": 173
    }
}


@st.cache_data(show_spinner=False, max_entries=1)
def load_pdf_bytes(pdf_path):
    """Load a PDF only when its download is requested."""
    return Path(pdf_path).read_bytes()


# ==================================================
# CSS
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #ffffff;
}

.block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 5rem;
}

/* Header */

.app-title {
    font-size: 1.8rem;
    font-weight: 700;
    color: #1e293b;
    letter-spacing: -0.7px;
}

.app-subtitle {
    font-size: 0.95rem;
    color: #64748b;
    margin-top: 0.35rem;
    margin-bottom: 2rem;
}

/* Welcome */

.welcome-title {
    font-size: 1.6rem;
    font-weight: 600;
    color: #1e293b;
    margin-top: 4rem;
    text-align: center;
}

.welcome-description {
    color: #64748b;
    text-align: center;
    font-size: 0.95rem;
    line-height: 1.6;
    max-width: 600px;
    margin: 0 auto 2rem auto;
}

/* Suggestion buttons */

.stButton > button {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    background: white;
    color: #334155;
    font-size: 0.88rem;
    font-weight: 500;
    min-height: 58px;
    text-align: left;
    padding: 0.7rem 0.9rem;
}

.stButton > button:hover {
    border-color: #94a3b8;
    background: #f8fafc;
    color: #0f172a;
}

/* Chat */

[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 0.8rem 1rem;
    border: 1px solid #f1f5f9;
    background: #ffffff;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #f8fafc;
    border-right: 1px solid #e2e8f0;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #1e293b;
}

/* Chat input */

[data-testid="stChatInput"] {
    border-radius: 12px;
}

/* Sources */

.source-heading {
    font-size: 0.9rem;
    font-weight: 600;
    color: #334155;
    margin-top: 1rem;
    margin-bottom: 0.5rem;
}

/* Footer */

.footer {
    color: #94a3b8;
    font-size: 0.75rem;
    text-align: center;
    margin-top: 3rem;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SESSION STATE
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "reference_document" not in st.session_state:
    st.session_state.reference_document = None

if "reference_page_label" not in st.session_state:
    st.session_state.reference_page_label = None

if "show_reference_viewer" not in st.session_state:
    st.session_state.show_reference_viewer = False


# ==================================================
# SOURCE DISPLAY
# ==================================================

def get_page_label(result):

    pages = result.get("pages")

    if not pages:
        pages = [result.get("page", "N/A")]

    pages = sorted(set(pages))

    if len(pages) == 1:
        return f"Page {pages[0]}"

    if pages == list(range(pages[0], pages[-1] + 1)):
        return f"Pages {pages[0]}–{pages[-1]}"

    return "Pages " + ", ".join(map(str, pages))


def display_sources(results, message_index):

    if not results:
        return

    st.markdown(
        '<div class="source-heading">📚 Sources</div>',
        unsafe_allow_html=True
    )

    unique_sources = {}

    for result in results:

        key = (
            result["source"],
            get_page_label(result)
        )

        unique_sources[key] = result

    for source_index, (document, page_label) in enumerate(unique_sources):

        col1, col2 = st.columns([5, 2])

        with col1:
            st.caption(f"📄 **{document}** · {page_label}")

        with col2:

            if document in SOURCE_DOCUMENTS:

                if st.button(
                    "Open PDF",
                    key=f"open_source_{message_index}_{source_index}",
                    use_container_width=True
                ):

                    st.session_state.reference_document = document
                    st.session_state.reference_page_label = page_label
                    st.session_state.show_reference_viewer = True

                    st.rerun()

    with st.expander("View retrieved passages"):

        for i, result in enumerate(results, 1):

            st.markdown(f"**Passage {i}**")

            st.caption(
                f"{result['source']} · {get_page_label(result)}"
            )

            if "score" in result:
                st.caption(
                    f"Similarity score: {result['score']:.4f}"
                )

            st.write(result["text"])

            if i < len(results):
                st.divider()


# ==================================================
# QUESTION PROCESSING
# ==================================================

def process_question(question):

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    try:

        answer, results = generate_answer(question)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": results
        })

    except Exception as error:

        print(f"Application error: {error}")

        error_message = (
            "Something went wrong while processing your question. "
            "Please try again."
        )

        st.session_state.messages.append({
            "role": "assistant",
            "content": error_message
        })


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("### 🗳️ Nepal Election Assistant")

    st.caption("AI-powered electoral information assistant")

    st.divider()

    # About

    st.markdown("**About**")

    st.write(
        "Ask questions about Nepal's electoral system, "
        "constitutional provisions, election procedures, "
        "and democratic institutions."
    )

    st.info(
        "This assistant provides information based on its reference "
        "documents. Its responses may be incomplete or inaccurate and "
        "should not be treated as authoritative legal advice."
    )

    st.divider()

    # Knowledge Base

    st.markdown("**Knowledge Base**")

    st.write("📄 4 PDF documents")
    st.write("🧩 606 text chunks")
    st.write("🔍 FAISS semantic search")
    st.write("🤖 Groq language model")

    st.divider()

    # Reference Documents

    st.markdown("### 📚 Reference Documents")

    st.caption(
        "Browse and download the original documents used by the assistant."
    )

    available_documents = [
        filename
        for filename in SOURCE_DOCUMENTS
        if (PDF_DIR / filename).exists()
    ]

    if available_documents:

        selected_document = st.selectbox(
            "Select a document",
            options=["Choose a document"] + available_documents,
            format_func=lambda name: (
                "Choose a document"
                if name == "Choose a document"
                else SOURCE_DOCUMENTS[name]["title"]
            ),
            key="reference_doc_select"
        )

        if selected_document != "Choose a document":

            document_path = PDF_DIR / selected_document

            document_info = SOURCE_DOCUMENTS[selected_document]

            st.caption(
                f"{document_info['pages']} pages"
            )

            if st.button(
                "View document",
                use_container_width=True,
                key="view_selected_document"
            ):

                st.session_state.reference_document = selected_document
                st.session_state.reference_page_label = None
                st.session_state.show_reference_viewer = True

                st.rerun()

            try:

                st.download_button(
                    label="⬇️ Download PDF",
                    data=load_pdf_bytes(str(document_path)),
                    file_name=selected_document,
                    mime="application/pdf",
                    use_container_width=True,
                    key="download_selected_document"
                )

            except Exception as error:

                st.error(f"Could not load PDF: {error}")

    else:

        st.warning(
            "No reference PDFs found in data/raw."
        )

    st.divider()

    # Clear conversation

    if st.button("Clear conversation", use_container_width=True):

        st.session_state.messages = []
        st.session_state.pending_question = None

        st.rerun()

    st.caption("Project prototype")


# ==================================================
# MAIN HEADER
# ==================================================

st.markdown(
    '<div class="app-title">Nepal Election Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="app-subtitle">'
    'Reliable information about Nepal’s electoral system, '
    'grounded in a collection of reference documents.'
    '</div>',
    unsafe_allow_html=True
)


# ==================================================
# PDF VIEWER
# ==================================================

if st.session_state.show_reference_viewer:

    selected_pdf = st.session_state.reference_document

    if selected_pdf and selected_pdf in SOURCE_DOCUMENTS:

        pdf_path = PDF_DIR / selected_pdf

        st.divider()

        viewer_col1, viewer_col2 = st.columns([5, 1])

        with viewer_col1:

            st.subheader("📖 Reference Document")

            st.write(
                SOURCE_DOCUMENTS[selected_pdf]["title"]
            )

            if st.session_state.reference_page_label:

                st.info(
                    f"Relevant citation: "
                    f"{st.session_state.reference_page_label}. "
                    "Use the PDF viewer controls to navigate to that page."
                )

        with viewer_col2:

            if st.button("✖ Close", key="close_pdf_viewer"):

                st.session_state.show_reference_viewer = False
                st.session_state.reference_document = None
                st.session_state.reference_page_label = None

                st.rerun()

        if pdf_path.exists():

            if hasattr(st, "pdf"):

                try:

                    st.pdf(
                        str(pdf_path),
                        height=750,
                        key=f"pdf_viewer_{selected_pdf}"
                    )

                except Exception as error:

                    st.error(
                        "Unable to display this PDF. "
                        "Make sure the Streamlit PDF extra is installed."
                    )

                    st.code('pip install "streamlit[pdf]"')

                    print(f"PDF viewer error: {error}")

            else:

                st.warning(
                    "The PDF viewer dependency is not installed."
                )

                st.code('pip install "streamlit[pdf]"')

        else:

            st.error(
                f"PDF file not found: {pdf_path}"
            )

        st.divider()


# ==================================================
# WELCOME SCREEN
# ==================================================

if not st.session_state.messages:

    st.markdown(
        '<div class="welcome-title">'
        'What would you like to know?'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="welcome-description">'
        'Explore election procedures, the Constitution of Nepal, '
        'the Election Commission, electoral systems, and voter rights.'
        '</div>',
        unsafe_allow_html=True
    )

    suggestions = [
        "What are the responsibilities of the Election Commission?",
        "How is the President of Nepal elected?",
        "What is proportional representation?",
        "What activities are prohibited during elections?"
    ]

    col1, col2 = st.columns(2)

    with col1:

        if st.button(suggestions[0], use_container_width=True):
            st.session_state.pending_question = suggestions[0]

        if st.button(suggestions[2], use_container_width=True):
            st.session_state.pending_question = suggestions[2]

    with col2:

        if st.button(suggestions[1], use_container_width=True):
            st.session_state.pending_question = suggestions[1]

        if st.button(suggestions[3], use_container_width=True):
            st.session_state.pending_question = suggestions[3]


# ==================================================
# CHAT HISTORY
# ==================================================

for message_index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant" and "sources" in message:

            display_sources(
                message["sources"],
                message_index
            )


# ==================================================
# CHAT INPUT
# ==================================================

question = st.chat_input(
    "Ask about Nepal's electoral system..."
)

if question:

    with st.spinner("Searching the knowledge base..."):

        process_question(question)

    st.rerun()

elif st.session_state.pending_question:

    question = st.session_state.pending_question
    st.session_state.pending_question = None

    with st.spinner("Searching the knowledge base..."):

        process_question(question)

    st.rerun()


# ==================================================
# FOOTER
# ==================================================

st.markdown(
    '<div class="footer">'
    'Powered by FAISS · Sentence Transformers · Groq'
    '</div>',
    unsafe_allow_html=True
)
