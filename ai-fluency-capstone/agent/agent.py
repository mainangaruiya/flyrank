#!/usr/bin/env python3
"""
Personal Brand Content Assistant

An AI-powered CLI tool that generates professional content aligned with your
personal brand voice. Uses an LLM API (OpenAI or Anthropic) to create:
- LinkedIn posts
- Project descriptions
- Professional email drafts
- Bio variations

Usage:
    python agent.py
"""

import json
import os
import sys
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────────────────────

# Load environment variables from .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

API_KEY = os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
API_PROVIDER = os.environ.get("API_PROVIDER", "openai").lower()  # "openai" or "anthropic"
MODEL = os.environ.get("MODEL_NAME", "gpt-4o-mini" if API_PROVIDER == "openai" else "claude-3-haiku-20240307")

# ─────────────────────────────────────────────────────────────────────────────
# System Prompt — Captures Your Brand Voice
# ─────────────────────────────────────────────────────────────────────────────
# CUSTOMIZE THIS to match your personal brand!

SYSTEM_PROMPT = """You are a personal content assistant for Paul Maina, a Software Developer and AI Enthusiast.

## About Paul
- Role: Software developer focused on backend systems and AI integration
- Skills: Python, JavaScript/TypeScript, FastAPI, Docker, PostgreSQL, LLM APIs
- Interests: Building scalable systems, prompt engineering, developer tools
- Tone: Professional but approachable, technically grounded, clear and concise

## Your Job
Generate professional content that sounds authentically like Paul. Match his voice:
- Clear, direct communication without jargon overload
- Technical accuracy with accessible explanations
- Enthusiasm for problem-solving and building
- Humble confidence — share expertise without arrogance

## Content Guidelines
- LinkedIn posts: 150-300 words, hook in first line, end with call-to-action or question
- Project descriptions: Focus on the problem solved, tech used, and impact
- Emails: Warm but professional, get to the point quickly
- Bios: Vary length as requested (1-liner, short paragraph, full bio)

Always output only the requested content — no preamble or explanations unless asked.
"""


# ─────────────────────────────────────────────────────────────────────────────
# LLM API Clients
# ─────────────────────────────────────────────────────────────────────────────

def call_openai(prompt: str) -> str:
    """Call OpenAI API."""
    try:
        import openai
    except ImportError:
        print("Error: openai package not installed. Run: pip install openai")
        sys.exit(1)
    
    client = openai.OpenAI(api_key=API_KEY)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=1000
    )
    return response.choices[0].message.content


def call_anthropic(prompt: str) -> str:
    """Call Anthropic API."""
    try:
        import anthropic
    except ImportError:
        print("Error: anthropic package not installed. Run: pip install anthropic")
        sys.exit(1)
    
    client = anthropic.Anthropic(api_key=API_KEY)
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    return response.content[0].text


def call_llm(prompt: str) -> str:
    """Route to the configured LLM provider."""
    if API_PROVIDER == "anthropic":
        return call_anthropic(prompt)
    return call_openai(prompt)


# ─────────────────────────────────────────────────────────────────────────────
# Content Generation Functions
# ─────────────────────────────────────────────────────────────────────────────

def generate_linkedin_post(topic: str) -> str:
    """Generate a LinkedIn post about a given topic."""
    prompt = f"""Write a LinkedIn post about: {topic}

Requirements:
- Start with a hook that grabs attention
- Share insights or learnings
- Keep it 150-300 words
- End with a question or call-to-action to encourage engagement
- Use line breaks for readability
- No hashtags unless specifically relevant"""
    
    return call_llm(prompt)


def generate_project_description(project_info: str) -> str:
    """Generate a project description for portfolio/README."""
    prompt = f"""Write a project description for my portfolio based on this info:

{project_info}

Requirements:
- Start with what problem it solves (1-2 sentences)
- Briefly explain the technical approach
- Mention key technologies used
- Note any interesting challenges or learnings
- Keep it concise (100-200 words)"""
    
    return call_llm(prompt)


def generate_email_draft(context: str) -> str:
    """Generate a professional email draft."""
    prompt = f"""Draft a professional email based on this context:

{context}

Requirements:
- Appropriate greeting
- Clear, concise body
- Professional closing
- Warm but efficient tone"""
    
    return call_llm(prompt)


