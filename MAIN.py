from Frontend.GUI import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModifier,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus
)
# CORRECTED IMPORTS START HERE
from Backend import RealtimeSearchEngine
from Backend.TextToSpeech import TextToSpeech
# CORRECTED IMPORTS END HERE
from Backend.Model import FirstLayerDMM
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from dotenv import dotenv_values
from asyncio import run
from time import sleep
import subprocess
import threading
import json
import os

# ========================================================================================
# CONSTANTS AND CONFIGURATION
# ========================================================================================
# --- Load environment variables ---
env_vars = dotenv_values(".env")
USERNAME = env_vars.get("Username", "User")
ASSISTANT_NAME = env_vars.get("Assistantname", "Assistant")

# --- Define file paths ---
CHAT_LOG_FILE = r'Data\ChatLog.json'
DB_DATA_FILE = TempDirectoryPath('Database.data')
RESPONSES_DATA_FILE = TempDirectoryPath('Responses.data')
IMAGE_GEN_DATA_FILE = r"Frontend\Files\ImageGeneration.data"
IMAGE_GEN_SCRIPT = r'Backend\ImageGeneration.py'

# --- Define automation function keywords ---
AUTOMATION_FUNCTIONS = ["open", "close", "play", "system", "content", "google search", "youtube search"]

# --- Default welcome message ---
DEFAULT_MESSAGE = f'''{USERNAME} : Hello {ASSISTANT_NAME}, How are you?
{ASSISTANT_NAME} : Welcome {USERNAME}. I am doing well. How may I help you?'''

# --- Global list to track subprocesses ---
Subprocesses = []


# ========================================================================================
# CHAT HISTORY AND GUI MANAGEMENT FUNCTIONS
# ========================================================================================
def ShowDefaultChatIfNoChats():
    """Initializes chat files with a default message if chat log is empty or missing."""
    try:
        with open(CHAT_LOG_FILE, "r", encoding='utf-8') as f:
            content = f.read()
        if len(content) < 5: # Check if file is practically empty
            raise FileNotFoundError # Treat as if file doesn't exist
    except (FileNotFoundError, json.JSONDecodeError):
        print("ChatLog.json not found or empty. Creating default chat files.")
        with open(DB_DATA_FILE, 'w', encoding='utf-8') as f_db:
            f_db.write("")
        with open(RESPONSES_DATA_FILE, 'w', encoding='utf-8') as f_resp:
            f_resp.write(DEFAULT_MESSAGE)

