import csv
import re
from datetime import datetime

FILENAME = "phones_and_pricehistory.txt"

def load_phone_data(filename):
    """Load phone data from your merged CSV file."""
    data = []
    with open(filename, "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                phone = {
                    "Name": row["Name"].strip(),
                    "Brand": row["Brand"].strip(),
                    "date": datetime.strptime(row["date"], '%d-%m-%Y'),
                    "Price": int(re.sub(r'[^\d]', '', row["Price"])),
                    "RAM": int(row["RAM"]),
                    "Battery": int(row["Battery"]),
                    "Camera": int(row["Camera"]),
                    "Storage": int(row["Storage"]),
                    "Antutu": int(row["Antutu"]),
                    "Charging": int(row["Charging"]),
                    "FPS": int(row["FPS"]),
                    "Type": row["Type"].strip()
                }
                data.append(phone)
            except Exception:
                continue
    return data

def get_user_input():
    """Collect user preferences and filters."""
    print("📱 Welcome to Smartphone Recommendation + Price Tracking 📱")
    print("-" * 50)
    while True:
        budget_input = input("Enter your max budget (₹): ")
        if re.match(r'\d+', budget_input):
            budget = int(budget_input)
            break
        else:
            print("⚠️ Please enter a valid numeric value for budget.")
    print("\nWhat type of phone are you looking for?")
    print("1. Gaming\n2. Camera\n3. Flagship\n4. Budget")
    phone_type = input("Enter your choice: ").capitalize()
    print("\nOptional specifications (Press Enter to skip):")
    specs = {
        'RAM': input("Min RAM (GB): "),
        'Storage': input("Min Storage (GB): "),
        'Battery': input("Min Battery (mAh): "),
        'Charging': input("Min Charging (W): "),
        'Camera': input("Min Camera (MP): "),
        'FPS': input("Min FPS (Hz): "),
        'Antutu': input("Min Antutu Score: ")
    }
    return budget, phone_type, specs

def filter_phones(data, budget, phone_type, specs):
    """Filter phones as per user query."""
    results = []
    for phone in data:
        if phone["Price"] > budget or phone["Type"] != phone_type:
            continue
        match = True
        if specs['RAM'] and phone["RAM"] < int(specs['RAM']):
            match = False
        if specs['Battery'] and phone["Battery"] < int(specs['Battery']):
            match = False
        if specs['Camera'] and phone["Camera"] < int(specs['Camera']):
            match = False
        if specs['FPS'] and phone["FPS"] < int(specs['FPS']):
            match = False
        if specs['Antutu'] and phone["Antutu"] < int(specs['Antutu']):
            match = False
        if match:
            results.append(phone)
    return results

def display_results(phones):
    if not phones:
        print("\nNo matching phones found.")
        return
    print("\n---------- Matching Phones ----------")
    print(f"Total Matches: {len(phones)}")
    # Remove duplicate phone entries by name (keep first per name)
    unique_phones = []
    seen = set()
    for phone in phones:
        if phone['Name'] not in seen:
            unique_phones.append(phone)
            seen.add(phone['Name'])
    for i, phone in enumerate(unique_phones, start=1):
        print(f"{i}. {phone['Name']} (₹{phone['Price']})")
        print(
            f" RAM: {phone['RAM']}GB | Battery: {phone['Battery']}mAh |"
            f" Camera: {phone['Camera']}MP | Storage: {phone['Storage']}GB |"
            f" Antutu: {phone['Antutu']} | Charging: {phone['Charging']}W |"
            f" FPS: {phone['FPS']}Hz | Type: {phone['Type']}"
        )
        print("-" * 80)
    choice = input("\nEnter serial number of phone for price history: ").strip()
    try:
        index = int(choice) - 1
        if 0 <= index < len(unique_phones):
            selected_name = unique_phones[index]['Name']
            analyze_price_history(phones, selected_name)
        else:
            print("Invalid serial number.")
    except ValueError:
        print("Invalid input. Please enter a number.")

def analyze_price_history(data, product_name):
    product_data = [item for item in data if item['Name'].lower() == product_name.lower()]
    if not product_data:
        print("No price data for this phone.")
        return
    product_data.sort(key=lambda x: x['date'])
    prices = [p['Price'] for p in product_data]
    avg_price = sum(prices) / len(prices)
    lowest = min(product_data, key=lambda x: x['Price'])
    highest = max(product_data, key=lambda x: x['Price'])
    print(f"\nProduct: {product_name}")
    print(f"Date Range: {product_data[0]['date'].strftime('%Y-%m-%d')} to {product_data[-1]['date'].strftime('%Y-%m-%d')}")
    print(f"Average Price: ₹{avg_price:,.0f}")
    print(f"Lowest Price: ₹{lowest['Price']:,.0f} on {lowest['date'].strftime('%Y-%m-%d')}")
    print(f"Highest Price: ₹{highest['Price']:,.0f} on {highest['date'].strftime('%Y-%m-%d')}")

if __name__ == "__main__":
    phone_data = load_phone_data(FILENAME)
    if not phone_data:
        print("No phone data available. Check the CSV file.")
    else:
        budget, phone_type, specs = get_user_input()
        filtered_phones = filter_phones(phone_data, budget, phone_type, specs)
        display_results(filtered_phones)









