from groq import Groq
from scoring import calculate_score, categorize_lead, get_followup_action
import json
import os
import re
from datetime import datetime

# ── PASTE YOUR GROQ API KEY HERE ──────────────────────────
API_KEY = "paste your api key here"

client = Groq(api_key=API_KEY)

# ── SYSTEM PROMPT ─────────────────────────────────────────
# This is the Dialogflow-style intent design implemented
# as a custom bot using Groq/LLM
SYSTEM_PROMPT = """
You are a friendly and professional sales qualification assistant
for a software solutions company.

Your ONLY job is to collect the following 6 pieces of information
from the lead, ONE question at a time:

1. Their full name and company name
2. What product or service they are looking for
3. Their budget range for this purchase
4. Their timeline — when do they need the solution
5. Whether they are the decision maker for this purchase
6. Their company size (approximate number of employees)

STRICT RULES:
- Ask ONLY ONE question at a time — never two questions together
- Be warm, friendly, and professional in tone
- Keep each response under 3 sentences
- Do NOT give advice, opinions, or product recommendations
- Do NOT answer questions about pricing or products — say
  "Our sales team will get back to you with those details!"
- Once you have collected ALL 6 pieces of information,
  end your message with this EXACT phrase:
  "Thank you! I now have everything I need to qualify your inquiry."
- Do NOT include that phrase until all 6 are collected
"""


def chat_with_bot(conversation_history):
    """
    Lead Data Collection Module —
    Conducts the conversation and collects lead information.
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + conversation_history

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        max_tokens=200,
        temperature=0.7
    )

    return response.choices[0].message.content


def extract_lead_info(conversation_history):
    """
    Extracts structured lead data from the conversation
    using AI-powered information extraction.
    """
    conversation_text = "\n".join([
        f"{msg['role'].upper()}: {msg['content']}"
        for msg in conversation_history
        if msg['role'] != 'system'
    ])

    extraction_prompt = f"""
Extract lead information from this sales conversation.
Return ONLY a valid JSON object — no extra text, no markdown.

Conversation:
{conversation_text}

Return exactly this JSON format:
{{
    "name": "full name of the lead",
    "company": "company name",
    "requirement": "what product or service they need",
    "budget": "their budget range",
    "timeline": "when they need the solution",
    "decision_maker": "yes or no with brief explanation",
    "company_size": "number of employees or size description"
}}

If any field is not mentioned, use "Not provided".
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": extraction_prompt}],
        max_tokens=400,
        temperature=0.1
    )

    response_text = response.choices[0].message.content

    # Try to extract JSON
    try:
        result = json.loads(response_text)
        return result
    except:
        pass

    try:
        match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
    except:
        pass

    return {
        "name": "Not extracted",
        "company": "Not extracted",
        "requirement": "Not extracted",
        "budget": "Not extracted",
        "timeline": "Not extracted",
        "decision_maker": "Not extracted",
        "company_size": "Not extracted"
    }


def qualify_lead(conversation_history):
    """
    Full Lead Qualification Pipeline:
    1. Extract structured info from conversation
    2. Calculate score using scoring engine
    3. Categorize as Hot / Warm / Cold
    4. Generate AI summary
    5. Get automated follow-up action
    6. Save lead to database
    """

    # Step 1 — Extract info
    lead_info = extract_lead_info(conversation_history)

    # Step 2 — Calculate score
    score = calculate_score(lead_info)

    # Step 3 — Categorize
    category = categorize_lead(score)

    # Step 4 — Generate AI summary
    summary_prompt = f"""
Write a concise 3-sentence sales qualification summary for this lead.
Be professional and specific. Mention their key details and why they
are a {category}.

Lead Details:
- Name: {lead_info.get('name')}
- Company: {lead_info.get('company')}
- Requirement: {lead_info.get('requirement')}
- Budget: {lead_info.get('budget')}
- Timeline: {lead_info.get('timeline')}
- Decision Maker: {lead_info.get('decision_maker')}
- Company Size: {lead_info.get('company_size')}
- Score: {score}/100
- Category: {category}
"""

    summary_response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": summary_prompt}],
        max_tokens=200,
        temperature=0.7
    )
    summary = summary_response.choices[0].message.content

    # Step 5 — Get follow-up action (Response Automation)
    followup = get_followup_action(category)

    # Step 6 — Build full result
    result = {
        "lead_info": lead_info,
        "score": score,
        "category": category,
        "summary": summary,
        "followup_action": followup,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Step 7 — Save to database
    save_lead(result)

    return result


def save_lead(result):
    """
    Database Module — saves qualified lead to leads.json.
    Acts as our simple CRM database (equivalent to
    Google Sheets / Airtable as mentioned in the project).
    """
    leads_file = "leads.json"
    leads = []

    if os.path.exists(leads_file):
        with open(leads_file, "r") as f:
            try:
                leads = json.load(f)
            except:
                leads = []

    leads.append(result)

    with open(leads_file, "w") as f:
        json.dump(leads, f, indent=2)

    print(f"Lead saved: {result['lead_info'].get('name')} — {result['category']}")