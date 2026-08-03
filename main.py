import speech_recognition as sr
import webbrowser
import pyttsx3
import threading
import time
import musicLibrary
import requests

recognizer = sr.Recognizer()
newsapi = "7c7535acef9046b29c2a27b128ff048c"

def _speak_worker(text):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print(f"TTS error: {e}")

def speak(text, wait_short=True):
    t = threading.Thread(target=_speak_worker, args=(text,), daemon=True)
    t.start()
    if wait_short:
        time.sleep(0.18)

def processCommand(command):
    if not command:
        speak("Sorry, I didn't catch that.")
        return

    command = command.lower().strip()
    print("Processing command:", command)

    try:
        if "open google" in command:
            speak("Opening Google")
            webbrowser.open("https://www.google.com")

        elif "open youtube" in command:
            speak("Opening YouTube")
            webbrowser.open("https://www.youtube.com")

        elif "open github" in command:
            speak("Opening GitHub")
            webbrowser.open("https://www.github.com")

        elif "open facebook" in command:
            speak("Opening Facebook")
            webbrowser.open("https://www.facebook.com")

        elif "open linkedin" in command:
            speak("Opening LinkedIn")
            webbrowser.open("https://in.linkedin.com/")

        elif "news" in command:
            r = requests.get(f"https://newsapi.org/v2/top-headlines?country=us&apiKey={newsapi}")
            if r.status_code == 200:
                data = r.json()
                articles = data.get("articles", [])
                for article in articles[:5]:  # limit to 5 headlines
                    print(article['title'])
                    speak(article['title'])
            else:
                speak("Sorry, I couldn't fetch the news right now.")

        elif command.startswith("play"):
            parts = command.split(maxsplit=1)
            if len(parts) < 2 or not parts[1].strip():
                speak("Please tell me which song to play.")
                return
            song = parts[1].strip().lower()
            try:
                link = musicLibrary.music[song]
                speak(f"Playing {song}")
                webbrowser.open(link)
            except KeyError:
                speak(f"I don't have {song} in the library.")
                print(f"Song not found: {song}")

        else:
            speak("Sorry, I don't understand that command.")
    except Exception as e:
        print(f"Error while processing command: {e}")
        speak("There was an error executing that command.")

if __name__ == "__main__":
    speak("Initializing Jarvis", wait_short=False)
    print("Jarvis initialized.")

    while True:
        try:
            with sr.Microphone() as source:
                print("Listening for wake word...")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=3, phrase_time_limit=2)

            try:
                wake_word = recognizer.recognize_google(audio)
            except sr.UnknownValueError:
                print("Could not understand wake word audio.")
                continue
            except sr.RequestError as e:
                print(f"Speech recognition request failed: {e}")
                continue

            print("You said (wake):", wake_word)

            if "jarvis" in wake_word.lower():
                speak("Yes, I am listening")
                time.sleep(0.25)

                with sr.Microphone() as source:
                    print("Jarvis is listening for command...")
                    recognizer.adjust_for_ambient_noise(source, duration=0.4)
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=6)

                try:
                    command = recognizer.recognize_google(audio)
                except sr.UnknownValueError:
                    print("Sorry, I couldn't understand the command.")
                    speak("Sorry, I couldn't understand what you said.")
                    continue
                except sr.RequestError as e:
                    print(f"Speech recognition request failed: {e}")
                    speak("Sorry, speech recognition service is unavailable.")
                    continue

                print("Command:", command)
                processCommand(command)

        except sr.WaitTimeoutError:
            print("Listening timed out.")
            continue
        except KeyboardInterrupt:
            print("Exiting Jarvis.")
            break
        except Exception as e:
            print(f"Jarvis error: {e}")
            time.sleep(0.1)
            speak("An unexpected error occurred.")
