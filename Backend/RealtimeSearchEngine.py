
from pathlib import Path
from json import load, dump
import datetime
from dotenv import dotenv_values

# 3rd-party libs
from googlesearch import search
from groq import Groq

# ---------- Config / Env ----------
env = dotenv_values(".env")  # returns a dict of values from .env
Username = env.get("Username") or "User"
Assistantname = env.get("Assistantname") or "Assistant"
GroqAPIKey = env.get("GroqAPIKey")
GroqModel = env.get("GroqModel") or "llama-3.3-70b-versatile"  # safe default

if not GroqAPIKey:
    raise RuntimeError("Missing GroqAPIKey in .env")

client = Groq(api_key=GroqAPIKey)

System = (
    f"Hello, I am {Username}, You are a very accurate and advanced AI chatbot named "
    f"{Assistantname} which has real-time up-to-date information from the internet.\n"
    "*** Provide Answers In a Professional Way, make sure to add full stops, commas, "
    "question marks, and use proper grammar.***\n"
    "*** Only give the main answer in 2–3 sentences, do not write long paragraphs. "
    "Avoid extra explanations unless explicitly asked. ***"
)

# ---------- Storage (ensure folder exists) ----------
data_dir = Path("Data")
data_dir.mkdir(parents=True, exist_ok=True)  # creates Data/ if missing
chatlog_path = data_dir / "ChatLog.json"

if not chatlog_path.exists():
    chatlog_path.write_text("[]", encoding="utf-8")

def load_chatlog():
    with chatlog_path.open("r", encoding="utf-8") as f:
        return load(f)

def save_chatlog(messages):
    with chatlog_path.open("w", encoding="utf-8") as f:
        dump(messages, f, indent=4, ensure_ascii=False)

# ---------- Utilities ----------
def google_search_block(query: str) -> str:
    """
    Returns a formatted block of top search results using googlesearch-python.
    Uses advanced=True so we can access title/description/url reliably.
    Falls back gracefully if anything goes wrong.
    """
    try:
        results = list(search(query, advanced=True, num_results=5))
    except Exception as e:
        return f"[start]\nSearch failed: {e}\n[end]"

    lines = [f"The search results for your query '{query}' are : \n[start]"]
    for r in results:
        # Some environments may return strings; guard with getattr.
        title = getattr(r, "title", str(r))
        desc = getattr(r, "description", "")
        url = getattr(r, "url", str(r))
        lines.append(f"Title : {title}\nDescription : {desc}\nURL : {url}\n")
    lines.append("[end]")
    return "\n".join(lines)

def answer_modifier(answer: str) -> str:
    # Remove blank lines and trim
    lines = [ln for ln in answer.splitlines() if ln.strip()]
    return "\n".join(lines).strip()

def realtime_info_block() -> str:
    now = datetime.datetime.now()
    day = now.strftime("%A")
    date = now.strftime("%d")
    month = now.strftime("%B")
    year = now.strftime("%Y")
    hour = now.strftime("%H")
    minute = now.strftime("%M")
    second = now.strftime("%S")
    # fixed: this must be an f-string
    return (
        "Use This Real-time Information if needed:\n"
        f"Day: {day}\n"
        f"Date: {date}\n"
        f"Month: {month}\n"
        f"Year: {year}\n"
        f"Time: {hour} hours, {minute} minutes, {second} seconds.\n"
    )

# Seed system chat
SYSTEM_PRIMER = [
    {"role": "system", "content": System},
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello! How can I assist you today?"},
]

def realtime_search_engine(prompt: str) -> str:
    """
    Runs a single prompt:
    - Loads prior chat history from Data/ChatLog.json
    - Adds a system block with top search results for the new prompt
    - Calls Groq Chat Completions (non-streaming for simplicity)
    - Appends assistant reply to history and saves
    """
    history = load_chatlog()
    # Add the new user turn to history
    history.append({"role": "user", "content": prompt})

    system_blocks = [
        {"role": "system", "content": google_search_block(prompt)},   # search context
        {"role": "system", "content": realtime_info_block()},         # time/date context
    ]

    # Non-streaming call (simpler + fewer edge cases)
    resp = client.chat.completions.create(
        model=GroqModel,
        messages=SYSTEM_PRIMER + system_blocks + history,
        max_tokens=2048,
        temperature=0.7,
        top_p=1,
        stream=False,
    )
    answer = resp.choices[0].message.content if resp.choices else ""

    # Save assistant reply
    history.append({"role": "assistant", "content": answer})
    save_chatlog(history)

    return answer_modifier(answer)

if __name__ == "__main__":
    while True:
        try:
            prompt = input("Enter your query : ")
            print(realtime_search_engine(prompt))
        except KeyboardInterrupt:
            print("\nExiting.")
            break
