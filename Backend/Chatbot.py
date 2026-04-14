'''from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values

env_vars = dotenv_values(".env")

Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

client = Groq(api_key=GroqAPIKey)
messages = []

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***
*** If the user provides real-time information, use it to answer questions about date and time, and also change it with every secondsf. ***
"""

SystemChatBot = [
    {"role": "system", "content": System},
]


try:
    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f) # Load existing messages from the chat log.
except FileNotFoundError:
    # If the file doesn't exist, create an empty JSON file to store chat logs. 
        with open(r"Data\ChatLog.json", "w") as f:
            dump([], f)

def RealtimeInformation():
    current_date_time = datetime.datetime.now() 
    day = current_date_time.strftime("%A") 
    date = current_date_time.strftime("%d") 
    month = current_date_time.strftime("%B") 
    year = current_date_time.strftime("%Y") 
    hour = current_date_time.strftime("%H") 
    minute = current_date_time.strftime("%M") 
    second = current_date_time.strftime("%S")

    data = f"Please use this real-time information if needed,\n"
    data += f"Day : {day}\nDate : {date}\nMonth : {month}\nYear : {year}\n"
    data += f"Time : {hour} hours : {minute} minutes : {second} seconds.\n"
    return data


def AnswerModifier(Answer):
    lines = Answer.split('\n') # Split the response into lines.
    non_empty_lines = [line for line in lines if line.strip()] # Remove empty lines. 
    modified_answer = '\n'.join(non_empty_lines) # Join the cleaned lines back together.
    return modified_answer
# Main chatbot function to handle user queries.

def ChatBot(Query):
    
    try:
        with open(r"Data\ChatLog.json", "r") as f:
            messages = load(f)  # Load existing messages from the chat log.

        messages.append({"role": "user", "content": f"{Query}"})

        completion = client.chat.completions.create(
            model="llama3-70b-8k-8192",
            messages=SystemChatBot + [{"role": "system", "content": RealtimeInformation()}] + messages,
            max_tokens=1024,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
        )

        Answer = ""
        # Process the streamed response chunks.
        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content
        Answer = Answer.replace("</s>", "")

        messages.append({"role": "assistant", "content": Answer})
        with open(r"Data\ChatLog.json", "w") as f:
            dump(messages, f, indent=4)
        # Return the formatted response.
        return AnswerModifier(Answer=Answer)
    except Exception as e:
        print(f"Error: {e}")
        with open("Data\ChatLog.json", "w") as f:
            dump([], f, indent=4)
        return "Sorry, something went wrong. Please try again."

if __name__ == "__main__":
    while True:
        user_input = input("Enter Your Question: ")  # Prompt the user for a question.
        print(ChatBot(user_input))'''

import asyncio
import os
import re
import json
import base64
import datetime
import requests
from time import sleep
from random import randint
from PIL import Image
from dotenv import load_dotenv
from openai import OpenAI  # SambaNova uses the OpenAI-compatible client

# --- Initialization & Environment ---
load_dotenv()

# Fetching keys from .env
SAMBANOVA_API_KEY = os.getenv("SambaNovaAPIKey")
FREEPIK_API_KEY = os.getenv("FreepikAPIKey")
USERNAME = os.getenv("Username", "User")
ASSISTANT_NAME = os.getenv("Assistantname", "Jarvis")

# Paths
CHAT_LOG_PATH = os.path.join("Data", "ChatLog.json")
IMG_DATA_FILE = os.path.join("Frontend", "Files", "ImageGeneration.data")
IMG_SAVE_DIR = "Data"

# Validate Keys
if not SAMBANOVA_API_KEY:
    print("CRITICAL ERROR: SambaNovaAPIKey is missing in .env")
if not FREEPIK_API_KEY:
    print("CRITICAL ERROR: FreepikAPIKey is missing in .env")

# --- API Clients ---
# SambaNova Cloud configuration
client = OpenAI(
    api_key=SAMBANOVA_API_KEY,
    base_url="https://api.sambanova.ai/v1",
)

FREEPIK_URL = "https://api.freepik.com/v1/ai/text-to-image"

# --- SYSTEM PROMPT ---
System = f"""You are {ASSISTANT_NAME}, an advanced AI chatbot. The user's name is {USERNAME}.
- You have access to real-time date and time information.
- Be concise and answer the user's question directly.
- Always reply in English.
- Do not mention you are an AI or your training data.
"""

