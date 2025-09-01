import gspread
from oauth2client.service_account import ServiceAccountCredentials

scope = ["https://spreadsheets.google.com/feeds",
         "https://www.googleapis.com/auth/spreadsheets"]

creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)

sheet = client.open_by_url("https://docs.google.com/spreadsheets/d/1upmPTGyBP1VlRDKLrmvwnBbc94LOfWEE0iA-9RXrWAI/edit?usp=sharing").sheet1

data = sheet.get_all_values()
print("All data:", data)