def ReadChatLogJson():
    """Safely reads and parses the ChatLog.json file."""
    try:
        with open(CHAT_LOG_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
            return json.loads(content) if content else []
    except (FileNotFoundError, json.JSONDecodeError):
        return [] # Return empty list if file is missing, empty, or invalid

def ChatLogIntegration():
    """Formats the chat log from JSON and writes it to the database file for the GUI."""
    json_data = ReadChatLogJson()
    if not json_data:
        return

    formatted_chatlog = ""
    for entry in json_data:
        role = entry.get("role")
        content = entry.get('content', '')
        if role == "user":
            formatted_chatlog += f"{USERNAME}: {content}\n"
        elif role == "assistant":
            formatted_chatlog += f"{ASSISTANT_NAME}: {content}\n"
    
    with open(DB_DATA_FILE, 'w', encoding='utf-8') as file:
        file.write(AnswerModifier(formatted_chatlog))

def ShowChatsOnGUI():
    """Copies content from the database file to the responses file for display."""
    try:
        with open(DB_DATA_FILE, "r", encoding='utf-8') as db_file:
            data = db_file.read()
        
        if data:
            with open(RESPONSES_DATA_FILE, "w", encoding='utf-8') as resp_file:
                resp_file.write(data)
    except FileNotFoundError:
        print(f"{DB_DATA_FILE} not found.")

# ========================================================================================
# CORE EXECUTION LOGIC
# ========================================================================================
def InitialExecution():
    """Runs once on startup to initialize the application state."""
    SetMicrophoneStatus("False")
    ShowTextToScreen("")
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatsOnGUI()

def MainExecution():
    """The main loop for listening, thinking, and responding."""
    SetAssistantStatus("Listening...")
    query = SpeechRecognition()
    
    if not query:
        print("Could not understand audio or no audio detected.")
        return

    ShowTextToScreen(f"{USERNAME} : {query}")
    SetAssistantStatus("Thinking...")
    
    try:
        decisions = FirstLayerDMM(query)
        print(f"\nDecisions: {decisions}\n")
    except Exception as e:
        print(f"Error in FirstLayerDMM: {e}")
        decisions = []

    if not decisions:
        answer = "I'm sorry, I didn't understand that. Could you please rephrase?"
        ShowTextToScreen(f"{ASSISTANT_NAME} : {answer}")
        SetAssistantStatus("Answering...")
        TextToSpeech(answer)
        return

    responses = []
    tasks_to_run = []

    # REFACTORED: Single loop to process all decisions correctly.
    for decision in decisions:
        decision = decision.lower()
        
        # --- Handle Automation ---
        if any(decision.startswith(func) for func in AUTOMATION_FUNCTIONS):
            tasks_to_run.append(decision)
            
        # --- Handle Image Generation ---
        elif decision.startswith("generate "):
            try:
                with open(IMAGE_GEN_DATA_FILE, "w") as file:
                    file.write(f"{decision},True")
                p = subprocess.Popen(['python', IMAGE_GEN_SCRIPT])
                Subprocesses.append(p)
                responses.append("Okay, generating the image for you.")
            except Exception as e:
                print(f"Error starting ImageGeneration.py: {e}")
                responses.append("Sorry, I encountered an error while trying to generate the image.")
        
        # --- Handle Real-time Search ---
        elif decision.startswith("realtime "):
            SetAssistantStatus("Searching...")
            search_query = decision.replace("realtime ", "", 1)
            search_result = RealtimeSearchEngine(QueryModifier(search_query))
            responses.append(search_result)
            
        # --- Handle General Chat ---
        elif decision.startswith("general "):
            chat_query = decision.replace("general ", "", 1)
            chat_response = ChatBot(QueryModifier(chat_query))
            responses.append(chat_response)
            
        # --- Handle Exit Command ---
        elif "exit" in decision:
            final_words = "Goodbye! Have a great day."
            ShowTextToScreen(f"{ASSISTANT_NAME} : {final_words}")
            TextToSpeech(final_words)
            sleep(2) # Give time for speech to finish
            os._exit(0) # Use 0 for clean exit

    # --- Execute Automation Tasks ---
    if tasks_to_run:
        automation_feedback = f"Okay, executing your requests: {', '.join(tasks_to_run)}."
        responses.insert(0, automation_feedback) # Add feedback to the start of the response
        run(Automation(tasks_to_run))
        
    # --- Formulate and Deliver Final Spoken Response ---
    if responses:
        final_answer = ". ".join(r for r in responses if r)
        ShowTextToScreen(f"{ASSISTANT_NAME} : {final_answer}")
        SetAssistantStatus("Answering...")
        TextToSpeech(final_answer)
    else:
        # Fallback if decisions were made but no response was generated (e.g., only automation)
        print("Tasks executed without a verbal response part.")


# ========================================================================================
# THREADING AND APPLICATION START
# ========================================================================================
def FirstThread():
    """Thread for handling the main assistant logic loop."""
    while True:
        if GetMicrophoneStatus() == "True":
            MainExecution()
            SetMicrophoneStatus("False") # Reset mic status after execution
        else:
            if "Available..." not in GetAssistantStatus():
                SetAssistantStatus("Available...")
            sleep(0.1)

def SecondThread():
    """Thread for running the GUI."""
    GraphicalUserInterface()

if __name__ == "__main__":
    InitialExecution()
    
    # Start the main logic in a daemon thread so it closes when the GUI closes
    logic_thread = threading.Thread(target=FirstThread, daemon=True)
    logic_thread.start()
    
    # Run the GUI in the main thread
    SecondThread()