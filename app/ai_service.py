import json
import os
from typing import Literal

from dotenv import load_dotenv

load_dotenv()

Priority = Literal["low", "medium", "high"]


def detect_sla_risk(priority: str, category: str, description: str) -> dict:
    text = description.lower()

    risk_keywords = [
        "urgent",
        "payment failed",
        "server down",
        "not working",
        "blocked",
        "security",
        "data loss",
        "production",
        "crash",
        "login failed",
        "cannot login",
    ]

    if priority == "high":
        return {
            "sla_risk": True,
            "sla_message": "High priority ticket. Requires urgent attention."
        }

    if any(keyword in text for keyword in risk_keywords):
        return {
            "sla_risk": True,
            "sla_message": "Potential SLA risk detected based on ticket content."
        }

    if category in ["payment", "billing", "security", "authentication"]:
        return {
            "sla_risk": True,
            "sla_message": "Sensitive business category. Needs faster resolution."
        }

    return {
        "sla_risk": False,
        "sla_message": "No immediate SLA risk detected."
    }


def fallback_ticket_analysis(title: str, description: str) -> dict:
    text = f"{title} {description}".lower()

    if any(word in text for word in ["urgent", "crash", "server down", "payment failed", "blocked", "cannot login"]):
        priority: Priority = "high"
    elif any(word in text for word in ["slow", "error", "bug", "issue", "delay"]):
        priority = "medium"
    else:
        priority = "low"

    if any(word in text for word in ["payment", "refund", "invoice", "billing"]):
        category = "billing"
    elif any(word in text for word in ["login", "password", "auth", "account"]):
        category = "authentication"
    elif any(word in text for word in ["api", "server", "database", "bug", "error", "crash"]):
        category = "technical"
    elif any(word in text for word in ["slow", "performance", "delay"]):
        category = "performance"
    else:
        category = "general"

    clean_description = description.strip().replace("\n", " ")
    summary = clean_description[:180]

    if len(clean_description) > 180:
        summary += "..."

    sla = detect_sla_risk(priority, category, description)

    return {
        "summary": summary,
        "category": category,
        "priority": priority,
        "sla_risk": sla["sla_risk"],
        "sla_message": sla["sla_message"],
        "analysis_source": "fallback"
    }


def analyze_ticket_with_ai(title: str, description: str) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    if not api_key:
        return fallback_ticket_analysis(title, description)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)

        prompt = f"""
You are an enterprise support workflow analyzer.

Analyze this support ticket and return ONLY valid JSON.

Required JSON keys:
summary, category, priority, sla_risk, sla_message

Rules:
priority must be only one of: low, medium, high
category should be short like: technical, billing, authentication, performance, security, integration, general
sla_risk must be boolean true or false
sla_message should be one short sentence

Ticket title:
{title}

Ticket description:
{description}
""".strip()

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "Return only compact valid JSON. No markdown."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2
        )

        content = response.choices[0].message.content or "{}"
        data = json.loads(content)

        priority = str(data.get("priority", "medium")).lower()

        if priority not in ["low", "medium", "high"]:
            priority = "medium"

        category = str(data.get("category", "general")).lower()[:50]
        summary = str(data.get("summary", "Ticket analyzed successfully."))[:500]
        sla_risk = bool(data.get("sla_risk", False))
        sla_message = str(data.get("sla_message", "SLA analysis completed."))[:255]

        return {
            "summary": summary,
            "category": category,
            "priority": priority,
            "sla_risk": sla_risk,
            "sla_message": sla_message,
            "analysis_source": "openai"
        }

    except Exception:
        return fallback_ticket_analysis(title, description)