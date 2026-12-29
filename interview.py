import math, time, tkinter as tk
from tkinter import messagebox
import ai_interviewer as ai, tts_engine as tts
from audio_manager import Recorder
from database import save_report
from ml_scoring import rating_label
from ui import *

class InterviewScreen(tk.Frame):
    def __init__(self,master,cfg,on_home,on_finished):
        super().__init__(master,bg=NAVY)
        self.cfg,self.on_home,self.on_finished=cfg,on_home,on_finished
        self.history=[]; self.question=""; self.rec=Recorder(); self.camera=None; self.started=None; self.busy=False; self.tick_n=0
        self.build(); self.toggle_camera(); self.tick()

    def build(self):
        top=tk.Frame(self,bg=NAVY); top.pack(fill="x",padx=20,pady=10)
        self.timer=tk.Label(top,text="00:00",bg=NAVY,fg="white",font=("Menlo",16)); self.timer.pack(side="left")
        Button(top,"End interview",self.end,"danger").pack(side="right")
        self.status=tk.Label(top,text="",bg=NAVY,fg="#B9C8EA"); self.status.pack(side="right",padx=15)
        body=tk.Frame(self,bg=NAVY); body.pack(fill="both",expand=True,padx=14)
        body.columnconfigure((0,1),weight=1,uniform="p"); body.rowconfigure(0,weight=1)
        left=tk.Frame(body,bg="#22304F"); left.grid(row=0,column=0,sticky="nsew",padx=6)
        right=tk.Frame(body,bg="#22304F"); right.grid(row=0,column=1,sticky="nsew",padx=6)
        self.avatar=tk.Canvas(left,width=200,height=170,bg="#22304F",highlightthickness=0); self.avatar.pack(pady=6)
        self.avatar.create_oval(45,10,155,135,fill="#8FA8E8",outline="")
        for x in (75,115): self.avatar.create_oval(x,55,x+10,65,fill=NAVY)
        self.mouth=self.avatar.create_oval(80,95,120,99,fill=NAVY)
        self.state=tk.Label(left,text="Ready",bg="#22304F",fg="#F2B134",font=("Helvetica",12,"bold")); self.state.pack()
        tk.Label(left,text="Asha, AI interviewer (animated avatar)",bg="#22304F",fg="#B9C8EA").pack()
        self.q=tk.Label(left,text="Check your camera, then press Begin.",bg="#22304F",fg="white",font=("Helvetica",15),wraplength=360); self.q.pack(fill="x",padx=12,pady=10)
        self.q.bind("<Configure>",lambda e:self.q.config(wraplength=e.width-10))
        row=tk.Frame(left,bg="#22304F"); row.pack(pady=4)
        self.begin=Button(row,"Begin interview",self.start); self.begin.pack(side="left",padx=4)
        Button(row,"Replay question",lambda:self.question and not self.rec.stream and self.say(self.question),"dark").pack(side="left",padx=4)
        self.video=tk.Label(right,text="Camera off",bg="#111B30",fg="white"); self.video.pack(fill="both",expand=True,padx=8,pady=8)
        self.video.pack_propagate(False)
        self.cam_btn=Button(right,"Camera off",self.toggle_camera,"dark"); self.cam_btn.pack(pady=(0,8))

        bottom=tk.Frame(self,bg=BG); bottom.pack(side="bottom",fill="x",before=body)
        row=tk.Frame(bottom,bg=BG); row.pack(fill="x",padx=20,pady=8)
        self.b_rec=Button(row,"Record",self.record); self.b_pause=Button(row,"Pause",self.pause,"soft")
        self.b_stop=Button(row,"Stop",self.stop,"soft"); self.b_play=Button(row,"Play back",self.rec.play,"soft")
        for b in (self.b_rec,self.b_pause,self.b_stop,self.b_play): b.pack(side="left",padx=(0,8)); b.enable(False)
        self.b_next=Button(row,"Submit answer",self.submit); self.b_next.pack(side="right"); self.b_next.enable(False)
        self.keep=tk.BooleanVar()
        tk.Checkbutton(row,text="Keep my recordings on this Mac",variable=self.keep,bg=BG,fg=NAVY).pack(side="right",padx=10)
        self.box=tk.Text(bottom,height=5,wrap="word",font=("Helvetica",13),bg="white",fg=NAVY,insertbackground=NAVY,padx=10,pady=8)
        self.box.pack(fill="x",padx=20,pady=(0,12))

    def say(self,text):
        c=self.cfg
        try:
            if not tts.speak(text,c["language"],c["voice"],c["rate"]): self.status.config(text="Voice needs macOS; read the question.")
        except OSError as exc: self.status.config(text=str(exc))

    def start(self):
        self.begin.enable(False); self.started=time.time(); self.ask_next()

    def ask_next(self):
        self.busy=True; self.q.config(text="Preparing the next question…")
        for b in (self.b_rec,self.b_pause,self.b_stop,self.b_play,self.b_next): b.enable(False)
        run_bg(self,lambda:ai.next_question(self.cfg,self.history),self.got_question)

    def got_question(self,result,error):
        if error: return messagebox.showerror("Question failed",str(error))
        self.question,source=result; self.busy=False
        self.q.config(text=self.question); self.box.delete("1.0","end")
        self.status.config(text=f"Question {len(self.history)+1} of {self.cfg['count']} · {source}")
        hello="" if self.history else ("नमस्ते, मैं आशा हूँ। " if self.cfg["language"]=="Hindi" else "Hello, I'm Asha, your AI interviewer. Welcome. ")
        self.say(hello+self.question); self.b_rec.enable(); self.b_next.enable()

    def record(self):
        tts.stop()
        try: self.rec.start()
        except RuntimeError as exc: return messagebox.showwarning("Microphone",str(exc))
        self.b_rec.enable(False); self.b_play.enable(False); self.b_next.enable(False); self.b_pause.enable(); self.b_stop.enable()

    def pause(self):
        self.rec.paused=not self.rec.paused
        self.b_pause.config(text="Resume" if self.rec.paused else "Pause")

    def stop(self):
        path=self.rec.stop(); self.busy=True
        if self.keep.get():
            import shutil; from pathlib import Path
            folder=Path(__file__).with_name("recordings"); folder.mkdir(exist_ok=True)
            shutil.copy(path,folder/f"{int(time.time())}.wav")
        self.b_pause.config(text="Pause"); self.b_pause.enable(False); self.b_stop.enable(False); self.status.config(text="Transcribing…")
        def work():
            from speech import transcribe_audio
            return transcribe_audio(path,"hi-IN" if self.cfg["language"]=="Hindi" else "en-IN")
        def done(text,error):
            self.busy=False; self.b_rec.enable(); self.b_play.enable(); self.b_next.enable()
            if text: self.box.delete("1.0","end"); self.box.insert("end",text)
            self.status.config(text=str(error) if error else ("Review your transcript, then submit." if text else "No speech recognised. Retry or type."))
        run_bg(self,work,done)

    def submit(self):
        answer=self.box.get("1.0","end").strip()
        if not answer: return messagebox.showwarning("Answer required","Record or type an answer first.")
        tts.stop(); self.rec.discard()
        self.history.append({"question":self.question,"answer":answer})
        over=time.time()-self.started>self.cfg["minutes"]*60
        if len(self.history)<self.cfg["count"] and not over: self.ask_next()
        else: self.finish()

    def finish(self):
        self.busy=True; self.q.config(text="Thank you, that ends the interview. Preparing your report…"); self.say("Thank you. That ends the interview.")
        for b in (self.b_rec,self.b_play,self.b_next): b.enable(False)
        seconds=int(time.time()-self.started)
        def done(result,error):
            if error: return messagebox.showerror("Report failed",str(error))
            analyses,source=result
            score=round(sum(a["score"] for a in analyses)/len(analyses))
            try: save_report(self.cfg["category"],score,[dict(h,analysis=a) for h,a in zip(self.history,analyses)])
            except Exception as exc: messagebox.showwarning("Not saved",str(exc))
            report={"category":self.cfg["category"],"score":score,"label":rating_label(score),"answers":self.history,"analyses":analyses,"source":source,"seconds":seconds}
            self.say(f"Your score is {score} out of 100. {rating_label(score)}."); self.on_finished(report)
        run_bg(self,lambda:ai.evaluate(self.cfg,self.history),done)

    def end(self):
        if messagebox.askyesno("End interview","End now? This interview will not be saved."): tts.stop(); self.on_home()

    def toggle_camera(self):
        if self.camera:
            self.camera.release(); self.camera=None; self.video.config(image="",text="Camera off"); self.video.image=None; self.cam_btn.config(text="Camera on"); return
        try:
            from camera import Camera
            from PIL import Image
            self.camera=Camera(); self.cam_btn.config(text="Camera off")
        except (ImportError,RuntimeError) as exc:
            self.video.config(text=f"{exc}\nAllow Terminal in Privacy & Security > Camera.",wraplength=320); self.cam_btn.config(text="Camera on")

    def tick(self):
        self.tick_n+=1
        if self.camera:
            frame=self.camera.read_frame()
            if frame is not None:
                from PIL import Image, ImageTk
                image=Image.fromarray(frame[:,::-1]); image.thumbnail((max(self.video.winfo_width(),320),max(self.video.winfo_height(),200)))
                self.video.image=ImageTk.PhotoImage(image); self.video.config(image=self.video.image,text="")
        talking=tts.speaking(); h=6+int(9*abs(math.sin(self.tick_n))) if talking else 2
        self.avatar.coords(self.mouth,80,97-h,120,97+h)
        if self.rec.stream: state=f"{'Paused' if self.rec.paused else '● Recording'} {int(self.rec.seconds())}s"
        else: state="Speaking" if talking else ("Processing…" if self.busy else ("Listening" if self.question else "Ready"))
        self.state.config(text=state)
        if self.started: self.timer.config(text="%02d:%02d"%divmod(int(time.time()-self.started),60))
        self.job=self.after(60,self.tick)

    def destroy(self):
        if getattr(self,"job",None): self.after_cancel(self.job)
        tts.stop(); self.rec.close(); self.rec.discard()
        if self.camera: self.camera.release(); self.camera=None
        super().destroy()
