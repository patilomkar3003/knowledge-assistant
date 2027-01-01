
import streamlit as st
import requests
import uuid
import os 

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Knowledge Assistant",
    page_icon="🧠",
    layout="wide"
)

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

UPLOAD_API = f"{API_BASE_URL}/documents/upload"
DOCUMENT_API = f"{API_BASE_URL}/documents"
CHAT_API = f"{API_BASE_URL}/documents/search"

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())


# --------------------------------------------------
# DARK THEME
# --------------------------------------------------

st.markdown("""
<style>

/* Application background */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #171717;
    color: #eeeeee;
}

/* Top header */
[data-testid="stHeader"] {
    background-color: #171717;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #202020;
    border-right: 1px solid #303030;
}

[data-testid="stSidebar"] > div:first-child {
    background-color: #202020;
}

/* Sidebar buttons */
[data-testid="stSidebar"] button {
    background-color: transparent;
    color: #eeeeee;
    border: 1px solid #3a3a3a;
    border-radius: 8px;
}

[data-testid="stSidebar"] button:hover {
    background-color: #303030;
    border-color: #777777;
}

/* General buttons */
.stButton > button {
    background-color: #292929;
    color: #eeeeee;
    border: 1px solid #414141;
    border-radius: 8px;
}

.stButton > button:hover {
    background-color: #383838;
    border-color: #777777;
    color: white;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: transparent;
    border: none;
}

/* Chat input */
[data-testid="stBottom"] {
    background-color: #171717;
}

[data-testid="stChatInput"] {
    background-color: #242424;
    border: 1px solid #444444;
    border-radius: 12px;
}

[data-testid="stChatInput"] textarea {
    background-color: #242424 !important;
    color: #eeeeee !important;
    caret-color: white;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #999999 !important;
}

/* Text inputs */
.stTextInput input {
    background-color: #242424 !important;
    color: white !important;
    border: 1px solid #444444 !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background-color: #222222;
    border: 1px dashed #555555;
    border-radius: 10px;
    padding: 12px;
}

/* Select boxes */
[data-baseweb="select"] > div {
    background-color: #242424;
    border-color: #444444;
    color: white;
}

/* Headings */
h1, h2, h3 {
    color: #f5f5f5 !important;
}

/* Dividers */
hr {
    border-color: #353535;
}

/* Footer */
footer {
    visibility: hidden;
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 6px;
}

::-webkit-scrollbar-thumb {
    background: #444444;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🧠 Knowledge Assistant")

    st.caption("Your document workspace")

    st.write("")

    page = st.radio(
        "Navigation",
        ["💬 Chat", "📁 Documents"],
        label_visibility="collapsed"
    )

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())

        st.rerun()


# --------------------------------------------------
# CHAT PAGE
# --------------------------------------------------

if page == "💬 Chat":

    # Welcome screen - native Streamlit components only
    if not st.session_state.messages:

        st.write("")
        st.write("")
        st.write("")
        st.write("")
        st.write("")

        col1, col2, col3 = st.columns([1, 3, 1])

        with col2:

            st.markdown(
                "<h1 style='text-align:center;'>🧠</h1>",
                unsafe_allow_html=True
            )

            st.markdown(
                "## How can I help you?",
                text_alignment="center"
            )

            st.caption(
                "Ask questions about your uploaded documents.",
                text_alignment="center"
            )

    # Display previous conversation
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # User input
    prompt = st.chat_input("Message Knowledge Assistant...")

    if prompt:

        # Display user message
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        # Assistant response
        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    payload = {
                        "query": prompt,
                        "thread_id": st.session_state.thread_id
                    }

                    response = requests.post(
                        CHAT_API,
                        json=payload,
                        timeout=60
                    )

                    response.raise_for_status()

                    result = response.json()

                    answer = result.get(
                        "answer",
                        "I couldn't generate an answer."
                    )

                except requests.exceptions.Timeout:

                    answer = "The request timed out. Please try again."

                except requests.exceptions.ConnectionError:

                    answer = (
                        "Unable to connect to the backend. "
                        "Check whether FastAPI is running."
                    )

                except requests.exceptions.RequestException as e:

                    answer = f"Something went wrong: {str(e)}"

                st.markdown(answer)

        # Save assistant response
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })


# --------------------------------------------------
# DOCUMENTS PAGE
# --------------------------------------------------

elif page == "📁 Documents":

    st.markdown("## Documents")

    st.caption("Manage your uploaded documents.")

    st.divider()

    # Upload section
    st.markdown("### Upload document")

    uploaded_file = st.file_uploader(
        "Choose a PDF, DOCX or TXT file",
        type=["pdf", "docx", "txt"]
    )

    if uploaded_file is not None:

        if st.button("Upload document"):

            try:

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type
                    )
                }

                with st.spinner("Uploading document..."):

                    response = requests.post(
                        UPLOAD_API,
                        files=files,
                        timeout=60
                    )

                response.raise_for_status()

                result = response.json()

                st.success(
                    f"Successfully uploaded: {uploaded_file.name}"
                )

                st.json(result)

            except requests.exceptions.RequestException as e:

                st.error(f"Upload failed: {str(e)}")

    st.divider()

    # Uploaded documents
    st.markdown("### Uploaded documents")

    if st.button("↻ Refresh documents"):

        st.rerun()

    try:

        response = requests.get(
            DOCUMENT_API,
            timeout=30
        )

        response.raise_for_status()

        documents = response.json()

        if isinstance(documents, dict):
            documents = documents.get("documents", [])

        if not documents:

            st.info("No documents uploaded yet.")

        else:

            for document in documents:

                document_id = document.get("document_id")

                filename = document.get(
                    "filename",
                    "Unknown file"
                )

                with st.container(border=True):

                    col1, col2 = st.columns([5, 1])

                    with col1:

                        st.markdown(f"**📄 {filename}**")

                        st.caption(
                            f"Document ID: {document_id}"
                        )

                    with col2:

                        if st.button(
                            "Delete",
                            key=f"delete_{document_id}"
                        ):

                            try:

                                delete_response = requests.delete(
                                    f"{DOCUMENT_API}/{document_id}",
                                    timeout=30
                                )

                                delete_response.raise_for_status()

                                st.success("Document deleted.")

                                st.rerun()

                            except requests.exceptions.RequestException as e:

                                st.error(
                                    f"Delete failed: {str(e)}"
                                )

    except requests.exceptions.RequestException as e:

        st.error(
            f"Unable to retrieve documents: {str(e)}"
        )
