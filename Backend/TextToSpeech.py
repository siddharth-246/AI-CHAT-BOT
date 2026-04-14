
import asyncio
import edge_tts
import pygame
import os
from dotenv import dotenv_values

env_vars = dotenv_values(".env")
AssistantVoice = env_vars.get("AssistantVoice", "en-US-AriaNeural")
AUDIO_PATH = "Data/speech.mp3"

async def text_to_audio_file(text, voice):
    if os.path.exists(AUDIO_PATH):
        os.remove(AUDIO_PATH)
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(AUDIO_PATH)

def play_audio():
    if not os.path.exists(AUDIO_PATH) or os.path.getsize(AUDIO_PATH) == 0:
        print("Audio file is missing or empty.")
        return
    pygame.mixer.init()
    pygame.mixer.music.load(AUDIO_PATH)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.stop()
    pygame.mixer.quit()

def text_to_speech(text):
    if not text.strip():
        print("No text provided.")
        return
    print(f"Using voice: {AssistantVoice}")
    try:
        asyncio.run(text_to_audio_file(text, AssistantVoice))
        if not os.path.exists(AUDIO_PATH) or os.path.getsize(AUDIO_PATH) == 0:
            print("No audio was generated. Check your voice name and text.")
            return
        play_audio()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    os.makedirs("Data", exist_ok=True)
    while True:
        user_text = input("Enter text to speak (or 'exit' to quit): ")
        if user_text.strip().lower() == "exit":
            break
        text_to_speech(user_text)