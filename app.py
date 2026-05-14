from flask import Flask, request, jsonify
from flask_cors import CORS
from chatbot_engine import chat_with_bot, qualify_lead
from scoring import calculate_score, categorize_lead, get_followup_action
import json, os, re
from datetime import datetime

try:
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# ── Flexible column name mapping ─────────────────────────
COLUMN_ALIASES = {
    'name':         ['name','full name','contact name','lead name','your name','respondent'],
    'company':      ['company','company name','organization','organisation','firm','business'],
    'requirement':  ['requirement','what are you looking for','product','service','need','interest','looking for'],
    'budget':       ['budget','budget range','investment','spend','how much','price range'],
    'timeline':     ['timeline','when','time frame','when do you need','urgency','by when'],
    'decision_maker':['decision maker','decision making','are you decision maker','authority','decision','decision-maker'],
    'company_size': ['company size','employees','team size','headcount','no of employees','number of employees','staff']
}

def match_column(header):
    h = header.strip().lower()
    for key, aliases in COLUMN_ALIASES.items():
        if any(a in h for a in aliases):
            return key
    return None

def load_leads():
    if not os.path.exists("leads.json"):
        return []
    with open("leads.json","r") as f:
        try: return json.load(f)
        except: return []

def save_leads(leads):
    with open("leads.json","w") as f:
        json.dump(leads, f, indent=2)

def compute_stats(leads):
    total = len(leads)
    if total == 0:
        return {"total":0,"hot":0,"warm":0,"cold":0,"avg_score":0,"conversion_rate":0}
    hot  = sum(1 for l in leads if "Hot"  in l.get("category",""))
    warm = sum(1 for l in leads if "Warm" in l.get("category",""))
    cold = sum(1 for l in leads if "Cold" in l.get("category",""))
    avg  = round(sum(l.get("score",0) for l in leads)/total, 1)
    return {
        "total": total, "hot": hot, "warm": warm, "cold": cold,
        "avg_score": avg,
        "conversion_rate": round((hot/total)*100, 1)
    }

# ── CHAT ─────────────────────────────────────────────────
@app.route("/chat", methods=["POST","OPTIONS"])
def chat():
    if request.method == "OPTIONS": return jsonify({}), 200
    try:
        data    = request.json
        history = data.get("history", [])
        msg     = data.get("message", "")
        history.append({"role":"user","content":msg})
        response = chat_with_bot(history)
        history.append({"role":"assistant","content":response})
        done = "i now have everything i need" in response.lower()
        return jsonify({"response":response,"history":history,"is_complete":done})
    except Exception as e:
        import traceback; print(traceback.format_exc())
        return jsonify({"error":str(e)}), 500

# ── QUALIFY ──────────────────────────────────────────────
@app.route("/qualify", methods=["POST","OPTIONS"])
def qualify():
    if request.method == "OPTIONS": return jsonify({}), 200
    try:
        data    = request.json
        history = data.get("history",[])
        result  = qualify_lead(history)
        return jsonify(result)
    except Exception as e:
        import traceback; print(traceback.format_exc())
        return jsonify({"error":str(e)}), 500

# ── EXCEL UPLOAD ─────────────────────────────────────────
@app.route("/upload-excel", methods=["POST","OPTIONS"])
def upload_excel():
    if request.method == "OPTIONS": return jsonify({}), 200
    if not EXCEL_AVAILABLE:
        return jsonify({"error":"openpyxl not installed. Run: pip install openpyxl"}), 500

    if 'file' not in request.files:
        return jsonify({"error":"No file uploaded"}), 400

    file = request.files['file']
    if not file.filename.endswith(('.xlsx','.xls','.csv')):
        return jsonify({"error":"Please upload an Excel file (.xlsx) or CSV"}), 400

    try:
        wb   = openpyxl.load_workbook(file, read_only=True, data_only=True)
        ws   = wb.active
        rows = list(ws.iter_rows(values_only=True))

        if len(rows) < 2:
            return jsonify({"error":"Excel file is empty or has no data rows"}), 400

        # Map headers
        raw_headers = [str(h).strip() if h else "" for h in rows[0]]
        col_map     = {}
        for i, h in enumerate(raw_headers):
            key = match_column(h)
            if key and key not in col_map:
                col_map[key] = i

        processed = []
        errors    = []

        for row_idx, row in enumerate(rows[1:], start=2):
            if not any(row): continue  # skip empty rows

            def get(field):
                idx = col_map.get(field)
                if idx is None: return "Not provided"
                val = row[idx]
                return str(val).strip() if val else "Not provided"

            lead_info = {
                "name":          get("name"),
                "company":       get("company"),
                "requirement":   get("requirement"),
                "budget":        get("budget"),
                "timeline":      get("timeline"),
                "decision_maker":get("decision_maker"),
                "company_size":  get("company_size")
            }

            score    = calculate_score(lead_info)
            category = categorize_lead(score)
            followup = get_followup_action(category)

            result = {
                "lead_info":      lead_info,
                "score":          score,
                "category":       category,
                "followup_action":followup,
                "summary":        f"{lead_info['name']} from {lead_info['company']} scored {score}/100 and is classified as a {category}.",
                "timestamp":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "source":         "excel_upload"
            }
            processed.append(result)

        # Save all to leads.json
        leads = load_leads()
        leads.extend(processed)
        save_leads(leads)

        return jsonify({
            "processed": processed,
            "stats":     compute_stats(processed),
            "total_rows":len(processed),
            "errors":    errors
        })

    except Exception as e:
        import traceback; print(traceback.format_exc())
        return jsonify({"error": f"Failed to read Excel: {str(e)}"}), 500

# ── LEADS / DASHBOARD ─────────────────────────────────────
@app.route("/leads", methods=["GET"])
def get_leads():
    try:
        leads = load_leads()
        return jsonify({"leads":leads,"stats":compute_stats(leads)})
    except Exception as e:
        return jsonify({"error":str(e)}), 500

@app.route("/leads/clear", methods=["DELETE","OPTIONS"])
def clear_leads():
    if request.method == "OPTIONS": return jsonify({}), 200
    save_leads([])
    return jsonify({"message":"All leads cleared"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)