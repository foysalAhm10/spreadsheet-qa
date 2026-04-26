# User Guide

This guide explains how to use and smoke-test the CSV/Excel Q&A app.

## Using the App

1. Start the app:

```bash
streamlit run app.py
```

2. Upload one or more `.csv`, `.xls`, or `.xlsx` files from the sidebar.
3. Choose a file or sheet from the sheet selector.
4. Change `Rows to preview` to control how many rows are shown.
5. Type a question in the `Ask a question` box.
6. Click `Submit` to ask the selected sheet a question.
7. Open the History panel to see previous prompts and short answer previews.
8. Click `Load Prompt` to reuse an earlier prompt.
9. Click `Helpful` or `Unhelpful` to rate an answer.
10. Add an optional comment to a history item if needed.

## Smoke Test

Use `sample_data/titanic.csv` for a quick end-to-end test.

1. Run the app:

```bash
streamlit run app.py
```

2. Upload `sample_data/titanic.csv`.
3. Select `titanic.csv :: default`.
4. Set `Rows to preview` to `20`.
5. Confirm the first passenger is `Braund, Mr. Owen Harris`.
6. Ask:

```text
How many rows are in this dataset?
```

7. Ask:

```text
What is the average fare by passenger class?
```

8. Open History and click `Load Prompt` on a previous question.
9. Rate one answer as `Helpful` and another as `Unhelpful`.
10. Try uploading an unsupported file type, such as `.txt`, and confirm it is rejected.

## Example Questions

```text
How many rows are in this dataset?
```

```text
What is the survival rate by passenger class?
```

```text
What is the average fare by passenger class?
```

```text
How many passengers are male and how many are female?
```

```text
How many passengers have missing age values?
```
