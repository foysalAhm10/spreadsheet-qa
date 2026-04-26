import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from services import ai
from services.validators import validate_file


load_dotenv()

st.set_page_config(page_title="CSV/Excel Q&A", page_icon="📊", layout="wide")
st.title("CSV/Excel Q&A")


def init_state() -> None:
    st.session_state.setdefault("files", {})
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("last_answer", None)
    st.session_state.setdefault("last_history_index", None)
    st.session_state.setdefault("prompt_input", "")


def read_uploaded_file(uploaded_file) -> dict[str, pd.DataFrame]:
    extension = Path(uploaded_file.name).suffix.lower()
    uploaded_file.seek(0)

    if extension == ".csv":
        return {"default": pd.read_csv(uploaded_file)}

    workbook = pd.ExcelFile(uploaded_file)
    return {
        sheet_name: pd.read_excel(workbook, sheet_name=sheet_name)
        for sheet_name in workbook.sheet_names
    }


def sheet_options() -> list[str]:
    options = []
    for filename, sheets in st.session_state["files"].items():
        for sheet_name in sheets:
            options.append(f"{filename} :: {sheet_name}")
    return options


def get_selected_df(sheet_key: str) -> pd.DataFrame:
    filename, sheet_name = sheet_key.split(" :: ", 1)
    return st.session_state["files"][filename][sheet_name]


def run_question(sheet_key: str, prompt: str) -> None:
    selected_df = get_selected_df(sheet_key)
    with st.spinner("Thinking..."):
        answer = ai.ask(selected_df, prompt)

    entry = {
        "sheet": sheet_key,
        "prompt": prompt,
        "answer": str(answer)[:500],
        "rating": None,
        "comment": "",
    }
    st.session_state["history"].append(entry)
    st.session_state["last_answer"] = answer
    st.session_state["last_history_index"] = len(st.session_state["history"]) - 1


def rate_entry(index: int, rating: str) -> None:
    st.session_state["history"][index]["rating"] = rating
    st.rerun()


init_state()

max_upload_mb = int(os.getenv("MAX_UPLOAD_MB", "20"))

with st.sidebar:
    st.header("Files")
    uploaded_files = st.file_uploader(
        "Upload CSV or Excel files",
        type=["csv", "xls", "xlsx"],
        accept_multiple_files=True,
    )

    if uploaded_files:
        for uploaded_file in uploaded_files:
            # Skip files we've already parsed in this session. Streamlit reruns
            # the script on every interaction and returns the same UploadedFile
            # objects, so without this guard we'd re-parse on every click.
            if uploaded_file.name in st.session_state["files"]:
                continue
            try:
                validate_file(uploaded_file, max_upload_mb)
                st.session_state["files"][uploaded_file.name] = read_uploaded_file(uploaded_file)
            except Exception as exc:
                st.error(f"{uploaded_file.name}: {exc}")

    if st.session_state["files"]:
        for filename, sheets in st.session_state["files"].items():
            st.write(f"**{filename}**")
            for sheet_name, df in sheets.items():
                st.caption(f"{sheet_name}: {df.shape[0]} rows x {df.shape[1]} cols")
    else:
        st.info("Upload a .csv, .xls, or .xlsx file to begin.")

    helpful = sum(1 for item in st.session_state["history"] if item.get("rating") == "up")
    not_helpful = sum(1 for item in st.session_state["history"] if item.get("rating") == "down")
    st.metric("Helpful / Not helpful", f"{helpful} / {not_helpful}")

    with st.expander("History", expanded=False):
        if not st.session_state["history"]:
            st.caption("No questions yet.")

        for index, entry in reversed(list(enumerate(st.session_state["history"]))):
            st.write(f"**{entry['sheet']}**")
            st.caption(entry["prompt"])
            st.caption(f"Answer: {entry['answer']}")
            if entry.get("rating"):
                st.caption(f"Rating: {entry['rating']}")

            cols = st.columns(3)
            if cols[0].button("Load Prompt", key=f"load_{index}"):
                st.session_state["prompt_input"] = entry["prompt"]
                st.rerun()
            if cols[1].button("Helpful", key=f"up_history_{index}"):
                rate_entry(index, "up")
            if cols[2].button("Unhelpful", key=f"down_history_{index}"):
                rate_entry(index, "down")

            comment = st.text_input("Comment", value=entry.get("comment", ""), key=f"comment_{index}")
            st.session_state["history"][index]["comment"] = comment
            st.divider()

options = sheet_options()

if not options:
    st.write("Upload one or more CSV or Excel files to preview data and ask questions.")
else:
    selected_sheet = st.sidebar.selectbox("Choose a sheet", options)
    selected_df = get_selected_df(selected_sheet)

    preview_rows = st.number_input("Rows to preview", min_value=1, max_value=100, value=10)

    st.subheader(selected_sheet)
    st.write(f"{selected_df.shape[0]} rows x {selected_df.shape[1]} columns")
    st.write(", ".join(map(str, selected_df.columns.tolist())))
    st.dataframe(selected_df.head(preview_rows), use_container_width=True)

    st.subheader("Ask a question")
    prompt = st.text_area("Ask a question", max_chars=1000, key="prompt_input")

    if st.button("Submit", type="primary"):
        try:
            run_question(selected_sheet, prompt)
        except Exception as exc:
            st.error(str(exc))

    if st.session_state["last_answer"] is not None:
        st.subheader("Answer")
        st.write(st.session_state["last_answer"])

        last_index = st.session_state["last_history_index"]
        if last_index is not None:
            cols = st.columns([1, 1, 6])
            if cols[0].button("Helpful", key="up_current"):
                rate_entry(last_index, "up")
            if cols[1].button("Unhelpful", key="down_current"):
                rate_entry(last_index, "down")
