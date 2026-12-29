import threading, tkinter as tk
BG,CARD,NAVY,BLUE,MUTED="#F3F6FB","#FFFFFF","#17233C","#356AE6","#65718A"
STYLES={"primary":(BLUE,"#2858C7","white"),"soft":("#E3EAFB","#CDD9F7",NAVY),"dark":("#2B3A5C","#3A4C75","white"),"danger":("#B3261E","#8C1D18","white")}

class Button(tk.Label):
    """Label-based: macOS ignores the background colour of tk.Button."""
    def __init__(self,master,text,command,style="primary",**kw):
        self.base,self.hover,self.fg=STYLES[style]; self.command=command; self.enabled=True
        super().__init__(master,text=text,bg=self.base,fg=self.fg,padx=16,pady=9,cursor="hand2",font=("Helvetica",12,"bold"),takefocus=1,highlightthickness=2,highlightbackground=self.base,highlightcolor="#F2B134",**kw)
        self.bind("<Enter>",lambda e:self.paint(self.hover)); self.bind("<Leave>",lambda e:self.paint(self.base))
        self.bind("<ButtonPress-1>",lambda e:self.paint(NAVY if style!="dark" else BLUE,"white"))
        self.bind("<ButtonRelease-1>",self.click); self.bind("<Return>",self.click); self.bind("<space>",self.click)
    def paint(self,bg,fg=None):
        if self.enabled: self.config(bg=bg,fg=fg or self.fg)
    def click(self,e):
        if not self.enabled: return
        self.paint(self.base); self.command()
    def enable(self,on=True):
        self.enabled=on
        self.config(bg=self.base if on else "#D5DAE3",fg=self.fg if on else "#4A5265",cursor="hand2" if on else "arrow")

def run_bg(widget,work,done):
    """Run work() off the UI thread; call done(result, error) on the UI thread."""
    box=[]
    def job():
        try: box.append((work(),None))
        except Exception as exc: box.append((None,exc))
    def poll():
        if not widget.winfo_exists(): return
        if box: done(*box[0])
        else: widget.after(100,poll)
    threading.Thread(target=job,daemon=True).start(); poll()
