# NVIDIA-Smart-AI
 AI-powered Linux terminal assistant using NVIDIA API and Llama 🤖 NVIDIA SMART AI v12.0

An AI-powered Linux Terminal Assistant built with Python and NVIDIA API.

NVIDIA Smart AI is a terminal-based assistant designed to make Linux command-line operations easier using AI.

✨ Features

- 💬 AI Chat with streaming responses
- 📝 Generate files in multiple programming languages
- 🖼️ Generate SVG graphics
- ⚡ Detect and execute Linux commands
- 🔍 Search and locate files
- 📦 Install and manage packages
- 🛠️ AI-powered error analysis and fix suggestions
- 📂 Create, edit, extract and run files
- 🌐 GitHub repository cloning
- 🗣️ Hinglish conversational interface

🧰 Technologies

- Python 3
- NVIDIA API
- Meta Llama 3.1 70B Instruct
- Requests
- Linux / Termux
  
Model Compatibility

This project is primarily designed to run Meta Llama 3.1 70B Instruct through the NVIDIA API. Although the code can support other compatible models, it has been specifically developed and configured with Meta Llama 3.1 in mind.

📋 Requirements

- Python 3
- NVIDIA API Key
- Internet connection

🚀 Installation

git clone https://github.com/anshumanthakur2897-tech/NVIDIA-Smart-AI.git
cd NVIDIA-Smart-AI
pip install -r requirements.txt


## 🔑 API Configuration

This project requires an NVIDIA API key.

### 1. Get your API key
Generate an API key from the NVIDIA API platform.

### 2. Configure API Key

**Linux / macOS / Termux (Bash):**
```bash
export NVIDIA_API_KEY="your_actual_api_key"
```

**Windows PowerShell:**
```powershell
$env:NVIDIA_API_KEY="your_actual_api_key"
```

**Windows CMD:**
```cmd
set NVIDIA_API_KEY=your_actual_api_key
```

### 3. Install Dependencies
```bash
pip install requests
```

### 4. Run the Application
```bash
python nvidia-ai-smart.py
```

### Security
- Never hardcode your API key.
- Never upload your API key to GitHub.
- Keep your API key private.

🔑 API Configuration

Set your NVIDIA API key:

export NVIDIA_API_KEY="YOUR_API_KEY"

Never share your real API key publicly.

▶️ Run

python nvidia-ai-smart.py

⚠️ Security

This assistant can execute terminal commands. Always review commands and AI-generated fixes before approving them. Avoid running untrusted commands.

📌 Version

Current Version: v12.0

Project Status: Development

👨‍💻 Author

Anshuman Thakur
