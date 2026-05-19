# DataAgent Pro 🤖

Système multi-agents IA pour l'ingestion, la transformation et le stockage de données.

## Stack technique
- **LangGraph** → orchestration des agents
- **Claude (Anthropic)** → LLM
- **MCP Protocol** → outils standardisés
- **GCP** → BigQuery, Google Cloud Storage
- **Python** → Streamlit, Pandas, aiohttp

## Installation

```bash
git clone https://github.com/wenrad/dataagent-pro.git
cd dataagent-pro
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Remplis .env avec tes clés API
```

## Configuration

```env
ANTHROPIC_API_KEY=sk-ant-xxxxx
BIGQUERY_PROJECT_ID=ton-project-id
GOOGLE_APPLICATION_CREDENTIALS=./service_account.json
GCS_BUCKET=ton-bucket-name
GCS_FILE=data/sample_gcs.csv
```

## Lancement

```bash
streamlit run app.py
```

## Auteur
Ahmed Radhouane Khadhri — [LinkedIn](https://www.linkedin.com/in/akhadhri)
