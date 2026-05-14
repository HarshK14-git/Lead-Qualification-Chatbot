# LeadIQ: AI-Powered Lead Qualification Chatbot

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-Backend-green)
![Groq](https://img.shields.io/badge/Groq-Llama_3.1-orange)
![Chart.js](https://img.shields.io/badge/Chart.js-Analytics-ff69b4)

## Project Abstract
The Lead Qualification Chatbot (LeadIQ) is an AI-powered conversational system designed to help sales teams automatically identify, evaluate, and prioritize high-potential prospects without human intervention at the initial stage. 

Instead of manual evaluation, the chatbot engages incoming leads through a structured conversational interface to collect critical information (budget, company size, timeline, etc.). Using a multi-factor scoring algorithm, it evaluates each lead and classifies them as **Hot, Warm, or Cold** in real time. The system also includes a batch-upload feature for form responses and an integrated analytics dashboard for sales managers.

## Key Features
* **Conversational Lead Capture:** A highly controlled, single-prompt AI flow that gathers 6 specific data points (Name, Requirement, Budget, Timeline, Decision Maker, Company Size) naturally.
* **AI Information Extraction:** Utilizes LLMs to parse natural conversation history into strict, structured JSON data.
* **Rule-Based Scoring Engine:** Computes a lead score (0-100) based on weighted criteria (Budget: 30pts, Timeline: 25pts, Authority: 25pts, Size: 20pts).
* **Automated Categorization:** Instantly routes leads into actionable categories (Hot 🔥, Warm 🌤, Cold ❄️) with tailored follow-up strategies.
* **Batch Excel Upload:** Supports bulk ingestion and automatic scoring of leads exported from Google Forms or Typeform.
* **Real-Time Analytics Dashboard:** A beautiful, dark-mode UI featuring Chart.js visualizations for category splits, score distributions, and conversion rates.

## Tech Stack
* **Backend:** Python, Flask, Flask-CORS
* **AI/LLM Engine:** Groq API (`llama-3.1-8b-instant`)
* **Frontend:** HTML5, CSS3 (Custom Glassmorphism UI), Vanilla JavaScript
* **Data Visualization:** Chart.js
* **Database:** JSON-based local storage (`leads.json`)
* **File Parsing:** `openpyxl` (for Excel batch processing)

## Project Structure
```text
LeadIQ_Project/
│
├── app.py                 # Flask server, API routing, and file upload logic
├── chatbot_engine.py      # Groq LLM integration and JSON extraction prompts
├── scoring.py             # Algorithmic scoring weights and categorization rules
├── leads.json             # Local JSON database for CRM storage
│
├── index.html             # Main Frontend UI (Chat interface & Upload panel)
└── dashboard.html         # Analytics Dashboard UI
