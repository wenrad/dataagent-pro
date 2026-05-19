import streamlit as st
import asyncio
import concurrent.futures
from agent import run_agent
from pipeline import run_pipeline

st.set_page_config(
    page_title="DataAgent Pro",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CSS Custom ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

* { box-sizing: border-box; }

.stApp {
    background: #0a0a0f;
    font-family: 'DM Sans', sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem; max-width: 1400px; }

/* Hero Header */
.hero {
    background: linear-gradient(135deg, #0a0a0f 0%, #0d1117 50%, #0a0a0f 100%);
    border: 1px solid #1e2530;
    border-radius: 16px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(ellipse at 30% 50%, rgba(0, 255, 163, 0.05) 0%, transparent 60%),
                radial-gradient(ellipse at 70% 50%, rgba(0, 150, 255, 0.05) 0%, transparent 60%);
    pointer-events: none;
}
.hero-title {
    font-family: 'Space Mono', monospace;
    font-size: 3.5rem;
    font-weight: 700;
    color: #ffffff;
    margin: 0;
    letter-spacing: -0.02em;
}
.hero-title span {
    background: linear-gradient(90deg, #00ffa3, #0096ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-sub {
    color: #4a5568;
    font-size: 1.1rem;
    margin-top: 0.5rem;
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.05em;
}
.badge {
    display: inline-block;
    background: rgba(0, 255, 163, 0.1);
    border: 1px solid rgba(0, 255, 163, 0.3);
    color: #00ffa3;
    font-family: 'Space Mono', monospace;
    font-size: 0.85rem;
    padding: 0.3rem 0.8rem;
    border-radius: 4px;
    margin-right: 0.5rem;
    letter-spacing: 0.1em;
}
.badge-blue {
    background: rgba(0, 150, 255, 0.1);
    border-color: rgba(0, 150, 255, 0.3);
    color: #0096ff;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #0d1117;
    border-radius: 12px;
    padding: 4px;
    border: 1px solid #1e2530;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #4a5568;
    font-family: 'Space Mono', monospace;
    font-size: 0.95rem;
    border-radius: 8px;
    padding: 0.7rem 1.8rem;
    letter-spacing: 0.05em;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #00ffa3, #0096ff) !important;
    color: #0a0a0f !important;
    font-weight: 700;
}

/* Cards */
.card {
    background: #0d1117;
    border: 1px solid #1e2530;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.card:hover { border-color: #2d3748; }

.card-title {
    font-family: 'Space Mono', monospace;
    font-size: 0.9rem;
    color: #4a5568;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}

/* Source cards */
.source-card {
    background: #0d1117;
    border: 1px solid #1e2530;
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
    transition: all 0.2s;
}
.source-card:hover {
    border-color: #00ffa3;
    transform: translateY(-2px);
}
.source-icon { font-size: 2.5rem; margin-bottom: 0.5rem; }
.source-name {
    font-family: 'Space Mono', monospace;
    font-size: 1rem;
    color: #00ffa3;
    font-weight: 700;
}
.source-desc {
    color: #4a5568;
    font-size: 0.9rem;
    margin-top: 0.3rem;
    line-height: 1.6;
}

/* Metric cards */
.metric-card {
    background: #0d1117;
    border: 1px solid #1e2530;
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
}
.metric-value {
    font-family: 'Space Mono', monospace;
    font-size: 2.5rem;
    font-weight: 700;
    color: #00ffa3;
}
.metric-label {
    color: #4a5568;
    font-size: 0.95rem;
    margin-top: 0.3rem;
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.05em;
}

/* Pipeline flow */
.pipeline-flow {
    background: #0d1117;
    border: 1px solid #1e2530;
    border-radius: 12px;
    padding: 1.8rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.9rem;
    color: #2d3748;
    line-height: 2.2;
    margin-bottom: 1.5rem;
}
.pipeline-flow .highlight { color: #00ffa3; }
.pipeline-flow .highlight-blue { color: #0096ff; }

/* Chat */
.chat-container {
    background: #0d1117;
    border: 1px solid #1e2530;
    border-radius: 12px;
    padding: 1.2rem;
    margin-bottom: 1rem;
    max-height: 450px;
    overflow-y: auto;
}
.chat-msg-user {
    background: rgba(0, 150, 255, 0.1);
    border: 1px solid rgba(0, 150, 255, 0.2);
    border-radius: 12px 12px 4px 12px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    color: #e2e8f0;
    font-size: 1rem;
    margin-left: 20%;
    line-height: 1.6;
}
.chat-msg-assistant {
    background: rgba(0, 255, 163, 0.05);
    border: 1px solid rgba(0, 255, 163, 0.15);
    border-radius: 12px 12px 12px 4px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    color: #e2e8f0;
    font-size: 1rem;
    margin-right: 20%;
    line-height: 1.6;
}
.chat-label-user {
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem;
    color: #0096ff;
    text-align: right;
    margin-bottom: 0.2rem;
    letter-spacing: 0.1em;
}
.chat-label-assistant {
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem;
    color: #00ffa3;
    margin-bottom: 0.2rem;
    letter-spacing: 0.1em;
}

/* Logs */
.log-container {
    background: #050508;
    border: 1px solid #1e2530;
    border-radius: 8px;
    padding: 1.2rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.9rem;
    color: #4a5568;
    max-height: 250px;
    overflow-y: auto;
    line-height: 1.8;
}
.log-success { color: #00ffa3; }
.log-info { color: #0096ff; }
.log-error { color: #ff4757; }

/* Button */
.stButton > button {
    background: linear-gradient(135deg, #00ffa3, #0096ff) !important;
    color: #0a0a0f !important;
    font-family: 'Space Mono', monospace !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    letter-spacing: 0.1em !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.9rem 2.5rem !important;
    transition: opacity 0.2s !important;
    text-transform: uppercase !important;
}
.stButton > button:hover { opacity: 0.85 !important; }

/* Chat input */
.stChatInput > div {
    background: #0d1117 !important;
    border: 1px solid #1e2530 !important;
    border-radius: 12px !important;
    font-size: 1rem !important;
}

/* Status dot */
.status-dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #00ffa3;
    margin-right: 0.5rem;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}

/* Info text in cards */
.info-tool-name {
    color: #e2e8f0;
    font-size: 1rem;
    font-weight: 500;
}
.info-tool-desc {
    color: #4a5568;
    font-size: 0.85rem;
    margin-top: 0.2rem;
}
.info-example {
    color: #4a5568;
    font-size: 0.9rem;
    line-height: 2.2;
}
</style>
""", unsafe_allow_html=True)

def run_async_in_thread(coro):
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future = executor.submit(lambda: asyncio.run(coro))
        return future.result()

# ── HERO HEADER ──
st.markdown("""
<div class="hero">
    <div class="hero-title">Data<span>Agent</span> Pro</div>
    <div class="hero-sub">// AI-POWERED DATA ENGINEERING PLATFORM</div>
    <div style="margin-top: 1rem;">
        <span class="badge">LANGGRAPH</span>
        <span class="badge">MCP PROTOCOL</span>
        <span class="badge badge-blue">BIGQUERY</span>
        <span class="badge badge-blue">GCP</span>
        <span class="badge">CLAUDE AI</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── TABS ──
tab1, tab2 = st.tabs(["⚡  AGENT CONVERSATIONNEL", "🔄  PIPELINE ETL MULTI-AGENTS"])

# ═══════════════════════════════
# ONGLET 1 : Agent MCP
# ═══════════════════════════════
with tab1:
    col_chat, col_info = st.columns([2, 1])

    with col_info:
        st.markdown("""
        <div class="card">
            <div class="card-title">// OUTILS MCP DISPONIBLES</div>
            <div style="margin-top: 1rem;">
                <div style="display:flex; align-items:center; margin-bottom:1rem;">
                    <span style="font-size:1.5rem; margin-right:0.8rem;">🌤️</span>
                    <div>
                        <div class="info-tool-name">Weather Server</div>
                        <div class="info-tool-desc">API météo temps réel</div>
                    </div>
                </div>
                <div style="display:flex; align-items:center; margin-bottom:1rem;">
                    <span style="font-size:1.5rem; margin-right:0.8rem;">📊</span>
                    <div>
                        <div class="info-tool-name">File Server</div>
                        <div class="info-tool-desc">Analyse fichiers CSV</div>
                    </div>
                </div>
                <div style="display:flex; align-items:center;">
                    <span style="font-size:1.5rem; margin-right:0.8rem;">🗄️</span>
                    <div>
                        <div class="info-tool-name">BigQuery Server</div>
                        <div class="info-tool-desc">Requêtes SQL sur GCP</div>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="card">
            <div class="card-title">// EXEMPLES</div>
            <div style="margin-top:0.8rem;" class="info-example">
                🌤️ Météo à Tokyo ?<br>
                📊 Salaire max dans sample.csv ?<br>
                🗄️ Liste les datasets BigQuery
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_chat:
        st.markdown("""
        <div style="display:flex; align-items:center; margin-bottom:1rem;">
            <span class="status-dot"></span>
            <span style="font-family:'Space Mono',monospace; font-size:0.85rem; color:#4a5568; letter-spacing:0.1em;">AGENT ONLINE // MCP PROTOCOL ACTIF</span>
        </div>
        """, unsafe_allow_html=True)

        if "messages" not in st.session_state:
            st.session_state.messages = []

        chat_html = '<div class="chat-container">'
        if not st.session_state.messages:
            chat_html += '<div style="text-align:center; color:#2d3748; font-family:Space Mono,monospace; font-size:0.95rem; padding: 2rem;">// EN ATTENTE DE REQUÊTE...</div>'
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                chat_html += f'<div class="chat-label-user">YOU //</div><div class="chat-msg-user">{msg["content"]}</div>'
            else:
                chat_html += f'<div class="chat-label-assistant">// AGENT</div><div class="chat-msg-assistant">{msg["content"]}</div>'
        chat_html += '</div>'
        st.markdown(chat_html, unsafe_allow_html=True)

        if question := st.chat_input("Posez votre question à l'agent...", key="chat_input"):
            st.session_state.messages.append({"role": "user", "content": question})
            with st.spinner("⚡ Agent en cours de raisonnement..."):
                response = run_async_in_thread(run_agent(question))
                st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()

# ═══════════════════════════════
# ONGLET 2 : Pipeline ETL
# ═══════════════════════════════
with tab2:
    st.markdown("""
    <div class="pipeline-flow">
        <span class="highlight">ORCHESTRATEUR</span> → EXTRACTION PARALLÈLE → <span class="highlight">NETTOYAGE</span> → <span class="highlight-blue">BIGQUERY</span>
        <br><br>
        &nbsp;&nbsp;&nbsp;&nbsp;├── <span class="highlight">[ API REST ]</span> &nbsp; wttr.in weather · 3 villes · temps réel
        <br>
        &nbsp;&nbsp;&nbsp;&nbsp;├── <span class="highlight">[ CSV LOCAL ]</span> &nbsp; data/sample.csv · 5 employés
        <br>
        &nbsp;&nbsp;&nbsp;&nbsp;└── <span class="highlight-blue">[ GCS ]</span> &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; agent-demo-bucket · sample_gcs.csv · 5 employés
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="source-card">
            <div class="source-icon">🌤️</div>
            <div class="source-name">API REST</div>
            <div class="source-desc">wttr.in Weather API<br>Paris · London · New York</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="source-card">
            <div class="source-icon">📊</div>
            <div class="source-name">CSV LOCAL</div>
            <div class="source-desc">data/sample.csv<br>5 employés · 4 colonnes</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="source-card">
            <div class="source-icon">☁️</div>
            <div class="source-name">GOOGLE CLOUD STORAGE</div>
            <div class="source-desc">agent-demo-bucket-rad<br>sample_gcs.csv · 5 employés</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin: 1.5rem 0;'></div>", unsafe_allow_html=True)

    col_btn, col_empty = st.columns([1, 2])
    with col_btn:
        launch = st.button("⚡ LANCER LE PIPELINE", type="primary", use_container_width=True)

    if launch:
        progress_placeholder = st.empty()

        def show_step(step, total, label, color="#00ffa3"):
            progress_placeholder.markdown(f"""
            <div class="card">
                <div style="display:flex; justify-content:space-between; margin-bottom:0.8rem;">
                    <span style="font-family:'Space Mono',monospace; font-size:0.9rem; color:{color}; letter-spacing:0.1em;">{label}</span>
                    <span style="font-family:'Space Mono',monospace; font-size:0.9rem; color:#4a5568;">{step}/{total}</span>
                </div>
                <div style="background:#1e2530; border-radius:4px; height:6px;">
                    <div style="background:linear-gradient(90deg,#00ffa3,#0096ff); width:{int(step/total*100)}%; height:100%; border-radius:4px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        show_step(1, 4, "// INITIALISATION DU PIPELINE...")

        try:
            show_step(2, 4, "// EXTRACTION PARALLÈLE EN COURS...")
            result = run_async_in_thread(run_pipeline())
            show_step(3, 4, "// NETTOYAGE ET VALIDATION...")
            show_step(4, 4, "// CHARGEMENT BIGQUERY...", "#0096ff")

            progress_placeholder.empty()

            st.markdown("""
            <div style="background:rgba(0,255,163,0.05); border:1px solid rgba(0,255,163,0.3); border-radius:12px; padding:1.5rem; margin:1rem 0; text-align:center;">
                <div style="font-family:'Space Mono',monospace; color:#00ffa3; font-size:1.2rem; font-weight:700; letter-spacing:0.05em;">✅ PIPELINE EXÉCUTÉ AVEC SUCCÈS</div>
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3, col4 = st.columns(4)
            metrics = [
                ("🌤️", "API", len(result.get("raw_api_data", []))),
                ("📊", "CSV", len(result.get("raw_csv_data", []))),
                ("☁️", "GCS", len(result.get("raw_gcs_data", []))),
                ("🗄️", "BIGQUERY", len(result.get("cleaned_data", []))),
            ]
            for col, (icon, label, value) in zip([col1, col2, col3, col4], metrics):
                with col:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div style="font-size:2rem;">{icon}</div>
                        <div class="metric-value">{value}</div>
                        <div class="metric-label">{label}</div>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<div style='margin-top:1.5rem;'></div>", unsafe_allow_html=True)

            with st.expander("📋 LOGS DU PIPELINE", expanded=False):
                logs_html = '<div class="log-container">'
                for log in result.get("logs", []):
                    if "success" in log.lower() or "✅" in log:
                        logs_html += f'<div class="log-success">▶ {log}</div>'
                    elif "error" in log.lower() or "❌" in log:
                        logs_html += f'<div class="log-error">✗ {log}</div>'
                    else:
                        logs_html += f'<div class="log-info">· {log}</div>'
                logs_html += '</div>'
                st.markdown(logs_html, unsafe_allow_html=True)

            if result.get("errors"):
                with st.expander("⚠️ ERREURS", expanded=False):
                    for error in result.get("errors", []):
                        st.error(error)

        except Exception as e:
            progress_placeholder.empty()
            st.markdown(f"""
            <div style="background:rgba(255,71,87,0.05); border:1px solid rgba(255,71,87,0.3); border-radius:12px; padding:1.5rem;">
                <div style="font-family:'Space Mono',monospace; color:#ff4757; font-size:1rem;">❌ PIPELINE ÉCHOUÉ : {str(e)}</div>
            </div>
            """, unsafe_allow_html=True)