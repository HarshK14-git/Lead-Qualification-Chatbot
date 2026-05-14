def calculate_score(answers):
    """
    Scoring System — assigns 0 to 100 score based on lead answers.
    Four criteria with different weights:
    - Budget       → 30 points max
    - Timeline     → 25 points max
    - Authority    → 25 points max
    - Company Size → 20 points max
    """
    score = 0

    # ── BUDGET (max 30 points) ──────────────────────────────
    budget = answers.get("budget", "").lower()
    if any(x in budget for x in [
        "above 10", "10 lakh", "large", "enterprise",
        "big", "high", "10,00,000", "unlimited"
    ]):
        score += 30
    elif any(x in budget for x in [
        "5 lakh", "medium", "mid", "moderate",
        "5,00,000", "3 lakh", "4 lakh"
    ]):
        score += 20
    elif any(x in budget for x in [
        "below", "small", "low", "limited",
        "tight", "1 lakh", "2 lakh"
    ]):
        score += 10
    else:
        score += 15  # unknown — give average

    # ── TIMELINE (max 25 points) ────────────────────────────
    timeline = answers.get("timeline", "").lower()
    if any(x in timeline for x in [
        "immediately", "urgent", "asap",
        "this week", "right now", "today", "now"
    ]):
        score += 25
    elif any(x in timeline for x in [
        "1 month", "this month", "soon",
        "30 days", "next month"
    ]):
        score += 20
    elif any(x in timeline for x in [
        "3 month", "quarter", "few months", "2 month"
    ]):
        score += 12
    elif any(x in timeline for x in [
        "6 month", "year", "later",
        "no rush", "not sure", "eventually"
    ]):
        score += 5
    else:
        score += 10

    # ── DECISION AUTHORITY (max 25 points) ─────────────────
    authority = answers.get("decision_maker", "").lower()
    if any(x in authority for x in [
        "yes", "i am", "owner", "ceo", "founder",
        "director", "head", "manager", "i decide"
    ]):
        score += 25
    elif any(x in authority for x in [
        "team", "discuss", "approver",
        "part of", "jointly", "committee"
    ]):
        score += 15
    elif any(x in authority for x in [
        "no", "boss", "not me",
        "someone else", "my manager"
    ]):
        score += 5
    else:
        score += 10

    # ── COMPANY SIZE (max 20 points) ───────────────────────
    company = answers.get("company_size", "").lower()
    if any(x in company for x in [
        "enterprise", "large", "1000", "500",
        "multinational", "big", "corporate"
    ]):
        score += 20
    elif any(x in company for x in [
        "medium", "mid", "100", "50",
        "growing", "200", "150"
    ]):
        score += 15
    elif any(x in company for x in [
        "small", "startup", "10", "20",
        "early", "5", "15", "25"
    ]):
        score += 10
    else:
        score += 10

    return min(score, 100)  # cap at 100


def categorize_lead(score):
    """
    Lead Categorization — classifies lead as Hot, Warm, or Cold.
    Hot  → score 70 and above  (high priority, follow up immediately)
    Warm → score 40 to 69      (potential, needs nurturing)
    Cold → score below 40      (not ready, low priority)
    """
    if score >= 70:
        return "Hot Lead"
    elif score >= 40:
        return "Warm Lead"
    else:
        return "Cold Lead"


def get_followup_action(category):
    """
    Response Automation — suggests next action based on category.
    """
    actions = {
        "Hot Lead": (
            "Assign to senior sales executive immediately. "
            "Schedule a product demo call within 24 hours. "
            "Prepare a customized proposal based on their requirements."
        ),
        "Warm Lead": (
            "Add to nurturing campaign. Send product brochure and case studies. "
            "Schedule a follow-up call within 3 to 5 business days."
        ),
        "Cold Lead": (
            "Add to long-term email drip campaign. "
            "Re-engage after 30 days with updated offers. "
            "Do not prioritize for immediate sales action."
        )
    }
    return actions.get(category, "Follow up based on team discretion.")