# 🤖 AI Agent Prototype — LLM + Function Calling

An intelligent AI agent powered by **Google Gemini** that can autonomously reason, call tools, and provide answers. Built with a **ReAct-style loop** (Reason → Act → Observe → Repeat).

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 **ReAct Agent Loop** | Autonomous reasoning with up to 10 tool-call iterations |
| 🔧 **5 Built-in Tools** | Calculator, Web Search, Weather, DateTime, Wikipedia |
| 💬 **Chat Interface** | Premium dark-mode UI with glassmorphism design |
| 📊 **Tool Activity Panel** | Real-time visibility into every tool call the agent makes |
| 🔌 **Extensible** | Drop a new `.py` file in `tools/` to add custom tools |

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Your API Key
> [!IMPORTANT]
> You **must** provide your own Google Gemini API key for the agent to function.
Get a free key from [Google AI Studio](https://aistudio.google.com/apikey), then edit `.env`:
```
GEMINI_API_KEY=your_key_here
```

### 3. Run the Server
```bash
python server.py
```

### 4. Open the UI
Navigate to **http://localhost:8000** in your browser.

## 🛠️ Available Tools

| Tool | Description |
|---|---|
| `calculator` | Safely evaluate math expressions (supports functions like `sqrt`, `sin`, `log`) |
| `web_search` | Search the internet via DuckDuckGo (no API key needed) |
| `get_weather` | Current weather for any city via wttr.in |
| `get_datetime` | Current date, time, and timezone info |
| `wikipedia_search` | Look up article summaries from Wikipedia |

## ➕ Adding Custom Tools

1. Create a new file in `tools/`, e.g. `tools/my_tool.py`
2. Define `TOOL_DEF` (JSON schema) and `execute(**kwargs)` function
3. Restart the server — the tool auto-registers!

```python
TOOL_DEF = {
    "name": "my_tool",
    "description": "What my tool does",
    "parameters": {
        "type": "object",
        "properties": {
            "param1": {"type": "string", "description": "..."}
        },
        "required": ["param1"],
    },
}

def execute(param1: str) -> str:
    return f"Result for {param1}"
```

## 🏗️ Architecture

```
User Message → Agent Core (ReAct Loop)
                  ↓
              LLM (Gemini) ←→ Tool Registry
                  ↓                ↓
            Final Answer    Tool Execution
```

## 📁 Project Structure

```
├── agent/core.py        # ReAct agent loop
├── agent/llm.py         # Gemini API client
├── tools/registry.py    # Auto-discovery tool registry
├── tools/*.py           # Individual tool modules
├── server.py            # FastAPI server
└── static/              # Web UI (HTML/CSS/JS)
```
