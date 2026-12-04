# Tracey, the Python Bug Detective

Tracey helps a beginner compare written Python requirements with real pytest evidence. The model chooses the next action, while the Streamlit app executes only the two bundled tools.

## Run locally

Use Python 3.12. Create and activate a virtual environment, then install the pinned dependencies.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On macOS/Linux, activate with `source .venv/bin/activate`. The app works in saved baseline mode without credentials. For live use set the following in `.streamlit/secrets.toml` or the app server environment.

```toml
GEMINI_API_KEY = "replace with your own Gemini Developer API key"
GEMINI_MODEL = "gemini-3.1-flash-lite"
```

Check eligibility and quotas in [Google's pricing documentation](https://ai.google.dev/gemini-api/docs/pricing). Keep the key server-side, leave paid billing disabled, and never commit secrets.

## Publish and finish the evaluation

1. Push this folder's contents to a GitHub repository you control. The starter cases, requirements, tests and tools are preserved.
2. In [Streamlit Community Cloud](https://share.streamlit.io), deploy the repository with `app.py` as the entry point, select Python 3.12, and enter the values in Advanced settings → Secrets. Make the app public and searchable in Sharing settings.
3. Open the public URL signed out. Run both cases, change the task, and test Reset. Use **Save this live run** after each successful investigation to download its JSON. Replace the matching `replay_calculator.json` or `replay_task_counter.json` with the corresponding authentic capture and push the update. Until then those files replay manual tool captures.
4. Complete the five evaluation records in REPORT.md, including the unavailable-service scenario and restoration of live service. Ask a classmate to try the signed-out app without coaching, record the confusing step, and document the change made.
5. Record two minutes showing the public page, case selection, **Run my buddy**, tool results, the evidence-based conclusion, and the labeled saved replay. Submit the public URL first with a one-sentence instruction, then the source, report and video.

[Streamlit deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app) · [Secrets documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)
