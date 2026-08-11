# Personal Brand Content Assistant

An AI-powered CLI tool that generates professional content aligned with your personal brand voice.

## What It Does

This agent helps you quickly create on-brand content:

| Content Type | Use Case |
|--------------|----------|
| **LinkedIn Posts** | Share updates, insights, or announcements |
| **Project Descriptions** | Portfolio entries, README summaries |
| **Email Drafts** | Professional outreach, follow-ups |
| **Bio Variations** | Different lengths for different platforms |
| **Freeform** | Any other content request |

The agent uses a customizable system prompt that captures your voice, background, and communication style — so generated content sounds authentically like you.

## Why It's Useful

- **Consistency**: Maintains your brand voice across all content
- **Speed**: Generate first drafts in seconds, then refine
- **Adaptability**: Easily customize the system prompt for different contexts
- **Learning Tool**: See how prompt engineering shapes LLM outputs

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Key

Copy the example env file and add your API key:

```bash
cp .env.example .env
```

Edit `.env`:
```
OPENAI_API_KEY=sk-your-key-here
# OR
ANTHROPIC_API_KEY=sk-ant-your-key-here
API_PROVIDER=openai  # or "anthropic"
```

### 3. Run the Agent

```bash
python agent.py
```

## Customization

Edit the `SYSTEM_PROMPT` in `agent.py` to match your personal brand:

- Your name and role
- Key skills and interests
- Preferred tone and communication style
- Any specific guidelines for content

## Example Session

```
============================================================
  🤖 Personal Brand Content Assistant
============================================================
  Provider: OPENAI | Model: gpt-4o-mini
============================================================

What would you like to create?

  1. LinkedIn Post
  2. Project Description
  3. Email Draft
  4. Bio (one-liner / short / full)
  5. Freeform Request
  6. Exit

Enter choice (1-6): 1

What's the topic of your LinkedIn post?
> Just shipped a background job worker that uses FOR UPDATE SKIP LOCKED for atomic claiming

⏳ Generating LinkedIn post...

--------------------------------------------------
Sometimes the most elegant solutions are the simplest.

Just shipped a background job worker...
--------------------------------------------------

Save to file? (y/n): y

📁 Saved to: outputs/linkedin_20260811_143022.txt
```

## Output Files

Generated content can be saved to the `outputs/` directory with timestamps for easy reference.

## AI Fluency Skills Demonstrated

| Skill | How It's Applied |
|-------|------------------|
| **Prompt Engineering** | System prompt crafts brand voice and content guidelines |
| **API Integration** | Clean abstraction over OpenAI/Anthropic APIs |
| **Structured Output** | Content types shaped by specific prompt templates |
| **Error Handling** | Graceful handling of missing keys, API errors |
| **Extensibility** | Easy to add new content types or swap providers |

---

Built as part of the FlyRank AI Fluency Capstone.
