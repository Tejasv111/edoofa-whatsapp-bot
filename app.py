import os
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from google import genai
import gspread
from oauth2client.service_account import ServiceAccountCredentials

app = Flask(__name__)

# 1. Setup Gemini 
client_ai = genai.Client()

# 2. Setup Google Sheets
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)
sheet = client.open("Edoofa_Leads").sheet1

@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    incoming_msg = request.values.get('Body', '').strip()
    
    # 3. AI Extraction Prompt
    prompt = f"""
    You are a data extraction bot for a university. 
    Read this message: "{incoming_msg}"
    Extract the person's Name and their Question/Inquiry. 
    You MUST format your response exactly like this, on one line, separated by a comma:
    Name: [Their Name], Inquiry: [Their Question]
    If you don't know the name, put 'Unknown'.
    """
    
    try:
        response = client_ai.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        ai_text = response.text

        # 4. Parse the AI response (BUG FIXED HERE)
        parts = ai_text.split(",")
        name = parts[0].split(":")[1].strip() 
        inquiry = parts[1].split(":")[1].strip()
        
        # 5. Save to Google Sheets
        sheet.append_row([name, inquiry, "Needs Follow-up"])
        
        reply_text = f"Thanks {name}! I've logged your question: '{inquiry}'. Our admissions team will reach out shortly."
    except Exception as e:
        # Added print(e) so your terminal will tell you exactly what went wrong if it crashes!
        print(f"Error during AI parsing or Sheets upload: {e}") 
        reply_text = "I received your message, but I'm having trouble logging it right now. We will get back to you!"

    # 6. Send WhatsApp Reply
    resp = MessagingResponse()
    resp.message(reply_text)
    return str(resp)

if __name__ == "__main__":
    app.run(port=5000, debug=True)