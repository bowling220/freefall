# Windows desktop preview

Experimental and untested on Windows. Requires Windows 10/11 and Python 3.11+ with Tkinter. Run from a normal, non-elevated PowerShell session:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\windows\install.ps1
```

After installation:

```powershell
.\.venv\Scripts\python.exe windows\launcher.py
```

Choose fake:demo for a scripted dry run, or configure a supported provider using environment variables before starting the launcher. The launcher inherits those variables and does not persist keys. Screen and microphone data may be sent to the selected provider; do not capture sensitive material. The desktop preview intentionally never enables input injection. The existing experimental CLI remains separate.

Not implemented: native overlay, background mode, Windows UI Automation, continuous live voice, private window capture, installer packaging. Validate screen capture, microphone, provider connectivity and cancellation on a real Windows machine before expanding the desktop client. No Windows runtime verification has been performed on this branch.
