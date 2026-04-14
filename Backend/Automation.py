from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import os

env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")


classes = ["zCubwf", "hgKElc", "LTKOO sY7ric", "Z0LcW", "gsrt vk_bk FzvWSb YwPhnf", "pclqee", 
           "tw-Data-text tw-text-small tw-ta", "IZ6rdc" "05uR6d LTK00", "vlzY6d", "webanswers-webanswers_table___webanswers-table"
           , "dDoNo ikb4Bb gsrt", "sXLa0e", "LWkfKe", "VQF4g", "qv3Wpe", "kno-rdesc", "SPZz6b"]

useragent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.75 Safari/537.36"

client = Groq(api_key=GroqAPIKey)

professional_responses = [
    "Your satisfaction is my top priority; feel free to reach out with any questions or concerns.",
    "I am at your service for any further assistance you may require.",
    "Please do not hesitate to contact me for any additional support or information.",
]

messages = []

SystemChatBot = [{"role" : "system", "content" : f"Hello, I am {os.environ['username']}, You'r a content writer. You hava to write content like letter."}]

def GoogleSearch(Topic):
    search(Topic)
    return True

def Content (Topic):


    def OpenNotepad(File):
        default_text_editor = 'notepad.exe'
        subprocess.Popen([default_text_editor, File])

    def ContentWriterAI(prompt):
        messages.append({"role": "user", "content" : f"{prompt}" })
        completion = client.chat.completions.create(
            model = "mixtral-8x7b-32768",
            messages = SystemChatBot + messages,
            max_tokens = 2048,
            temperature = 0.7,
            top_p = 1,
            stream = True,
            stop = None
        )
        Answer = ""

        for chuck in completion:
            if chuck.choices[0].delta.content:
                Answer += chuck.choices[0].delta.content
        
        Answer = Answer.replace("</s>", "")
        messages.append({"role": "assistant", "content" : Answer })
        return Answer

    
    Topic : str = Topic.replace("Content", "")
    ContentByAi = ContentWriterAI(Topic)

    with open(rf"Data\{Topic.lower().replace(' ', '')}.txt", "w", encoding = "utf-8") as file:
        file.write(ContentByAi)
        file.close()

    OpenNotepad(rf"Data\{Topic.lower().replace(' ', '')}.txt")
    return True
def YouTubeSearch(Topic):
    try:
        Url4Search = f"https://www.youtube.com/results?search_query={Topic}"
        webopen(Url4Search)  # Use webopen for consistency
        return True
    except Exception as e:
        print(f"Error in YouTubeSearch: {e}")
        return False

def PlayYouTube(query):
    try:
        playonyt(query)
        return True
    except Exception as e:
        print(f"Error in PlayYouTube: {e}")
        return False
    

def OpenApp(app, sess=requests.Session()):
    try:
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True
    except Exception as e:
        print(f"AppOpener failed: {e}")
        def extract_links(html):
            if html is None:
                return []
            soup = BeautifulSoup(html, 'html.parser')
            links = soup.find_all('a', {'jsname': 'UWcKNB'})
            return [link.get('href') for link in links if link.get('href')]

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-agent": useragent}
            response = sess.get(url, headers=headers)
            if response.status_code == 200:
                return response.text
            else:
                print("Failed to retrieve search results.")
            return None

        html = search_google(app)
        links = extract_links(html)
        if links:
            webopen(links[0])
            return True
        else:
            print("No links found for app.")
            return False
        
    
def CloseApp(app):
    if "chrome" in app:
        pass
    else:
        try:
            close(app, match_closest = True, output = True, throw_error= True)
            return True
        except:
            return False


def System(command):
    def mute():
        keyboard.press_and_release("volume mute")
        
    def unmute():
        keyboard.press_and_release("volume mute")

    def volume_up():
        keyboard.press_and_release("volume up")

    def volume_down():
        keyboard.press_and_release("volume down")

    if command == "mute":
        mute()
    elif command == "unmute":
        unmute()
    elif command == "volume up":
        volume_up()
    elif command == "volume down":
        volume_down()
    
    return True

async def TranslateAndExecute(commands: list[str]):
    funcs = []
    for command in commands:
        cmd = command.strip().lower()
        if cmd.startswith("open"):
            if "open it" in cmd or "open file" in cmd:
                pass
            else:
                fun = asyncio.to_thread(OpenApp, cmd.removeprefix("open").strip())
                funcs.append(fun)
        elif cmd.startswith("general"):
            pass
        elif cmd.startswith("realtime"):
            pass
        elif cmd.startswith("close"):
            fun = asyncio.to_thread(CloseApp, cmd.removeprefix("close").strip())
            funcs.append(fun)
        elif cmd.startswith("play"):
            fun = asyncio.to_thread(PlayYouTube, cmd.removeprefix("play").strip())
            funcs.append(fun)
        elif cmd.startswith("content"):
            fun = asyncio.to_thread(Content, cmd.removeprefix("content").strip())
            funcs.append(fun)
        elif cmd.startswith("google search"):
            fun = asyncio.to_thread(GoogleSearch, cmd.removeprefix("google search").strip())
            funcs.append(fun)
        elif cmd.startswith("youtube search"):
            fun = asyncio.to_thread(YouTubeSearch, cmd.removeprefix("youtube search").strip())
            funcs.append(fun)
        elif cmd.startswith("system"):
            fun = asyncio.to_thread(System, cmd.removeprefix("system").strip())
            funcs.append(fun)
        else:
            print(f"NO function found. For {command}")

    results = await asyncio.gather(*funcs)
    return results

async def Automation(commands: list[str]):
    results = await TranslateAndExecute(commands)
    for i, result in enumerate(results):
        print(f"Task {i+1} result: {result}")
    return True

if __name__ == "__main__":
    asyncio.run(Automation(["open settings", "open notepad", "play shape of you on Youtube"]))