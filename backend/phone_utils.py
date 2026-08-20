import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.DEBUG)

def parse_date(value):
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        return None
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None

def load_phone_data(filename):
    data = []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    logging.debug("Skipping invalid JSON line")
                    continue
                # Parse date if present
                if "date" in entry:
                    parsed = parse_date(entry["date"])
                    if parsed:
                        entry["date"] = parsed
                data.append(entry)
    except FileNotFoundError:
        logging.error("Data file not found: %s", filename)
    return data

def _to_number(val):
    try:
        return float(val)
    except Exception:
        return None

def filter_phones(data, budget, phone_type, specs):
    result = []
    phone_type_norm = phone_type.strip().lower() if isinstance(phone_type, str) else ""
    for phone in data:
        # Ensure we have a numeric price
        price = _to_number(phone.get("Price"))
        if price is None:
            continue
        if budget and price > budget:
            continue
        # type check (case-insensitive, substring)
        if phone_type_norm:
            ptype = str(phone.get("Type", "")).lower()
            if phone_type_norm not in ptype:
                continue
        # specs matching: numeric specs use >=, strings use substring (case-insensitive)
        match = True
        for k, v in (specs or {}).items():
            phone_val = phone.get(k)
            if phone_val is None:
                match = False
                break
            # numeric comparison if spec value is numeric
            spec_num = _to_number(v)
            phone_num = _to_number(phone_val)
            if spec_num is not None and phone_num is not None:
                if phone_num < spec_num:
                    match = False
                    break
            else:
                # string substring match
                if str(v).strip().lower() not in str(phone_val).strip().lower():
                    match = False
                    break
        if match:
            result.append(phone)
    return result
