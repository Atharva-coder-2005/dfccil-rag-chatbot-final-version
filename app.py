import streamlit as st

from utils.ingestion import IngestionPipeline
from rag_backend import RAGBackend


# --------------------------------------------------
# Page Config
# --------------------------------------------------

st.set_page_config(

    page_title="Railway RAG Assistant",

    page_icon="📚",

    layout="wide"

)


# --------------------------------------------------
# Session State
# --------------------------------------------------

if "rag" not in st.session_state:

    st.session_state.rag = RAGBackend()

if "ingestion" not in st.session_state:

    st.session_state.ingestion = IngestionPipeline()

if "uploaded" not in st.session_state:

    st.session_state.uploaded = False


# --------------------------------------------------
# Title
# --------------------------------------------------

st.title("📚 Railway RAG Assistant")

st.markdown(

    "Upload Railway Documents and ask questions."

)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.header("📄 Upload Document")

    uploaded_pdf = st.file_uploader(

        "Choose PDF",

        type=["pdf"]

    )

    department = st.text_input(

        "Department",

        placeholder="Example : HR"

    )

    upload_button = st.button(

        "Upload PDF",

        use_container_width=True

    )


# ==================================================
# Upload Logic
# ==================================================

if upload_button:

    if uploaded_pdf is None:

        st.error(

            "Please select a PDF."

        )

    else:

        import os

        os.makedirs(

            "./uploaded_docs",

            exist_ok=True

        )

        save_path = os.path.join(

            "./uploaded_docs",

            uploaded_pdf.name

        )

        with open(

            save_path,

            "wb"

        ) as f:

            f.write(

                uploaded_pdf.getbuffer()

            )

        with st.spinner(

            "Processing PDF..."

        ):

            result = st.session_state.ingestion.ingest_documents(

                [

                    {

                        "pdf_path": save_path,

                        "department": department

                    }

                ]

            )

        st.session_state.uploaded = True

        status = result[0]["status"]

        if status == "success":

            st.success(

                "PDF Uploaded Successfully."

            )

        elif status == "duplicate":

            st.info(

                "This PDF is already present in the database."

            )

        else:

            st.error(

                result[0]["message"]

            )
# ==================================================
# Query Interface
# ==================================================

st.divider()

st.header("💬 Ask Questions")

query = st.text_input(

    "Enter your question",

    placeholder="Example : What is leave policy?"

)
query_department = st.selectbox(

    "Search Department",

    [

        "All",

        "HR",

        "Finance",

        "Civil",

        "Electrical",

        "Mechanical",

        "Operations",

        "Signal",

        "Stores",

        "IT"

    ]

)

ask_button = st.button(

    "Ask",

    use_container_width=True

)


# ==================================================
# Retrieval
# ==================================================

if ask_button:

    if query.strip() == "":

        st.warning(

            "Please enter a question."

        )

    else:

        selected_department = None

        if query_department != "All":

            selected_department = query_department

        with st.spinner(

            "Searching..."

        ):

            response = st.session_state.rag.retrieve(

                query=query,

                department=selected_department

            )

        st.session_state.response = response
# ==================================================
# Display Results
# ==================================================

if "response" in st.session_state:

    response = st.session_state.response

    st.divider()

    st.subheader("📄 Retrieved Information")

    if response["context"] == "":

        st.warning(

            "No relevant information found."

        )

    else:
        # ==================================================
        # Retrieved Sources
        # ==================================================

        st.subheader("📚 Sources")

        results = response["results"]

        if len(results) == 0:

            st.warning(

                "No sources found."

            )

        else:

            source_map = {}

            for result in results:

                source = result.metadata["source_file"]

                page = result.metadata["page"]

                if source not in source_map:

                    source_map[source] = set()

                source_map[source].add(page)

            for source, pages in source_map.items():

                with st.container(border=True):

                    st.markdown(

                        f"**📄 {source}**"

                    )

                    st.write(

                        "Pages :",

                        ", ".join(

                            map(

                                str,

                                sorted(pages)

                            )

                        )

                    )
            # ==================================================
            # Expandable Context
            # ==================================================

            with st.expander(

                "📖 View Retrieved Context",

                expanded=False

            ):

                st.text(

                    response["context"]

                )
            # ==================================================
            # Retrieved Chunks
            # ==================================================

            with st.expander(

                "🔍 Retrieved Chunks",

                expanded=False

            ):

                for i, result in enumerate(

                    results,

                    1

                ):

                    st.markdown(

                        f"### Chunk {i}"

                    )

                    st.write(

                        f"**Source :** {result.metadata['source_file']}"

                    )

                    st.write(

                        f"**Page :** {result.metadata['page']}"

                    )

                    st.write(

                        result.text

                    )

                    st.divider()