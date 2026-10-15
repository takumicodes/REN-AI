# 🪐 REN-AI: Autonomous Cognitive Assistant & Desktop System

**REN-AI** is a next-generation, local-first autonomous cognitive assistant and Windows desktop system designed to adapt, learn, monitor, and optimize your machine. Built on a modular Python core with high-performance neon cyber HUDs, REN-AI doesn't just respond to prompts—it autonomously writes its own code skills, patches its own errors, educates itself by reading books during sleep cycles, and silently observes Windows system health with **100% human-driven control and zero AI slop**.

---

## 🚀 Key Features

### 1. 🖥️ REN-AI Windows Control Center (`Ren_Desktop_Assistant/`) [v1.3.0]
* **Pure Windows Native GUI & Standalone EXE:** Launch `Ren Desktop Assistant.exe` for an instant, high-DPI cyber Control Center without command-line dependencies or external runtimes.
* **Genuine Windows System Tray Integration:** Powered by `pystray` and `Pillow`. Minimizes cleanly to the notification area with dynamic hover tooltips (`CPU: X% | RAM: Y% | Disk: Z%`), left-click restore/minimize toggle, and right-click menu (Open, Pause, Resume, Settings, Exit).
* **Single-Instance Enforcement & Loopback IPC Wakeup:** Windows Named Mutex (`RenControlCenterSingleInstanceMutex`) combined with a localhost socket server (`127.0.0.1:52418`). Launching a duplicate instance immediately signals the running instance to wake up, de-minimize, and focus.
* **14 Specialized Control Centers:**
  * 📊 **Dashboard:** Real-time hardware telemetry gauges, live Cyber Canvas sparkline charts (60s ring buffers for CPU Cyan `#00f3ff` & RAM Purple `#bc13fe`), active context detection, and pending human-driven recommendations.
  * ⚡ **Process Explorer:** Interactive process viewer with CPU/RAM sorting, search, and core Windows system shields preventing accidental OS termination.
  * 🔋 **Power Center:** 1-click power scheme switcher (Balanced, High Performance, Power Saver, Ultimate) and official HTML battery report generator.
  * 🧹 **Storage & Cleaner:** Multi-target scan (User temp, Windows temp, shader caches, crash dumps, Delivery Optimization, thumbnail cache) + 1-click Recycle Bin purge, storage analyzer, and directory inspector with file distribution and large files (>10MB) discovery.
  * 🚀 **Startup Manager:** Registry (HKCU/HKLM) and folder startup apps inspector with safe disable/enable toggles and rollback preservation.
  * ⚙️ **Services Manager:** Enumerate services with standard user registry fallback, core service protection, and startup type management.
  * 📦 **Apps Manager:** Installed Win32 & UWP programs inspector with publisher, version, size, and uninstaller launcher.
  * 🛠️ **Tweaks & Privacy:** Explorer tweaks (extensions, hidden files, compact view, taskbar end task) + Privacy hardening (Ad ID, telemetry, activity history) with 1-click rollback.
  * 🌐 **Network Center:** Adapter telemetry, asynchronous ping tester, DNS lookup utility, DNS resolver cache flush, Firewall profile detection, Proxy settings info, Winsock & TCP/IP stack resets, and active socket connections monitor.
  * 🩺 **Health & Restore:** Drive dirty queries, Windows System Event Log error queries, file integrity guides (SFC/DISM), and System Restore points manager & creator.
  * 🎮 **Modes & Gaming:** 4 operational profiles (Programmer, Gaming, Balanced, Performance), Developer Arsenal (winget installer, dev caches cleaner), and Chris Titus WinUtil integration.
  * 📈 **Benchmark Center:** Deterministic, offline 3-part benchmark (CPU SHA-256 rounds, RAM copy bandwidth, Disk sequential write/read) with composite scores and history tracking.
  * 📜 **Change History & Rollback:** Persistent audit log of all system changes with pre/post-state capture and 1-click rollback execution.
  * ⚙️ **Preferences & Support:** Downloads folder settings with category organization and undo, YouTube @cyan_code channel link, and GitHub community links.
* **100% Human-Driven Agency:** `Observe -> Understand -> Explain -> Recommend -> Ask User -> Execute -> Verify -> Rollback`. Zero unsolicited chatbot slop.

