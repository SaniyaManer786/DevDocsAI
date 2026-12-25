
import streamlit as st
import requests

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DevDocs AI",
    page_icon="📚",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #f7f8fc;
}

h1, h2, h3 {
    color: #20243a;
}

section[data-testid="stSidebar"] {
    background-color: #eef0f8;
}

.stButton button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

div[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 12px;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "documents" not in st.session_state:
    st.session_state.documents = []

if "active_document_id" not in st.session_state:
    st.session_state.active_document_id = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def fetch_documents():
    """Fetch all uploaded documents from FastAPI."""

    try:
        response = requests.get(
            f"{API_URL}/documents",
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        st.session_state.documents = data.get(
            "documents", []
        )

        return True

    except requests.RequestException as error:
        st.error(f"Could not fetch documents: {error}")
        return False


def upload_document(uploaded_file):
    """Upload a PDF to the backend."""

    try:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "application/pdf"
            )
        }

        response = requests.post(
            f"{API_URL}/upload-pdf",
            files=files,
            timeout=120
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        st.error(f"Upload failed: {error}")
        return None


def delete_document(document_id):
    """Delete a document from the backend."""

    try:
        response = requests.delete(
            f"{API_URL}/documents/{document_id}",
            timeout=15
        )

        response.raise_for_status()

        return True

    except requests.RequestException as error:
        st.error(f"Could not delete document: {error}")
        return False


def ask_question(document_id, question):
    """Send a question to the RAG backend."""

    try:
        response = requests.post(
            f"{API_URL}/ask-document",
            json={
                "document_id": document_id,
                "question": question
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        st.error(f"Could not get an answer: {error}")
        return None


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("📚 DevDocs AI")

    st.caption("AI-powered documentation assistant")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Chat with Documents",
            "Document Management"
        ]
    )

    st.divider()

    # PDF upload

    st.subheader("Upload PDF")

    uploaded_file = st.file_uploader(
        "Choose a PDF document",
        type=["pdf"]
    )

    if st.button("Upload Document", use_container_width=True):

        if uploaded_file is None:
            st.warning("Please select a PDF first.")

        else:
            with st.spinner("Uploading and processing PDF..."):

                result = upload_document(uploaded_file)

            if result:

                st.success("Document uploaded successfully!")

                st.session_state.active_document_id = (
                    result.get("document_id")
                )

                st.session_state.chat_history = []

                fetch_documents()

                st.rerun()

    st.divider()

    # Refresh documents

    if st.button("🔄 Refresh Documents", use_container_width=True):
        if fetch_documents():
            st.success("Document list refreshed.")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.title("Welcome to DevDocs AI 👋")

    st.write(
        "Your AI-powered technical documentation assistant. "
        "Upload PDF documents and ask questions using AI."
    )

    # Refresh data when dashboard opens
    fetch_documents()

    documents = st.session_state.documents

    total_documents = len(documents)

    total_chunks = sum(
        doc.get("total_chunks", 0)
        for doc in documents
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Uploaded Documents",
            total_documents
        )

    with col2:
        st.metric(
            "Total Document Chunks",
            total_chunks
        )

    st.divider()

    st.subheader("Getting Started")

    st.info("""
    1. Upload a PDF document using the sidebar.

    2. Open Chat with Documents.

    3. Select an uploaded document.

    4. Ask questions about its content.

    5. Explore AI-generated answers and source chunks.
    """)

    st.divider()

    st.subheader("Recent Documents")

    if documents:

        for doc in documents[:5]:

            st.write(
                f"📄 **{doc['document_id']}**"
            )

            st.caption(
                f"Chunks: {doc.get('total_chunks', 0)}"
            )

    else:
        st.info("No documents uploaded yet.")


# --------------------------------------------------
# CHAT WITH DOCUMENTS
# --------------------------------------------------

elif page == "Chat with Documents":

    st.title("💬 Chat with Documents")

    st.write(
        "Ask questions about your uploaded technical documents."
    )

    # Refresh documents before showing selection
    fetch_documents()

    documents = st.session_state.documents

    if not documents:

        st.warning(
            "No documents available. Upload a PDF from the sidebar first."
        )

    else:

        document_ids = [
            doc["document_id"]
            for doc in documents
        ]

        # Keep selection valid
        if (
            st.session_state.active_document_id
            not in document_ids
        ):
            st.session_state.active_document_id = document_ids[0]

        selected_index = document_ids.index(
            st.session_state.active_document_id
        )

        selected_document = st.selectbox(
            "Select a document",
            document_ids,
            index=selected_index
        )

        # Clear chat when switching documents
        if selected_document != st.session_state.active_document_id:

            st.session_state.active_document_id = selected_document
            st.session_state.chat_history = []

        st.success(
            f"Active document: {selected_document}"
        )

        col1, col2 = st.columns([1, 5])

        with col1:

            if st.button("Clear Chat"):
                st.session_state.chat_history = []
                st.rerun()

        st.divider()

        # Display previous messages

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

                # Display sources for assistant messages
                if message["role"] == "assistant":

                    sources = message.get("sources", [])

                    if sources:

                        with st.expander("📚 View Sources"):

                            for index, source in enumerate(
                                sources, start=1
                            ):

                                st.markdown(
                                    f"**Source {index}**"
                                )

                                st.write(source)

                                st.divider()

        # Chat input

        question = st.chat_input(
            "Ask something about your document..."
        )

        if question:

            # Show user question
            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            # Get AI answer
            with st.chat_message("assistant"):

                with st.spinner("Thinking..."):

                    result = ask_question(
                        selected_document,
                        question
                    )

                if result:

                    answer = result.get(
                        "answer",
                        "No answer received."
                    )

                    sources = result.get("sources", [])

                    st.markdown(answer)

                    if sources:

                        with st.expander("📚 View Sources"):

                            for index, source in enumerate(
                                sources, start=1
                            ):

                                st.markdown(
                                    f"**Source {index}**"
                                )

                                st.write(source)

                                st.divider()

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                else:

                    st.error("Unable to generate an answer.")

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": "Sorry, I could not generate an answer.",
                        "sources": []
                    })


# --------------------------------------------------
# DOCUMENT MANAGEMENT
# --------------------------------------------------

elif page == "Document Management":

    st.title("📁 Document Management")

    st.write(
        "View and manage your uploaded PDF documents."
    )

    fetch_documents()

    documents = st.session_state.documents

    st.metric(
        "Total Documents",
        len(documents)
    )

    st.divider()

    if not documents:

        st.info("No documents available.")

    else:

        for doc in documents:

            document_id = doc["document_id"]

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.markdown(
                        f"**📄 {document_id}**"
                    )

                    st.caption(
                        f"Total chunks: {doc.get('total_chunks', 0)}"
                    )

                with col2:

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{document_id}"
                    ):

                        if delete_document(document_id):

                            st.success(
                                "Document deleted successfully."
                            )

                            if (
                                st.session_state.active_document_id
                                == document_id
                            ):

                                st.session_state.active_document_id = None

                                st.session_state.chat_history = []

                            fetch_documents()

                            st.rerun()
