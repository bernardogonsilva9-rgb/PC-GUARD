import ctypes, os, subprocess, sys, threading, time
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

BASE=Path(__file__).resolve().parent
APPS=BASE/"apps_to_keep_open.txt"
STARTUP=Path(os.environ.get("APPDATA",""))/r"Microsoft\Windows\Start Menu\Programs\Startup"/"PC_GUARD_START.bat"
ES_CONTINUOUS=0x80000000; ES_SYSTEM_REQUIRED=1; ES_DISPLAY_REQUIRED=2
def awake(on):
    ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS|(ES_SYSTEM_REQUIRED|ES_DISPLAY_REQUIRED if on else 0))
def apps():
    if not APPS.exists(): APPS.write_text("",encoding="utf-8")
    return [x.strip().strip('"') for x in APPS.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
def running(path):
    name=Path(path).name.lower()
    try:
        p=subprocess.run(["tasklist","/FI",f"IMAGENAME eq {name}","/FO","CSV","/NH"],capture_output=True,text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),timeout=5)
        return name in p.stdout.lower()
    except Exception: return False
class App:
 def __init__(self,r):
    self.r=r; self.on=False; self.monitor=True
    r.title("PC GUARD"); r.geometry("480x390"); r.configure(bg="#101827"); r.resizable(False,False)
    tk.Label(r,text="PC GUARD",font=("Segoe UI",25,"bold"),fg="#60a5fa",bg="#101827").pack(pady=18)
    self.status=tk.Label(r,text="● Proteção desligada",fg="#f87171",bg="#101827",font=("Segoe UI",12,"bold")); self.status.pack(pady=8)
    self.btn=tk.Button(r,text="LIGAR PROTEÇÃO",command=self.toggle,bg="#2563eb",fg="white",relief="flat",padx=20,pady=10); self.btn.pack()
    self.start=tk.BooleanVar(value=STARTUP.exists())
    tk.Checkbutton(r,text="Iniciar automaticamente com o Windows",variable=self.start,command=self.startup,bg="#101827",fg="white",selectcolor="#1e293b").pack(pady=14)
    tk.Button(r,text="Adicionar aplicação (.exe)",command=self.add,bg="#334155",fg="white",relief="flat",padx=12,pady=8).pack()
    self.info=tk.Label(r,text=self.summary(),fg="#cbd5e1",bg="#101827",wraplength=430); self.info.pack(pady=12)
    tk.Label(r,text="Não protege contra falhas de energia ou do Windows.",fg="#94a3b8",bg="#101827").pack(side="bottom",pady=14)
    r.protocol("WM_DELETE_WINDOW",r.iconify); threading.Thread(target=self.loop,daemon=True).start()
 def summary(self): return "Aplicações monitorizadas: "+(", ".join(Path(x).name for x in apps()) or "nenhuma")
 def toggle(self):
    self.on=not self.on; awake(self.on)
    self.status.config(text="● JÁ ESTOU LIGADO — proteção ativa" if self.on else "● Proteção desligada",fg="#4ade80" if self.on else "#f87171")
    self.btn.config(text="DESLIGAR PROTEÇÃO" if self.on else "LIGAR PROTEÇÃO")
 def startup(self):
    try:
      if self.start.get():
        STARTUP.parent.mkdir(parents=True,exist_ok=True)
        STARTUP.write_text(f'@echo off\nstart "" "{sys.executable}" "{Path(__file__).resolve()}" --startup\n',encoding="utf-8")
      elif STARTUP.exists(): STARTUP.unlink()
    except Exception as e: self.start.set(STARTUP.exists()); messagebox.showerror("Erro",str(e))
 def add(self):
    p=filedialog.askopenfilename(filetypes=[("Aplicações Windows","*.exe")])
    if p:
      a=apps()
      if p not in a: a.append(p); APPS.write_text("\n".join(a)+"\n",encoding="utf-8")
      self.info.config(text=self.summary())
 def loop(self):
    while self.monitor:
      if self.on:
       for p in apps():
        if Path(p).is_file() and not running(p):
         try: subprocess.Popen([p],cwd=str(Path(p).parent))
         except Exception: pass
      time.sleep(12)
def main():
 r=tk.Tk(); a=App(r)
 if "--startup" in sys.argv: r.after(1000,lambda:messagebox.showinfo("PC GUARD","JÁ ESTOU LIGADO!\nAtiva a proteção na janela."))
 r.mainloop(); a.monitor=False; awake(False)
if __name__=="__main__":
 if sys.platform!="win32": raise SystemExit("PC GUARD foi criado para Windows.")
 main()