### 2. 🌌 Autonomous Core HUD & Cognitive Systems
* **Neon Cyber HUD:** High-performance frontend built with Vanilla HTML/CSS/JS via Pywebview, featuring sliding control panels, status LEDs, dynamic diagnostics indicators, and a center-stage particle dynosphere.
* **Dynamic Connectivity Fallbacks:**
  * **Online Mode:** Speech recognition and high-quality cloud voice synthesis (Edge TTS).
  * **Offline Mode:** Seamless fallback to silent keyboard input (Type Command Mode) and local SAPI5 speech synthesis (`pyttsx3`) when no internet is detected.
* **Self-Mutation & Skill Generation:** Ren writes its own Python skills on command, saves them to `skills/`, updates sidebar menus, and displays advancement unlocked popups.
* **Cognitive Dream / Reflect Mode:**
  * Triggered automatically after 1 minute of user inactivity or manually by typing/saying `sleep`.
  * Reflects on past sessions, identifies knowledge gaps, and summarizes book passages from Project Gutenberg to memory.
* **System Downloads Maintenance:** Cleans and organizes Windows Downloads periodically during reflection cycles.

### 3. 📱 Mobile Web Client & Remote Access
* **Local Wi-Fi Access:** Access Ren from your phone or tablet on the same Wi-Fi network at `http://<YOUR_PC_IP>:8000`.
* **Zero-Config HTTPS Tunnel:** Instant global `https://*.trycloudflare.com` URL with SSL encryption, 6-character passkey security, and camera QR code login.
* **PWA Standalone App:** Install Ren as a full-screen native mobile application with Web Speech API voice input and real-time Server-Sent Events (SSE) token streaming.

---

## 📦 Installation & Setup

### Quick Start: Desktop Assistant
Run the standalone executable:
```bash
Ren_Desktop_Assistant/Ren Desktop Assistant.exe
```

Or run from source:
```bash
python Ren_Desktop_Assistant/main.py
```

### Quick Start: Core REN-AI HUD
```bash
python gui.py
```
Click **INITIALIZE CORE** on the startup screen to launch the reactor and activate the neon HUD panels.

### Quick Start: Mobile Web Server
```bash
# Local Wi-Fi
python server.py

# Global Remote Access (Cloudflare HTTPS Tunnel)
python server.py --public
```

---

## 🎮 Desktop Assistant CLI & Script Usage

```bash
# Launch GUI
python Ren_Desktop_Assistant/main.py

# Launch interactive terminal cyber dashboard
python Ren_Desktop_Assistant/main.py --cli

# Launch silent headless background daemon
python Ren_Desktop_Assistant/main.py --bg

# Recompile standalone executable (PyInstaller)
python Ren_Desktop_Assistant/build_exe.py

# Run complete 52-test verification suite (100% passing)
python -m unittest discover -s Ren_Desktop_Assistant/tests
```

---

## ☁️ Deploying REN-AI to Render (Cloud Web Service)

