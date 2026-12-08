
import re
import streamlit as st
from groq import Groq

from modules.pdf_reader import extract_file, split_into_chunks
from modules.study_tools import generate_study_content

from modules.storage import (
    get_notes,
    add_note,
    delete_note,
    get_chat_history,
    save_chat_history,
    clear_chat_history
)

from modules.document_storage import (
    save_uploaded_documents,
    get_saved_documents,
    delete_saved_document
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI NotebookLM",
    page_icon="📚",
    layout="wide"
)


# ==========================================
# 2. DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: white;
}

h1, h2, h3 {
    color: white;
}

section[data-testid="stSidebar"] {
    background-color: #202638;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. GROQ CONNECTION
# ==========================================

try:
    api_key = st.secrets["GROQ_API_KEY"]
    client = Groq(api_key=api_key)
    api_ready = True

except Exception:
    client = None
    api_ready = False


# ==========================================
# 4. SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = get_chat_history()

if "studio_result" not in st.session_state:
    st.session_state.studio_result = None

if "studio_task" not in st.session_state:
    st.session_state.studio_task = None


# ==========================================
# 5. SIDEBAR
# ==========================================

st.sidebar.title("📚 AI NotebookLM")

st.sidebar.caption(
    "Your Personal AI Research Assistant"
)

st.sidebar.divider()

notebook_name = st.sidebar.text_input(
    "Notebook Name",
    value="My First Notebook"
)

uploaded_files = st.sidebar.file_uploader(
    "Upload PDF or TXT documents",
    type=["pdf", "txt"],
    accept_multiple_files=True
)


# ==========================================
# 6. SAVE NEW UPLOADS
# ==========================================

if uploaded_files:

    try:
        save_uploaded_documents(uploaded_files)

    except Exception as e:
        st.sidebar.error(
            f"Document saving error: {e}"
        )


# ==========================================
# 7. LOAD SAVED DOCUMENTS
# ==========================================

saved_documents = get_saved_documents()

documents = []

chunks = []

if saved_documents:

    try:

        for file_path in saved_documents:

            extracted = extract_file(
                file_path.name,
                file_path.read_bytes()
            )

            documents.extend(extracted)

        chunks = split_into_chunks(documents)

    except Exception as e:

        st.error(
            f"Document reading error: {e}"
        )


# ==========================================
# 8. API STATUS
# ==========================================

st.sidebar.divider()

if api_ready:
    st.sidebar.success("Groq API Connected")
else:
    st.sidebar.error("Groq API Not Connected")

st.sidebar.caption("Powered by Groq + Streamlit")


# ==========================================
# 9. DOCUMENT LIBRARY
# ==========================================

st.sidebar.divider()

st.sidebar.subheader("📁 My Document Library")

st.sidebar.caption(
    f"{len(saved_documents)} saved document(s)"
)

for file_path in saved_documents:

    with st.sidebar.expander(
        f"📄 {file_path.name}"
    ):

        st.write(
            f"Size: {file_path.stat().st_size / 1024:.1f} KB"
        )

        if st.button(
            "🗑️ Delete Document",
            key=f"delete_doc_{file_path.name}"
        ):

            if delete_saved_document(file_path.name):

                st.sidebar.success(
                    "Document deleted."
                )

                st.rerun()


if not saved_documents:

    st.sidebar.info(
        "No saved documents yet. Upload a PDF or TXT file."
    )


# ==========================================
# 10. MAIN PAGE
# ==========================================

st.title("📚 AI Research Notebook")

st.write(
    "Upload documents, ask questions and generate "
    "study materials using AI."
)

st.divider()

st.subheader("📄 Your Saved Sources")


if saved_documents:

    for file_path in saved_documents:

        st.write(
            f"📄 {file_path.name}"
        )

    st.success(
        f"{len(saved_documents)} document(s) saved permanently."
    )

    st.caption(
        "Storage location: data/sources/"
    )

else:

    st.info(
        "Upload a PDF or TXT document to get started."
    )


# ==========================================
# 11. DOCUMENT SEARCH
# ==========================================

def find_relevant_chunks(question, all_chunks):

    words = set(
        re.findall(
            r"\b[a-zA-Z0-9]{3,}\b",
            question.lower()
        )
    )

    scored = []

    for chunk in all_chunks:

        content = chunk["text"].lower()

        score = sum(
            len(
                re.findall(
                    r"\b" + re.escape(word) + r"\b",
                    content
                )
            )
            for word in words
        )

        if score > 0:
            scored.append((score, chunk))

    scored.sort(
        key=lambda item: item[0],
        reverse=True
    )

    if scored:
        return [
            item[1]
            for item in scored[:5]
        ]

    return all_chunks[:5]


# ==========================================
# 12. CLEAN AI RESPONSE
# ==========================================

def clean_response(text):

    return re.sub(
        r"<br\s*/?>",
        "\n",
        text,
        flags=re.IGNORECASE
    )


# ==========================================
# 13. CHAT WITH DOCUMENTS
# ==========================================

st.divider()

st.subheader("💬 Chat with Your Documents")


for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


question = st.chat_input(
    "Ask a question about your documents..."
)


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    save_chat_history(
        st.session_state.messages
    )

    with st.chat_message("user"):
        st.markdown(question)


    if not api_ready:

        st.error("Groq API is not connected.")

    elif not chunks:

        st.warning(
            "Please upload a PDF or TXT document first."
        )

    else:

        relevant_chunks = find_relevant_chunks(
            question,
            chunks
        )

        context = ""

        for index, chunk in enumerate(
            relevant_chunks,
            start=1
        ):

            context += (
                f"\n[SOURCE {index}: "
                f"{chunk['source']}, "
                f"Page {chunk['page']}]\n"
                f"{chunk['text']}\n"
            )


        system_prompt = f"""
You are an AI research assistant.

Answer using ONLY the supplied document context.

Rules:
1. Do not invent facts.
2. Say when the answer is not available in the documents.
3. Cite exact filenames and page numbers.
4. Explain in simple English.
5. Never invent citations.
6. Do not output HTML tags.
7. Use Markdown formatting.

DOCUMENT CONTEXT:

{context}
"""


        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    response = client.chat.completions.create(

                        model="openai/gpt-oss-20b",

                        messages=[
                            {
                                "role": "system",
                                "content": system_prompt
                            },
                            {
                                "role": "user",
                                "content": question
                            }
                        ],

                        temperature=0.2
                    )

                    answer = clean_response(
                        response.choices[0].message.content
                    )

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    save_chat_history(
                        st.session_state.messages
                    )

                    with st.expander("📚 View Retrieved Sources"):

                        for chunk in relevant_chunks:

                            st.write(
                                f"📄 {chunk['source']} "
                                f"— Page {chunk['page']}"
                            )

                except Exception as e:

                    st.error(
                        f"Groq API Error: {e}"
                    )


# ==========================================
# 14. AI STUDIO
# ==========================================

st.divider()

st.header("🎓 AI Studio")

st.write(
    "Generate study materials from your documents."
)

study_task = st.selectbox(
    "Choose a study tool",
    [
        "Document Summary",
        "Study Guide",
        "Frequently Asked Questions",
        "Quiz Generator",
        "Flashcards"
    ]
)


if st.button(
    "✨ Generate Study Material",
    use_container_width=True
):

    if not api_ready:

        st.error("Groq API is not connected.")

    elif not chunks:

        st.warning("Upload a document first.")

    else:

        task_context = "\n\n".join(
            [
                (
                    f"Source: {chunk['source']}, "
                    f"Page: {chunk['page']}\n"
                    f"{chunk['text']}"
                )
                for chunk in chunks[:20]
            ]
        )

        with st.spinner("Generating study material..."):

            try:

                result = generate_study_content(
                    client,
                    study_task,
                    task_context
                )

                st.session_state.studio_result = (
                    clean_response(result)
                )

                st.session_state.studio_task = study_task

            except Exception as e:

                st.error(
                    f"Generation error: {e}"
                )


if st.session_state.studio_result:

    st.subheader(
        f"📖 {st.session_state.studio_task}"
    )

    st.markdown(
        st.session_state.studio_result
    )

    st.download_button(
        "⬇️ Download Study Material",
        data=st.session_state.studio_result,
        file_name="study_material.md",
        mime="text/markdown"
    )


# ==========================================
# 15. SAVED NOTES
# ==========================================

st.divider()

st.header("📝 My Saved Notes")

note_title = st.text_input(
    "Note Title",
    placeholder="Enter your note title..."
)

note_content = st.text_area(
    "Write Your Notes",
    placeholder="Write your study notes here...",
    height=180
)


if st.button(
    "💾 Save Note",
    use_container_width=True
):

    if not note_title.strip():

        st.warning("Please enter a note title.")

    elif not note_content.strip():

        st.warning("Please write some notes first.")

    else:

        add_note(
            note_title.strip(),
            note_content.strip()
        )

        st.success("Note saved successfully!")

        st.rerun()


saved_notes = get_notes()

st.subheader(
    f"📚 Saved Notes ({len(saved_notes)})"
)


if saved_notes:

    for note in reversed(saved_notes):

        with st.expander(
            f"📝 {note['title']} — {note['created_at']}"
        ):

            st.write(note["content"])

            if st.button(
                "🗑️ Delete Note",
                key=f"delete_note_{note['id']}"
            ):

                delete_note(note["id"])

                st.rerun()

else:

    st.info("You haven't saved any notes yet.")


# ==========================================
# 16. SIDEBAR CONTROLS
# ==========================================

st.sidebar.divider()

if st.sidebar.button(
    "🗑️ Clear Chat",
    use_container_width=True
):

    st.session_state.messages = []

    clear_chat_history()

    st.rerun()


if st.sidebar.button(
    "🗑️ Clear Studio Result",
    use_container_width=True
):

    st.session_state.studio_result = None

    st.session_state.studio_task = None

    st.rerun()


st.sidebar.divider()

st.sidebar.caption(
    "AI NotebookLM | Python + Streamlit + Groq"
)
