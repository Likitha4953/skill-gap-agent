import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    sr = None
    SPEECH_RECOGNITION_AVAILABLE = False

class DocumentParser:
    @staticmethod
    def parse_pdf(file_path_or_bytes) -> str:
        text = ""
        try:
            if isinstance(file_path_or_bytes, bytes):
                doc = fitz.open(stream=file_path_or_bytes, filetype="pdf")
            else:
                doc = fitz.open(file_path_or_bytes)
                
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                page_text = page.get_text()
                text += f"--- Page {page_num + 1} ---\n{page_text}\n"
        except Exception as e:
            print(f"PDF Parsing error: {e}")
            return ""
        return text

    @staticmethod
    def parse_image(file_path_or_bytes) -> str:
        text = ""
        try:
            if isinstance(file_path_or_bytes, bytes):
                image = Image.open(io.BytesIO(file_path_or_bytes))
            else:
                image = Image.open(file_path_or_bytes)
            
            # Simple wrapper around tesseract
            text = pytesseract.image_to_string(image)
        except pytesseract.TesseractNotFoundError:
            text = "[ERROR] Tesseract OCR is not installed or not in PATH. Image parsing failed."
            print(text)
        except Exception as e:
            text = f"[ERROR] Image parsing failed: {e}"
            print(text)
        return text

class SpeechParser:
    @staticmethod
    def is_available() -> bool:
        return SPEECH_RECOGNITION_AVAILABLE

    @staticmethod
    def recognize_speech_from_mic() -> str:
        if not SPEECH_RECOGNITION_AVAILABLE:
            return "[ERROR] Speech Recognition dependencies are not installed."
            
        recognizer = sr.Recognizer()
        text = ""
        try:
            # Note: pyaudio must be installed for this to work
            with sr.Microphone() as source:
                print("Adjusting for ambient noise... Please wait.")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Listening... Speak now.")
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
                print("Processing speech...")
                
            text = recognizer.recognize_google(audio)
            print(f"Recognized: {text}")
        except sr.WaitTimeoutError:
            print("Listening timed out while waiting for phrase to start")
            text = "[ERROR] Speech timeout."
        except sr.UnknownValueError:
            print("Google Web Speech API could not understand audio")
            text = "[ERROR] Speech not understood."
        except sr.RequestError as e:
            print(f"Could not request results from Google Web Speech API; {e}")
            text = f"[ERROR] Speech API unavailable: {e}"
        except Exception as e:
            print(f"Microphone access failed (is PyAudio installed?): {e}")
            text = f"[ERROR] Microphone failure: {e}"
            
        return text
