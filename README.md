# LegalEase (Bengaluru)
## Run
    pip install -r requirements.txt
    streamlit run app.py
    uvicorn api:app --reload      # optional API, docs at /docs
## Deploy free (Streamlit Community Cloud)
1. Upload these files to a GitHub repository (keep the .streamlit folder).
2. At share.streamlit.io choose Create app, select the repo and app.py.
3. In Advanced settings > Secrets add: GEMINI_API_KEY = "your key"  (from aistudio.google.com)
Without a key the assistant gives built-in keyword answers. Never commit the key.
## Architecture
app.py (presentation), core.py (NLP keywords, rules, AI, knowledge base), api.py (FastAPI).
The Streamlit app calls core.py directly. The data layer is in-code dictionaries, not a database.
## Limits
Five registrations only. Police, fire, pollution and building permits are not covered.
Verify rules, phone numbers and Kannada wording before real use.