# --- IMAGE GENERATION LOGIC (FREEPIK) ---

def sanitize_filename(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_\-]", "_", s.replace(" ", "_"))

async def query_freepik(payload):
    headers = {
        "x-freepik-api-key": FREEPIK_API_KEY,
        "Content-Type": "application/json"
    }
    try:
        response = await asyncio.to_thread(
            requests.post, FREEPIK_URL, headers=headers, json=payload, timeout=60
        )
        if response.status_code == 200:
            json_data = response.json()
            if "data" in json_data and len(json_data["data"]) > 0:
                return json_data["data"][0].get("base64")
        else:
            print(f"Freepik API Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")
    return None

async def generate_images_async(prompt: str, n_images: int = 4):
    os.makedirs(IMG_SAVE_DIR, exist_ok=True)
    prompt_clean = sanitize_filename(prompt)
    tasks = []

    for _ in range(n_images):
        payload = {
            "prompt": prompt,
            "num_images": 1,
            "seed": randint(0, 1000000),
            "image": {"size": "square_hd"}
        }
        tasks.append(asyncio.create_task(query_freepik(payload)))

    results = await asyncio.gather(*tasks)

    for i, b64_str in enumerate(results):
        if b64_str:
            out_path = os.path.join(IMG_SAVE_DIR, f"{prompt_clean}{i+1}.jpg")
            with open(out_path, "wb") as f:
                f.write(base64.b64decode(b64_str))
            print(f"Saved: {out_path}")

def GenerateImage(prompt: str):
    asyncio.run(generate_images_async(prompt))
    prompt_clean = sanitize_filename(prompt)
    for i in range(1, 5):
        img_path = os.path.join(IMG_SAVE_DIR, f"{prompt_clean}{i}.jpg")
        if os.path.exists(img_path):
            Image.open(img_path).show()
            sleep(0.5)

# --- CHATBOT LOGIC (SAMBANOVA) ---

def RealtimeInformation():
    now = datetime.datetime.now()
    return f"Current Time: {now.strftime('%A, %d %B %Y, %H:%M:%S')}."

def ChatBot(Query):
    try:
        # Load History
        if os.path.exists(CHAT_LOG_PATH):
            with open(CHAT_LOG_PATH, "r", encoding='utf-8') as f:
                messages = json.load(f)
        else:
            messages = []

        messages.append({"role": "user", "content": Query})
        
        messages_to_send = [
            {"role": "system", "content": System},
            {"role": "system", "content": RealtimeInformation()}
        ] + messages[-10:]

        # Calling SambaNova (OpenAI-compatible)
        completion = client.chat.completions.create(
            model="Meta-Llama-3.1-70B-Instruct", # or "Meta-Llama-3.3-70B-Instruct"
            messages=messages_to_send,
            max_tokens=1024,
            temperature=0.7,
            stream=True
        )

        answer = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                answer += chunk.choices[0].delta.content

        messages.append({"role": "assistant", "content": answer})

        with open(CHAT_LOG_PATH, "w", encoding='utf-8') as f:
            json.dump(messages, f, indent=4)

        return answer.strip()

    except Exception as e:
        return f"Error: {e}"

# --- MAIN EXECUTION ---

if __name__ == "__main__":
    print(f"--- {ASSISTANT_NAME} is Online via SambaNova ---")
    
    mode = input("Select Mode (1: Chat, 2: Image Watcher): ")

    if mode == "1":
        while True:
            u_input = input(f"{USERNAME}: ")
            if u_input.lower() in ["exit", "quit"]: break
            print(f"{ASSISTANT_NAME}: {ChatBot(u_input)}")
            
    elif mode == "2":
        print("Watching for image generation requests...")
        while True:
            if os.path.exists(IMG_DATA_FILE):
                with open(IMG_DATA_FILE, "r", encoding="utf-8") as f:
                    data = f.read().strip()
                
                if "," in data:
                    prompt, status = data.split(",", 1)
                    if status.strip().lower() in ("true", "1", "yes"):
                        print(f"Generating: {prompt}")
                        GenerateImage(prompt.strip())
                        with open(IMG_DATA_FILE, "w", encoding="utf-8") as f:
                            f.write("False,False")
            sleep(2)