REN-AI can be deployed as an autonomous 24/7 web service on [Render](https://render.com/), enabling access through any modern browser on a school smartboard, phone, tablet, or external laptop without needing your local computer or phone to be running.

### 1. Architecture & Python Version
* **Python Runtime**: `3.10.14` (pinned via `.python-version` and `render.yaml`).
* **Cloud Dependencies**: `requirements-render.txt` installs only the headless, cloud-compatible packages (`fastapi`, `uvicorn[standard]`, `requests`, `edge-tts`, `psutil`, `Pillow`, `qrcode`, `python-multipart`, `httpx`). Native desktop-only packages (`pygame`, `pyautogui`, `mediapipe`, `opencv`, `pywebview`, `PyAudio`, `pystray`, `vosk`) remain in `requirements.txt` for local desktop use.
* **Build Command**: `pip install -r requirements-render.txt`
* **Start Command**: `uvicorn api.server:app --host 0.0.0.0 --port $PORT`
* **Health Check Endpoint**: `/health` (public, unauthenticated, zero secrets leaked).

### 2. Environment Variables Reference
Configure these in the Render Dashboard (**Environment** tab):

| Variable | Description | Required | Recommended Value |
| :--- | :--- | :--- | :--- |
| `REN_CLOUD_MODE` | Activates cloud security mode & tool sandboxing | Yes | `true` |
| `REN_AUTH_TOKEN` | Passkey required to access the web client and APIs | Recommended | Secure passkey string (Render auto-generates if omitted) |
| `REN_MODEL_PROVIDER` | Hosted model provider: `gemini` (recommended) or `openai` | Yes | `gemini` |
| `GEMINI_API_KEY` | Google Gemini API key (multimodal & streaming) | If using Gemini | `AIzaSy...` |
| `OPENAI_API_KEY` | OpenAI / Groq / OpenRouter API key | If using OpenAI | `sk-...` |
| `OPENAI_BASE_URL` | Base URL for OpenAI-compatible hosted APIs | Optional | `https://api.openai.com/v1` or `https://api.groq.com/openai/v1` |
| `REN_MODEL_NAME` | Model tag (defaults to `gemini-1.5-flash` or `gpt-4o-mini`) | Optional | `gemini-1.5-flash` |
| `REN_DEVELOPER_SECRET` | Secret key for developer/admin mode (disabled by default in cloud) | Optional | Custom secret key |
| `REN_DATA_DIR` | Mount path for Render Persistent Disk (for persistent memory) | Optional | `/var/data` |
| `REN_CORS_ORIGINS` | Comma-separated list of allowed CORS origins | Optional | `*` or specific smartboard origin |

### 3. Quick Deployment Steps
1. **Push Repository**: Ensure `render.yaml`, `requirements-render.txt`, and `.python-version` are committed.
2. **Create Web Service**: In the Render Dashboard, create a **New Web Service** pointing to your repository, or use **Blueprint** with `render.yaml`.
3. **Set Secrets**: Add `GEMINI_API_KEY` and `REN_AUTH_TOKEN` under Environment Variables.
4. **Deploy & Access**: Once deployed, navigate to `https://<your-service>.onrender.com/` in the smartboard or phone browser.

### 4. Smartboard & Mobile Browser Features
* **Authentication**: Prompts for your passkey (`REN_AUTH_TOKEN`) upon loading.
* **Browser Voice & Hearing**: Uses the browser's Web Speech API (`SpeechRecognition`) for voice input and Edge TTS streaming / browser SpeechSynthesis for voice playback. Desktop local soundcards and microphones are decoupled.
* **Camera & Touch Interaction**: Smartboard browsers without cameras automatically fall back to the file attachment picker for diagrams and screenshots.
* **Session Isolation**: Each browser session generates an isolated user ID (`usr_...`), keeping school smartboard interactions private and separated from other devices.

### 5. Cloud Storage & Free Tier Notes
* **Free Tier Ephemeral Disk**: On Render's free tier, local disk storage (`data/`) resets when the service spins down or redeploys.
* **Persistent Memory**: To preserve long-term episodic memory and conversations across restarts, attach a Render Persistent Disk (e.g. mounted at `/var/data`) and set `REN_DATA_DIR=/var/data`.
* **Host Tool Sandboxing**: In cloud mode, host-destructive tools (`terminal`, `python_execute`, and process kill) are blocked to protect the cloud container.

---

## ❤️ Community, Support & Contributing


### 📺 YouTube Channel
Follow **[@cyan_code](https://www.youtube.com/@cyan_code)** on YouTube for AI development devlogs, architecture walkthroughs, tutorials, and project showcases:
* **YouTube:** [https://www.youtube.com/@cyan_code](https://www.youtube.com/@cyan_code)

### ⭐ GitHub Support & Contribution
* **Repository:** [https://github.com/takumicodes/REN-AI](https://github.com/takumicodes/REN-AI)
* **Issues:** [https://github.com/takumicodes/REN-AI/issues](https://github.com/takumicodes/REN-AI/issues)
* **Pull Requests:** [https://github.com/takumicodes/REN-AI/pulls](https://github.com/takumicodes/REN-AI/pulls)

We welcome community contributions! Please star the repository, report bugs, suggest skills, and submit pull requests.

---

## 📜 License
Released under the [MIT License](LICENSE).
Built for developers by developers.
Zero AI slop. 100% Human-driven.