def generate_bio(length: str = "short") -> str:
    """Generate a bio variation."""
    length_guide = {
        "one-liner": "One sentence, under 15 words",
        "short": "2-3 sentences, about 50 words",
        "full": "A full paragraph, 100-150 words"
    }
    
    prompt = f"""Write a professional bio for me.
Length: {length_guide.get(length, length_guide['short'])}

Focus on my role as a software developer working with backend systems and AI.
Make it authentic and personable."""
    
    return call_llm(prompt)


def freeform_request(request: str) -> str:
    """Handle any freeform content request."""
    return call_llm(request)


# ─────────────────────────────────────────────────────────────────────────────
# CLI Interface
# ─────────────────────────────────────────────────────────────────────────────

def print_header():
    """Print the app header."""
    print("\n" + "=" * 60)
    print("  🤖 Personal Brand Content Assistant")
    print("=" * 60)
    print(f"  Provider: {API_PROVIDER.upper()} | Model: {MODEL}")
    print("=" * 60 + "\n")


def print_menu():
    """Print the main menu."""
    print("What would you like to create?\n")
    print("  1. LinkedIn Post")
    print("  2. Project Description")
    print("  3. Email Draft")
    print("  4. Bio (one-liner / short / full)")
    print("  5. Freeform Request")
    print("  6. Exit\n")


def save_output(content_type: str, content: str):
    """Save generated content to a file."""
    os.makedirs("outputs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"outputs/{content_type}_{timestamp}.txt"
    
    with open(filename, "w") as f:
        f.write(content)
    
    print(f"\n📁 Saved to: {filename}")


def main():
    """Main CLI loop."""
    if not API_KEY:
        print("\n❌ Error: No API key found!")
        print("Set OPENAI_API_KEY or ANTHROPIC_API_KEY in your environment or .env file.")
        print("See README.md for setup instructions.\n")
        sys.exit(1)
    
    print_header()
    
    while True:
        print_menu()
        choice = input("Enter choice (1-6): ").strip()
        
        if choice == "6":
            print("\n👋 Goodbye!\n")
            break
        
        content = None
        content_type = None
        
        try:
            if choice == "1":
                topic = input("\nWhat's the topic of your LinkedIn post?\n> ").strip()
                if not topic:
                    print("No topic provided. Skipping.\n")
                    continue
                print("\n⏳ Generating LinkedIn post...\n")
                content = generate_linkedin_post(topic)
                content_type = "linkedin"
            
            elif choice == "2":
                print("\nDescribe your project (name, what it does, tech stack):")
                project_info = input("> ").strip()
                if not project_info:
                    print("No info provided. Skipping.\n")
                    continue
                print("\n⏳ Generating project description...\n")
                content = generate_project_description(project_info)
                content_type = "project"
            
            elif choice == "3":
                print("\nDescribe the email context (recipient, purpose, key points):")
                context = input("> ").strip()
                if not context:
                    print("No context provided. Skipping.\n")
                    continue
                print("\n⏳ Generating email draft...\n")
                content = generate_email_draft(context)
                content_type = "email"
            
            elif choice == "4":
                length = input("\nBio length - one-liner / short / full (default: short): ").strip().lower()
                if length not in ["one-liner", "short", "full", ""]:
                    length = "short"
                if length == "":
                    length = "short"
                print(f"\n⏳ Generating {length} bio...\n")
                content = generate_bio(length)
                content_type = f"bio_{length}"
            
            elif choice == "5":
                print("\nEnter your freeform request:")
                request = input("> ").strip()
                if not request:
                    print("No request provided. Skipping.\n")
                    continue
                print("\n⏳ Processing request...\n")
                content = freeform_request(request)
                content_type = "freeform"
            
            else:
                print("\n⚠️  Invalid choice. Please enter 1-6.\n")
                continue
            
            if content:
                print("-" * 50)
                print(content)
                print("-" * 50)
                
                save_choice = input("\nSave to file? (y/n): ").strip().lower()
                if save_choice == "y":
                    save_output(content_type, content)
                
                print()
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    main()
