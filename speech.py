"""Speech-to-text helper (Google web service, needs internet)."""

def transcribe_audio(filename, language="en-IN"):
    try:
        import speech_recognition as sr
    except ImportError as exc:
        raise RuntimeError("Speech-to-text needs SpeechRecognition. Install requirements.txt.") from exc

    recognizer = sr.Recognizer()
    recognizer.operation_timeout = 20
    with sr.AudioFile(filename) as source:
        audio = recognizer.record(source)
    try:
        return recognizer.recognize_google(audio, language=language)
    except sr.UnknownValueError:
        return ""
    except (sr.RequestError, TimeoutError) as exc:
        raise RuntimeError("Speech recognition service is unavailable. You can type your answer instead.") from exc
