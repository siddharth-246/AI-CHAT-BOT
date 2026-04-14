import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import load_dotenv
import os
from time import sleep
import re
import base64
import io

# --- Configuration / env ---
load_dotenv(".env")
# Freepik uses a specific header key: x-freepik-api-key
API_KEY = os.getenv("FreepikAPIKey") 
if not API_KEY:
    print("Warning: FreepikAPIKey not found in .env. API calls will fail.")

headers = {
    "x-freepik-api-key": API_KEY,
    "Content-Type": "application/json"
}

# Using Freepik's "Classic Fast" or "Mystic" endpoint
API_URL = "https://api.freepik.com/v1/ai/text-to-image"

# --- Utilities ---
def sanitize_filename(s: str) -> str:
    s = s.replace(" ", "_")
    return re.sub(r"[^A-Za-z0-9_\-]", "_", s)

def open_images(prompt: str):
    folder_path = "Data"
    prompt_clean = sanitize_filename(prompt)
    
    files = [f"{prompt_clean}{i}.jpg" for i in range(1, 5)]
    for jpg_file in files:
        image_path = os.path.join(folder_path, jpg_file)
        try:
            if os.path.exists(image_path):
                img = Image.open(image_path)
                print(f"Opening image: {image_path}")
                img.show()
                sleep(1)
        except Exception as e:
            print(f"Unable to open {image_path}: {e}")

# --- Networking (async) ---
async def query(payload):
    if not API_KEY:
        print("No API key provided; skipping request.")
        return None

    try:
        response = await asyncio.to_thread(
            requests.post,
            API_URL,
            headers=headers,
            json=payload,
            timeout=60,
        )
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None

    if response.status_code == 200:
        json_data = response.json()
        # Freepik returns a list in 'data'. We take the base64 string from the first item.
        if "data" in json_data and len(json_data["data"]) > 0:
            return json_data["data"][0].get("base64")
    else:
        print(f"API Error: {response.status_code} - {response.text}")
        return None

async def generate_images(prompt: str, n_images: int = 4):
    folder_path = "Data"
    os.makedirs(folder_path, exist_ok=True)
    prompt_clean = sanitize_filename(prompt)

    tasks = []
    for _ in range(n_images):
        # Freepik Payload format
        payload = {
            "prompt": prompt,
            "num_images": 1,
            "seed": randint(0, 1000000),
            "image": {"size": "square_hd"} 
        }
        tasks.append(asyncio.create_task(query(payload)))

    base64_results = await asyncio.gather(*tasks)

    for i, b64_str in enumerate(base64_results):
        out_path = os.path.join(folder_path, f"{prompt_clean}{i + 1}.jpg")
        if b64_str:
            try:
                # Decode base64 string to bytes
                img_data = base64.b64decode(b64_str)
                with open(out_path, "wb") as f:
                    f.write(img_data)
                print(f"Saved: {out_path}")
            except Exception as e:
                print(f"Failed to save {out_path}: {e}")
        else:
            print(f"Image {i+1} failed to generate.")

def GenerateImage(prompt: str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)

# --- Main loop remains the same ---
DATA_FILE = os.path.join("Frontend", "Files", "ImageGeneration.data")

while True:
    try:
        if not os.path.exists(DATA_FILE):
            sleep(2)
            continue

        with open(DATA_FILE, "r", encoding="utf-8") as f:
            Data = f.read().strip()

        if not Data or "," not in Data:
            sleep(1)
            continue

        Prompt, Status = Data.split(",", 1)
        if Status.strip().lower() in ("true", "1", "yes"):
            print(f"Generating Image for: {Prompt.strip()}...")
            GenerateImage(prompt=Prompt.strip())

            with open(DATA_FILE, "w", encoding="utf-8") as f:
                f.write("False,False")
            break 

        sleep(1)
    except Exception as e:
        print(f"An error occurred: {e}")
        sleep(2)