# 📊 AI-Based Auto PowerPoint Generator

Enter a topic and get a researched, themed PowerPoint presentation. The app plans web searches, collects information, writes the slides, reviews its own draft and exports a `.pptx` file.

## ✨ Features
- **Agent workflow:** plans research, checks for gaps, writes and then reviews
- **Web research:** DuckDuckGo, with Wikipedia as a fallback
- **Structured slides:** titles, summary points, takeaways and speaker notes
- **Three layouts:** bullets, two columns and cards
- **Eight colour themes**
- **Live preview** before downloading
- **Source links** included in the presentation
- **Web app and command line**

## 🔧 How it works
```
Topic → Plan searches → Research → Find gaps → Write slides → Review → .pptx
```

## 🛠️ Built with
Python · Gemini API · Streamlit · python-pptx · Pydantic · DDGS

## 🚀 Getting started
You need Python 3.10 or newer and a Gemini API key from [Google AI Studio](https://aistudio.google.com).

```bash
git clone https://github.com/afifainaik-ux/ai-ppt-agent.git
cd ai-ppt-agent
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your key:
```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Run the web app:
```bash
python -m streamlit run app.py
```

Or use the command line:
```bash
python main.py "Solar energy in India" --slides 6 --theme ocean
python main.py --demo        # sample deck, no API key needed
```

## 📁 Project structure
| File | Purpose |
|---|---|
| `app.py` | Streamlit web interface |
| `main.py` | Command line interface |
| `agent.py` | Research and writing workflow |
| `research.py` | Web search |
| `llm.py` | Gemini API calls and retries |
| `builder.py` | PowerPoint layouts |
| `preview.py` | On-screen slide preview |
| `themes.py` | Colours and fonts |

## ⚠️ Limitations
- AI-written content can be wrong, so check facts against the sources.
- Research uses short search extracts, not full web pages.
- The preview is an approximation of the PowerPoint file.
- Very long text may overflow a slide.

## 🔮 Future improvements
Images and charts, per-slide citations, more layouts and custom templates.

---
Built as an internship project, with help from Claude (AI).