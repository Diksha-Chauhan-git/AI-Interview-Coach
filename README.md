# AI Interview Coach — Tkinter Desktop App

## MacBook Air M1 setup
    brew install python@3.12 python-tk@3.12
    cd AI_Interview_Coach
    python3.12 -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env
    python main.py

**AI setup:** create a key at console.anthropic.com (paid API) and put it in `.env`. With AI on, your role, notes and answers are sent to Anthropic. Without a key you get a fixed English question bank and heuristic scores.

**Voice:** macOS `say`, offline; volume follows the Mac. Add Lekha (Hindi) under System Settings > Accessibility > Spoken Content.

## Test checklist
1. Allow Camera and Microphone for Terminal when asked (restart Terminal after).
2. Open the interview room: the preview shows; toggle it off and on.
3. Begin: the question is spoken and the status line says AI or Offline.
4. Record, pause, resume, stop, play back, edit the transcript, submit.
5. Finish and confirm the report appears in history.


A starter desktop application for practicing HR, Technical and Behavioral interviews.

## Important limitations
This is a working starter/MVP, not a validated hiring or psychological assessment system.
- The current score is a transparent heuristic based on text length, sentence count, filler words and vocabulary-length signals. It is not a trained ML model.
- Audio transcription uses Google's online speech recognition service through SpeechRecognition and requires internet access.
- The webcam is a preview only; video is never saved or analysed.
- No facial emotion, confidence, honesty, personality, or employability inference is performed. Such inferences from facial appearance are unreliable and should not be used to make hiring decisions.
- Do not enter confidential interview or personal information unless you are comfortable storing it locally in the SQLite database.
