"""Offline voice using the macOS 'say' command."""
import shutil, subprocess
VOICES={("English","Female"):"Samantha",("English","Male"):"Daniel",("Hindi","Female"):"Lekha"}
_proc=None

def stop():
    if _proc and _proc.poll() is None: _proc.terminate()

def speak(text,language="English",gender="Female",rate=175):
    global _proc
    stop()
    if not shutil.which("say"): return False
    voice=VOICES.get((language,gender)) or VOICES.get((language,"Female"))
    installed=subprocess.run(["say","-v","?"],capture_output=True,text=True).stdout
    cmd=["say","-r",str(rate)]+(["-v",voice] if voice in installed else [])
    _proc=subprocess.Popen(cmd+["--",text])
    return True

def speaking():
    return bool(_proc and _proc.poll() is None)
