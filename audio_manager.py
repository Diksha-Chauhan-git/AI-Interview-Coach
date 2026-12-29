"""Non-blocking recorder: start, pause, resume, stop, play."""
import os, tempfile, time, wave, subprocess
RATE=16000

class Recorder:
    def __init__(self):
        self.stream=None; self.chunks=[]; self.paused=False; self.path=None; self.player=None

    def start(self):
        if self.stream: return
        try: import sounddevice as sd
        except (ImportError,OSError) as exc: raise RuntimeError("Recording needs sounddevice: pip install -r requirements.txt") from exc
        self.discard(); self.chunks=[]; self.paused=False
        def collect(data,frames,t,status):
            if not self.paused: self.chunks.append(bytes(data))
        try:
            self.stream=sd.RawInputStream(samplerate=RATE,channels=1,dtype="int16",callback=collect)
            self.stream.start()
        except Exception as exc:
            self.close()
            raise RuntimeError("No microphone available. Check System Settings > Privacy & Security > Microphone.") from exc

    def seconds(self):
        return sum(map(len,self.chunks))/(RATE*2)

    def stop(self):
        self.close()
        fd,self.path=tempfile.mkstemp(suffix=".wav"); os.close(fd)
        with wave.open(self.path,"wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(b"".join(self.chunks))
        return self.path

    def play(self):
        if self.path: self.player=subprocess.Popen(["afplay",self.path])

    def close(self):
        if self.stream:
            self.stream.close(); self.stream=None

    def discard(self):
        if self.player and self.player.poll() is None: self.player.terminate()
        if self.path and os.path.exists(self.path): os.remove(self.path)
        self.path=None
