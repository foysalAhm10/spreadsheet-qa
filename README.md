# CSV/Excel Q&A

CSV/Excel Q&A is a Streamlit app for uploading CSV or Excel files, previewing selected sheets, and asking natural-language questions about the uploaded data using PandasAI and OpenAI.

## Setup & Run

Create a local `.env` file before running by copying `.env.example`, then replace `your_api_key_here` with your OpenAI API key:

```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
MAX_UPLOAD_MB=20
```

Then,

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Running Tests

The project includes a small pytest suite covering file validation and prompt sanitization. From the project root:

```bash
pytest
```

## User Guide

See [USER_GUIDE.md](USER_GUIDE.md) for usage steps and smoke-test instructions.

## How It Works

- Streamlit provides the upload form, preview table, prompt box, history panel, and feedback buttons.
- Uploaded files are validated before being read.
- CSV files are loaded with `pandas.read_csv`.
- Excel files are loaded sheet by sheet with `pandas.ExcelFile` and `pandas.read_excel`.
- Dataframes are stored in `st.session_state`, so they stay available during the browser session.
- The selected dataframe is passed to PandasAI only when the user submits a prompt.
- PandasAI uses the OpenAI model configured in `.env`.
- Prompt history, answer previews, ratings, and comments are also kept in `st.session_state`.

## Security Considerations

- API keys are loaded from `.env`.
- `.env` is listed in `.gitignore`, and `.env.example` documents the required variables without exposing secrets.
- The OpenAI API key stays server-side because Streamlit runs the Python backend.
- Uploads are restricted to `.csv`, `.xls`, and `.xlsx`.
- Upload size is capped by `MAX_UPLOAD_MB`.
- Uploaded files are kept in memory and are not written to disk by the app.
- Prompts are capped at 1000 characters.
- Prompts containing risky code tokens are rejected, including `__import__`, `eval(`, `exec(`, `os.system`, `subprocess`, and `open(`.
- PandasAI is configured with `enforce_privacy=True`.
- PandasAI cache is disabled.
- The AI wrapper asks for plain text or small-table answers and avoids plot, chart, image, or file generation.
- The app does not use `unsafe_allow_html=True`.

These checks reduce risk for a take-home app, but they are not a complete production security boundary. PandasAI can generate and execute code, so production use would need stronger sandboxing.

## Design Decisions & Trade-Offs

- Streamlit was chosen because it keeps the app small and easy to run.
- In-memory storage keeps the project simple and avoids database setup.
- Prompt history is session-only, which is enough for a local demo but not durable.
- The app focuses on the selected sheet instead of querying all uploaded files at once.
- The AI response is restricted to plain text or simple tables to make demo behavior more predictable.
- The project includes a small test suite for validation and prompt sanitization rather than broad UI tests.

## Limitations

- Data and history disappear when the Streamlit session ends.
- There is no user authentication.
- There is no persistent database.
- There is no rate limiting.
- The harmful prompt detection is basic and token-based.
- Large spreadsheets may be slow or memory-heavy.
- A valid OpenAI API key is required for AI answers.

## Future Plans

- Add a clearer warning when a prompt is conversational instead of data-related.
- Add stronger prompt classification before sending questions to PandasAI.
- Add authentication for multi-user deployments.
- Add persistent encrypted storage for saved datasets and history.
- Add rate limiting and usage tracking.
- Run PandasAI execution inside a stricter sandbox.
- Add export support for answer history.
- Add more tests around Excel uploads and Streamlit workflows.
