# AI Fluency Capstone

Personal brand website + AI-powered content assistant for the FlyRank General AI Fluency Capstone.

## What's Inside

| Component | Description |
|-----------|-------------|
| **Website** | Clean, mobile-responsive personal brand site (HTML/CSS/JS) |
| **Agent** | CLI tool that generates on-brand content using LLM APIs |
| **BRIEF.md** | Project explanation, goals, and how the pieces connect |

## Quick Start

### Website

```bash
cd website
python3 -m http.server 8080
# Open http://localhost:8080
```

Or simply open `website/index.html` in your browser.

### Agent

```bash
cd agent
pip install -r requirements.txt
cp .env.example .env
# Add your OpenAI API key to .env
python agent.py
```

## Features

### Website
- **Homepage** — Hero section with name, role, and bio
- **About** — Background, skills grid, and interests
- **Projects** — Portfolio cards (customizable)
- **Contact** — Email, GitHub, LinkedIn links
- **Responsive** — Works on mobile, tablet, desktop

### Agent
- Generate **LinkedIn posts** with hooks and CTAs
- Create **project descriptions** for portfolios
- Draft **professional emails**
- Generate **bio variations** (one-liner, short, full)
- **Freeform requests** for any content need
- Saves outputs with timestamps

## Customization

1. **Website**: Edit `website/index.html` — update name, bio, projects, contact links
2. **Agent**: Edit `agent/agent.py` — modify `SYSTEM_PROMPT` to match your voice

## Deployment

- **Website**: Deploy to GitHub Pages, Vercel, Netlify, or any static host
- **Agent**: Run locally, or containerize for cloud deployment

---

📄 See [BRIEF.md](BRIEF.md) for full project documentation and goals.
