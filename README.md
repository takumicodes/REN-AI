# 🪐 REN-AI: Autonomous Cognitive Assistant & Desktop System

**REN-AI** is a next-generation, local-first autonomous cognitive assistant and Windows desktop system designed to adapt, learn, monitor, and optimize your machine. Built on a modular Python core with high-performance neon cyber HUDs, REN-AI doesn't just respond to prompts—it autonomously writes its own code skills, patches its own errors, educates itself by reading books during sleep cycles, and silently observes Windows system health with **100% human-driven control and zero AI slop**.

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

