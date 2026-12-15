# Windows desktop preview
# Uses the existing CLI safety gate. No automatic live input.
import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from queue import Queue, Empty

def main():
    if sys.platform != "win32":
        raise SystemExit("This launcher is for Windows.")
    root = tk.Tk()
    root.title("Freefall — Windows preview")
    root.geometry("760x560")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(7, weight=1)
    provider = tk.StringVar(value="fake:demo")
    task = tk.StringVar()
    voice = tk.BooleanVar()
    queue = Queue()
    state = {"process": None, "busy": False}
    ttk.Label(root, text="Freefall for Windows", font=("Segoe UI", 20)).grid(row=0, column=0, sticky="w", padx=16, pady=10)
    ttk.Label(root, text="Dry-run preview: no clicks or typing. Screen and voice may be sent to your selected provider.").grid(row=1, column=0, sticky="w", padx=16)
    ttk.Label(root, text="Provider (API keys inherited from your environment)").grid(row=2, column=0, sticky="w", padx=16)
    ttk.Entry(root, textvariable=provider).grid(row=3, column=0, sticky="ew", padx=16)
    ttk.Entry(root, textvariable=task).grid(row=4, column=0, sticky="ew", padx=16, pady=8)
    ttk.Checkbutton(root, text="Use microphone instead of typed task", variable=voice).grid(row=5, column=0, sticky="w", padx=16)
    bar = ttk.Frame(root)
    bar.grid(row=6, column=0, sticky="ew", padx=16, pady=8)
    log = tk.Text(root, wrap="word", font=("Consolas", 11))
    log.grid(row=7, column=0, sticky="nsew", padx=16, pady=8)
    log.configure(state="disabled")
    def append(line):
        log.configure(state="normal")
        log.insert("end", line)
        log.see("end")
        log.configure(state="disabled")
    def launch(args):
        if state["busy"]:
            return
        state["busy"] = True
        run_button.configure(state="disabled")
        doctor_button.configure(state="disabled")
        def worker():
            try:
                p = subprocess.Popen([sys.executable, "-u", "-m", "freefall.cli", *args],
                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding="utf-8", errors="replace",
                    env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                    creationflags=subprocess.CREATE_NO_WINDOW)
                state["process"] = p
                with p.stdout:
                    for line in p.stdout:
                        queue.put(line)
                queue.put(f"\nExit code: {p.wait()}\n")
            except Exception as exc:
                queue.put(f"Launcher error: {exc}\n")
            finally:
                state["process"] = None
                queue.put(None)
        threading.Thread(target=worker, daemon=True).start()
    def run():
        spec = provider.get().strip()
        if not spec or (not voice.get() and not task.get().strip()):
            messagebox.showerror("Missing input", "Enter a provider and task, or select microphone.")
            return
        if not messagebox.askokcancel("Privacy", "Allow this run to capture your screen and, if selected, microphone? The configured provider may receive this data."):
            return
        args = ["run", "--dry-run", "--provider", spec, "--decider", "local", "--capture-backend", "mss"]
        args += ["--voice"] if voice.get() else ["--text", task.get()]
        launch(args)
    def stop():
        p = state["process"]
        if p is not None and p.poll() is None:
            p.terminate()
    def close():
        if state["busy"]:
            stop()
            root.after(100, close)
        else:
            root.destroy()
    def poll():
        try:
            while True:
                line = queue.get_nowait()
                if line is None:
                    state["busy"] = False
                    run_button.configure(state="normal")
                    doctor_button.configure(state="normal")
                else:
                    append(line)
        except Empty:
            pass
        root.after(100, poll)
    run_button = ttk.Button(bar, text="Run dry-run", command=run)
    run_button.pack(side="left")
    doctor_button = ttk.Button(bar, text="Doctor", command=lambda: launch(["doctor"]))
    doctor_button.pack(side="left", padx=8)
    ttk.Button(bar, text="Stop", command=stop).pack(side="left")
    root.protocol("WM_DELETE_WINDOW", close)
    root.bind("<Escape>", lambda event: stop())
    root.after(100, poll)
    root.mainloop()

if __name__ == "__main__":
    main()
