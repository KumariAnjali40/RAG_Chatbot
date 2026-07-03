import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(page_title="AI Assistant", page_icon="🤖", layout="wide")

tab1, tab2 = st.tabs(["📄 PDF Chat", "🗄️ Database Chat"])


# ── TAB 1: PDF RAG Chat ────────────────────────────────────────────────
with tab1:
    st.title("Chat with your PDFs")
    st.caption("Upload PDF documents and ask questions about them")

    if "pdf_messages" not in st.session_state:
        st.session_state.pdf_messages = []

    with st.sidebar:
        st.header("Upload Documents")
        uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

        if uploaded_file:
            with st.spinner("Processing..."):
                try:
                    response = requests.post(
                        f"{API_URL}/upload",
                        files={"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    )
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"{data['message']} ({data['chunks']} chunks)")
                    else:
                        st.error(response.json().get("detail", "Upload failed"))
                except Exception:
                    st.error("Cannot connect to backend.")

        st.divider()

        try:
            docs = requests.get(f"{API_URL}/documents", timeout=2).json()["documents"]
            if docs:
                st.subheader("Uploaded Files")
                for doc in docs:
                    st.write(f"📄 {doc}")
            else:
                st.info("No documents uploaded yet")
        except Exception:
            st.warning("Backend not connected")

        st.divider()
        if st.button("Clear All Documents", use_container_width=True):
            try:
                requests.post(f"{API_URL}/clear")
                st.session_state.pdf_messages = []
                st.rerun()
            except Exception:
                st.error("Could not clear")

    for msg in st.session_state.pdf_messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg.get("sources"):
                with st.expander("View Sources"):
                    for i, s in enumerate(msg["sources"], 1):
                        st.caption(f"Source {i} — Page {s['page']}")
                        st.info(s["content"])

    if question := st.chat_input("Ask about your documents..."):
        st.session_state.pdf_messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    res = requests.post(f"{API_URL}/chat", json={"question": question}, timeout=60).json()
                    answer = res["answer"]
                    sources = res.get("sources", [])
                    st.write(answer)
                    if sources:
                        with st.expander("View Sources"):
                            for i, s in enumerate(sources, 1):
                                st.caption(f"Source {i} — Page {s['page']}")
                                st.info(s["content"])
                    st.session_state.pdf_messages.append({"role": "assistant", "content": answer, "sources": sources})
                except Exception as e:
                    st.error(f"Error: {e}")


# ── TAB 2: MongoDB DB Chat ─────────────────────────────────────────────
with tab2:
    st.title("Chat with your Database")
    st.caption("Ask questions about your MongoDB data in plain English")

    if "db_messages" not in st.session_state:
        st.session_state.db_messages = []

    # Overview stats
    try:
        overview = requests.get(f"{API_URL}/db/overview", timeout=5).json()
        if "error" not in overview:
            col1, col2, col3, col4, col5, col6 = st.columns(6)
            col1.metric("Total Users", overview.get("total_users", 0))
            col2.metric("Creators", overview.get("total_creators", 0))
            col3.metric("Buyers", overview.get("total_buyers", 0))
            col4.metric("KYC Approved", overview.get("kyc_approved", 0))
            col5.metric("Active SaaS", overview.get("active_saas", 0))
            col6.metric("Flagged", overview.get("flagged_users", 0))
            st.divider()
    except Exception:
        st.warning("Could not load database overview. Make sure MONGODB_URI is set in .env")

    # Collections explorer
    col_left, col_right = st.columns([1, 2])
    with col_left:
        with st.expander("Browse Collections"):
            try:
                cols_data = requests.get(f"{API_URL}/db/collections", timeout=5).json().get("collections", [])
                for c in cols_data:
                    st.write(f"**{c['name']}** — {c['count']:,} docs, {c['fields']} fields")
            except Exception:
                st.info("Could not load collections")

    with col_right:
        with st.expander("Sample questions you can ask"):
            st.markdown("""
- How many creators are there?
- How many users have KYC approved?
- Show me the top 5 users by email
- How many users signed up this month?
- What is the total amount transacted?
- How many users are flagged?
- Show me users where isCreator is true and kycApproved is true
- How many bank accounts are there?
- Show me all stripe invoices
- How many affiliate users are there?
            """)

    # Chat history
    for msg in st.session_state.db_messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg.get("query"):
                with st.expander("MongoDB Query Used"):
                    st.code(msg["query"], language="javascript")
            if msg.get("results") and len(msg["results"]) > 0:
                with st.expander(f"Raw Results ({msg.get('total', 0)} records)"):
                    st.json(msg["results"][:10])

    if question := st.chat_input("Ask anything about your database..."):
        st.session_state.db_messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("Querying database..."):
                try:
                    res = requests.post(f"{API_URL}/db/chat", json={"question": question}, timeout=90).json()
                    answer = res.get("answer", "No answer")
                    st.write(answer)
                    if res.get("collections_searched"):
                        st.caption(f"Collections searched: {', '.join(res['collections_searched'])}")
                    if res.get("query"):
                        with st.expander("MongoDB Query Used"):
                            st.code(res["query"], language="javascript")
                    if res.get("results"):
                        with st.expander(f"Raw Results ({res.get('total', 0)} records)"):
                            st.json(res["results"][:10])
                    st.session_state.db_messages.append({
                        "role": "assistant",
                        "content": answer,
                        "query": res.get("query", ""),
                        "results": res.get("results", []),
                        "total": res.get("total", 0)
                    })
                except Exception as e:
                    st.error(f"Error: {e}")
