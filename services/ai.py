import os

BLOCKLIST = ["__import__", "eval(", "exec(", "os.system", "subprocess", "open("]


def sanitize(prompt: str) -> str:
    prompt = (prompt or "").strip()
    if not prompt:
        raise ValueError("Please enter a question.")
    if len(prompt) > 1000:
        raise ValueError("Prompt too long (max 1000 chars).")

    lowered = prompt.lower()
    for bad in BLOCKLIST:
        if bad in lowered:
            raise ValueError(f"Prompt contains disallowed token: {bad}")

    return prompt


def ask(df, prompt: str):
    prompt = sanitize(prompt)
    guided_prompt = (
        "Answer the user's question using only plain text or a small table. "
        "Do not create plots, charts, images, or files.\n\n"
        f"Question: {prompt}"
    )
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured. Add it to your .env file.")

    from pandasai import SmartDataframe

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    try:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(api_key=api_key, model=model, temperature=0)
    except ImportError:
        try:
            from pandasai.llm import OpenAI
        except ImportError:  # pragma: no cover - compatibility with newer package layouts
            from pandasai.llm.openai import OpenAI

        llm = OpenAI(api_token=api_key, model=model)

    sdf = SmartDataframe(
        df,
        config={
            "llm": llm,
            "enforce_privacy": True,
            "enable_cache": False,
            "verbose": False,
        },
    )
    return sdf.chat(guided_prompt)
