from flask import Flask, request, jsonify
from flask_cors import CORS
from phone_utils import load_phone_data, filter_phones  # Ensure 'phone_utils.py' exists in the same directory as this file
from datetime import datetime
import logging

app = Flask(__name__)
CORS(app)

# configure logging to see incoming requests and errors
logging.basicConfig(level=logging.DEBUG)

data = load_phone_data("phones_and_pricehistory.txt")

@app.route("/")
def health():
    # simple health endpoint to check server and data
    return jsonify({"status": "ok", "items_loaded": len(data)})

@app.route("/filter", methods=["POST", "GET"])
def filter_phones_route():
    # Accept GET for quick debugging as well (query params)
    if request.method == "GET":
        # build a minimal req dict from query params
        req = {
            "budget": request.args.get("budget", ""),
            "type": request.args.get("type", ""),
            "specs": {}
        }
        # include any spec query params (e.g., ram=8)
        for k, v in request.args.items():
            if k not in ("budget", "type"):
                req["specs"][k] = v
    else:
        req = request.get_json(silent=True)

    if not req:
        logging.debug("No JSON body received for /filter")
        return jsonify({"error": "No JSON body received"}), 400

    # validate budget
    try:
        budget = int(req.get("budget", 0)) if req.get("budget", "") != "" else 0
    except (ValueError, TypeError):
        logging.debug("Invalid budget value: %s", req.get("budget"))
        return jsonify({"error": "Invalid budget value"}), 400

    phone_type = req.get("type", "")
    specs = req.get("specs", {}) or {}

    logging.debug("Filter request: budget=%s type=%s specs=%s", budget, phone_type, specs)
    filtered = filter_phones(data, budget, phone_type, specs)
    logging.debug("Filter result count: %d", len(filtered))
    return jsonify({"count": len(filtered), "results": filtered})

@app.route("/price_history/<name>")
def price_history(name):
    history = [p for p in data if p.get("Name", "").lower() == name.lower()]
    # Ensure 'date' exists and is valid
    valid_history = []
    for p in history:
        date_val = p.get("date")
        if not date_val:
            continue
        # Convert date string to datetime if needed
        if isinstance(date_val, str):
            try:
                p["date"] = datetime.strptime(date_val, "%Y-%m-%d")
            except ValueError:
                # try other common formats
                try:
                    p["date"] = datetime.strptime(date_val, "%d-%m-%Y")
                except ValueError:
                    continue
        valid_history.append(p)
    valid_history.sort(key=lambda x: x["date"])
    formatted = [
        {
            "date": x["date"].strftime("%d-%m-%Y"),
            "price": x.get("Price")
        }
        for x in valid_history
    ]
    return jsonify(formatted)

if __name__ == "__main__":
    # bind to all interfaces for easier testing; change port if needed
    app.run(debug=True, host="0.0.0.0", port=5000)
