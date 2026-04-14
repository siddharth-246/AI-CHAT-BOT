
"""from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import dotenv_values
import os
import mtranslate as mt

env_vars = dotenv_values(".env")
InputLanguage = env_vars.get("InputLanguage")
HtmlCode = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Speech Recognition</title>
</head>
<body>
    <button id="start" onclick="startRecognition()">Start Recognition</button>
    <button id="end" onclick="stopRecognition()">Stop Recognition</button>
    <p id="output"></p>
    <script>
        const output = document.getElementById('output');
        let recognition;

        function startRecognition() {
            recognition = new webkitSpeechRecognition() || new SpeechRecognition();
            recognition.lang = '';
            recognition.continuous = true;

            recognition.onresult = function(event) {
                const transcript = event.results[event.results.length - 1][0].transcript;
                output.textContent += transcript;
            };

            recognition.onend = function() {
                recognition.start();
            };
            recognition.start();
        }

        function stopRecognition() {
            recognition.stop();
            output.innerHTML = "";
        }
    </script>
</body>
</html>'''
# Fix typo: "recognition.lang" not "recognation.lang"
HtmlCode = HtmlCode.replace("recognition.lang = '';", f"recognition.lang = '{InputLanguage}';")

# Write to the correct file and use the same file for reading
with open(r"Data/VoiceToText.html", "w", encoding="utf-8") as f:
    f.write(HtmlCode)

current_dir = os.getcwd()
Link = f"{current_dir}/Data/VoiceToText.html"

chrome_options = Options()
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.142.86 safari/537.36"
chrome_options.add_argument(f"user-agent={user_agent}")
chrome_options.add_argument("--use-fake-ui-for-media-stream")
chrome_options.add_argument("--use-fake-device-for-media-stream")
chrome_options.add_argument("--headless=new")

service = Service(ChromeDriverManager().install())
drive = webdriver.Chrome(service=service, options=chrome_options)

TempDirPath = rf"{current_dir}\Forntend\Files"

def SetAssistantStatus(Status):
    with open(rf'{TempDirPath}/Status.data', "w", encoding='utf-8') as file:
        file.write(Status)

def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = ["what", "when", "where", "which", "who", "whom", "whose", "why", "how", "can you", "is", "are", "do", "does", "did", "will", "would", "should", "could"]

    if any(word + " " in new_query for word in question_words):
        if new_query[-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if new_query[-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "."
        else:
            new_query += "."

    return new_query.capitalize()

def UniversalTranslator(Text):
    english_Translate = mt.translate(Text, "en", "auto")
    return english_Translate.capitalize()

def SpeechRecognition():
    # Open the HTML file in the browser.
    drive.get("file:///" + Link)
    # Start speech recognition by clicking the start button.
    drive.find_element(by=By.ID, value="start").click()
    while True:
        try:
            Text = drive.find_element(by=By.ID, value="output").text
            if Text:
                drive.find_element(by=By.ID, value="end").click()
                if InputLanguage.lower() == "en" or "en" in InputLanguage.lower():
                    return QueryModifier(Text)
                else:
                    SetAssistantStatus("Translating ... ")
                    return QueryModifier(UniversalTranslator(Text))
        except Exception:
            pass

if __name__ == "__main__":
    try:
        while True:
            Text = SpeechRecognition()
            print(Text)
    finally:
        drive.quit()"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import dotenv_values
import os
import mtranslate as mt

# ========================================================================================
# CONFIGURATION
# ========================================================================================
env_vars = dotenv_values(".env")
InputLanguage = env_vars.get("InputLanguage", "en-US") # Default to en-US if not set
current_dir = os.getcwd()
HTML_FILE_PATH = os.path.join(current_dir, "Data", "VoiceToText.html")
# FIX: Corrected a potential typo from "Forntend" to "Frontend"
TEMP_DIR_PATH = os.path.join(current_dir, "Frontend", "Files")

# ========================================================================================
# HTML SETUP
# ========================================================================================
HtmlCode = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Speech Recognition</title>
</head>
<body>
    <p>Status: <span id="status">Idle</span></p>
    <button id="start" onclick="startRecognition()">Start Listening</button>
    <button id="end" onclick="stopRecognition()">Stop and Clear</button>
    <h3>Output:</h3>
    <p id="output" style="border: 1px solid #ccc; padding: 10px; min-height: 50px;"></p>
    <script>
        const output = document.getElementById('output');
        const status = document.getElementById('status');
        let recognition;

        function startRecognition() {
            if (recognition && recognition.running) {
                console.log("Recognition is already running.");
                return;
            }
            recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.lang = 'en-US'; // This will be replaced by the Python script
            recognition.continuous = true;
            recognition.interimResults = true; // Show results as they come in

            recognition.onstart = function() {
                status.textContent = 'Listening...';
                recognition.running = true;
            };

            recognition.onresult = function(event) {
                let final_transcript = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    if (event.results[i].isFinal) {
                        final_transcript += event.results[i][0].transcript;
                    }
                }
                if (final_transcript) {
                    // Use a separator to distinguish between separate phrases
                    output.textContent += final_transcript + ' | '; 
                }
            };
            
            recognition.onerror = function(event) {
                status.textContent = 'Error: ' + event.error;
                recognition.running = false;
            };

            recognition.onend = function() {
                status.textContent = 'Stopped.';
                recognition.running = false;
            };

            recognition.start();
        }

        function stopRecognition() {
            if (recognition) {
                recognition.stop();
                output.innerHTML = "";
            }
        }
    </script>
</body>
</html>'''

# Dynamically set the language from the .env file
HtmlCode = HtmlCode.replace("recognition.lang = 'en-US';", f"recognition.lang = '{InputLanguage}';")

# Ensure the directory exists and write the HTML file
os.makedirs(os.path.dirname(HTML_FILE_PATH), exist_ok=True)
with open(HTML_FILE_PATH, "w", encoding="utf-8") as f:
    f.write(HtmlCode)

# ========================================================================================
# SELENIUM SETUP
# ========================================================================================
chrome_options = Options()
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
chrome_options.add_argument(f"user-agent={user_agent}")
# FIX: Removed headless and fake media stream arguments. A real UI is needed for microphone access.
# chrome_options.add_argument("--headless=new")
# chrome_options.add_argument("--use-fake-ui-for-media-stream")
# chrome_options.add_argument("--use-fake-device-for-media-stream")

# Add experimental option to automatically grant microphone permission (may not work on all systems)
chrome_options.add_experimental_option("prefs", {
    "profile.default_content_setting_values.media_stream_mic": 1
})

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)
print("WebDriver initialized. A Chrome window should now be open.")

# ========================================================================================
# HELPER FUNCTIONS
# ========================================================================================
def SetAssistantStatus(Status):
    """Writes the assistant's current status to a file."""
    os.makedirs(TEMP_DIR_PATH, exist_ok=True)
    with open(os.path.join(TEMP_DIR_PATH, 'Status.data'), "w", encoding='utf-8') as file:
        file.write(Status)

