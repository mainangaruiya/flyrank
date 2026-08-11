# AI Fluency Capstone — Project Brief

## What This Project Is

This capstone project demonstrates AI fluency through two interconnected components:

1. **Personal Brand Website** — A clean, modern, mobile-responsive static site that showcases my professional identity, skills, projects, and contact information.

2. **Personal AI Agent** — A command-line content assistant powered by an LLM API that helps generate professional content aligned with my personal brand (LinkedIn posts, project descriptions, email drafts).

## Purpose & Goals

### Learning Objectives Demonstrated
- **Prompt Engineering**: Crafting effective system prompts that capture brand voice and context
- **API Integration**: Practical use of LLM APIs (OpenAI/Anthropic) in a real application
- **Full-Stack Thinking**: Combining static web development with AI-powered tooling
- **Documentation**: Clear setup instructions and project organization

### Practical Value
- The website serves as a deployable portfolio piece
- The agent provides ongoing utility for content creation tasks
- Together, they form a coherent personal brand presence + tooling ecosystem

## How Website & Agent Connect

The **website** establishes *who I am* — my background, skills, projects, and how to reach me. It's the public-facing representation of my professional identity.

The **agent** is a *private productivity tool* that understands my brand voice (via its system prompt) and helps me create content that aligns with that identity. When I need to:
- Write a LinkedIn post about a new project
- Draft a professional email introduction
- Generate a project summary for the portfolio

...the agent produces content that sounds like *me*, maintaining consistency across my professional communications.

## Project Structure

```
ai-fluency-capstone/
├── BRIEF.md          ← You are here
├── README.md         ← Quick start guide
├── website/
│   ├── index.html    ← Main page (Homepage, About, Projects, Contact)
│   ├── style.css     ← Responsive styling
│   └── script.js     ← Smooth scrolling & interactions
└── agent/
    ├── README.md     ← Agent setup & usage
    ├── requirements.txt
    ├── .env.example
    └── agent.py      ← The personal content assistant
```

## Deployment Options

- **Website**: Deploy to GitHub Pages, Vercel, Netlify, or any static host
- **Agent**: Run locally with Python 3.9+, or containerize for cloud deployment

---

*Built for the FlyRank General AI Fluency Capstone*
