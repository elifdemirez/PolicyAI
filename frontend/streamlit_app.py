import requests
import streamlit as st

st.set_page_config(page_title="PolicyPilot AI", layout="wide")

st.title("PolicyPilot AI")
st.caption("Enterprise RAG + Agentic Workflow Assistant with KVKK Guardrails")

API_URL = st.sidebar.text_input("Backend URL", "http://localhost:8000/api")

page = st.sidebar.radio(
    "Sayfa",
    ["Ask PolicyPilot", "Documents", "Monitoring Dashboard"]
)

if page == "Ask PolicyPilot":
    st.subheader("Soru Sor")
    question = st.text_area("Sorun", placeholder="Eksik evrakla gelen başvuru nasıl yönetilir?")
    top_k = st.slider("Top K", 1, 10, 5)

    if st.button("Sor", type="primary"):
        if not question.strip():
            st.warning("Lütfen bir soru yaz.")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/ask",
                    json={"question": question, "top_k": top_k},
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()

                st.markdown("### Cevap")
                st.write(data.get("answer"))

                st.markdown("### Kaynaklar")
                sources = data.get("sources", [])
                if sources:
                    st.json(sources)
                else:
                    st.info("Henüz kaynak yok. RAG pipeline sonraki adımda bağlanacak.")

                col1, col2, col3 = st.columns(3)
                col1.metric("Risk", data.get("risk_level", "unknown"))
                col2.metric("Human Approval", str(data.get("requires_human_approval", False)))
                col3.metric("Confidence", data.get("confidence", "low"))

            except Exception as exc:
                st.error(f"Backend'e ulaşılamadı: {exc}")

elif page == "Documents":
    st.subheader("Dokümanlar")
    try:
        response = requests.get(f"{API_URL}/documents", timeout=10)
        response.raise_for_status()
        st.json(response.json())
    except Exception as exc:
        st.error(f"Doküman listesi alınamadı: {exc}")

else:
    st.subheader("Monitoring Dashboard")
    st.info("SQLite logging ve metrikler 14-15. adımlarda eklenecek.")
