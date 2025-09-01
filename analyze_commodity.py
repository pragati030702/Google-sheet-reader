import argparse
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from openai import OpenAI

# --- Google Sheets Setup ---
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)

# Open both sheets
spreadsheet = client.open_by_url("https://docs.google.com/spreadsheets/d/1upmPTGyBP1VlRDKLrmvwnBbc94LOfWEE0iA-9RXrWAI/edit?usp=sharing")
sheet1 = spreadsheet.worksheet("centers")   # centers sheet
sheet2 = spreadsheet.worksheet("commods")   # commodities sheet

# --- Command-line arguments ---
parser = argparse.ArgumentParser()
parser.add_argument("--commodity", type=str, required=True, help="Commodity name, e.g., wheat")
parser.add_argument("--production", type=float, required=True, help="Production value, e.g., 100")
args = parser.parse_args()

commodity = args.commodity.lower()
production = args.production

# --- Step 1: Map commodity name to HS Code ---
commods_data = sheet2.get_all_records()
hs_code = None
for row in commods_data:
    if row["Name"].lower() == commodity:
        hs_code = row["HS Code"]
        break

if not hs_code:
    print(f"❌ Commodity '{commodity}' not found in sheet2.")
    exit()

# --- Step 2: Count how many centers belong to this HS Code ---
centers_data = sheet1.get_all_records()
total_centers = len(centers_data)
matching_centers = sum(1 for row in centers_data if row["HS Code"] == hs_code)

print(f"Commodity: {commodity}")
print(f"HS Code: {hs_code}")
print(f"Matching Centers: {matching_centers} / {total_centers}")

# --- Step 3: Calculate probability (production / centers) ---
probability = production / (matching_centers if matching_centers else 1)
print(f"Probability calculation: {production} / {matching_centers} = {probability}")

# --- Step 4: Make LLM Call ---
client_llm = OpenAI()

prompt = f"""
We have a commodity '{commodity}' with production {production}.
There are {matching_centers} centers associated with it out of {total_centers}.
Calculate the probability as production / centers and explain briefly.
"""

response = client_llm.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": prompt}]
)

print("\n🤖 LLM Response:")
print(response.choices[0].message.content)