def QueryModifier(Query):
    """Capitalizes and adds correct punctuation to the query."""
    new_query = Query.lower().strip()
    question_words = ("what", "when", "where", "which", "who", "whom", "whose", "why", "how", "can you", "is", "are", "do", "does", "did", "will", "would", "should", "could")

    if new_query.startswith(question_words):
        if new_query.endswith(('?', '.', '!')):
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if new_query.endswith(('?', '.', '!')):
            new_query = new_query[:-1] + "."
        else:
            new_query += "."
    return new_query.capitalize()

def UniversalTranslator(Text):
    """Translates text from any language to English."""
    return mt.translate(Text, "en", "auto").capitalize()

# ========================================================================================
# CORE SPEECH RECOGNITION FUNCTION
# ========================================================================================
def SpeechRecognition():
    """Starts speech recognition and waits for the user to speak."""
    driver.get("file:///" + HTML_FILE_PATH.replace("\\", "/"))
    driver.find_element(by=By.ID, value="start").click()
    print("Speech recognition started. Please speak into your microphone.")
    
    # IMPROVEMENT: Use WebDriverWait for efficiency instead of a busy-wait loop.
    wait = WebDriverWait(driver, 300) # Wait for up to 5 minutes for speech
    
    try:
        # Wait until the output element is not empty
        wait.until(EC.text_to_be_present_in_element((By.ID, "output"), ' '))
        text = driver.find_element(by=By.ID, value="output").text.replace('|', '').strip()
        
        if text:
            driver.find_element(by=By.ID, value="end").click() # Stop and clear for next time
            if "en" in InputLanguage.lower():
                return QueryModifier(text)
            else:
                SetAssistantStatus("Translating...")
                translated_text = UniversalTranslator(text)
                return QueryModifier(translated_text)
                
    except TimeoutException:
        print("No speech detected within the time limit.")
        driver.find_element(by=By.ID, value="end").click() # Stop and clear
        return None

# ========================================================================================
# MAIN EXECUTION
# ========================================================================================
if __name__ == "__main__":
    try:
        while True:
            print("\nListening for your command...")
            recognized_text = SpeechRecognition()
            if recognized_text:
                print(f"Recognized and processed text: {recognized_text}")
            else:
                print("Could not process any text. Listening again.")
    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")
    finally:
        print("Closing the browser.")
        driver.quit()