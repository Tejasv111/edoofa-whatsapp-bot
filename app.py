import os
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from google import genai
import gspread
from oauth2client.service_account import ServiceAccountCredentials

app = Flask(__name__)


client_ai = genai.Client()


scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)
sheet = client.open("Edoofa_Leads").sheet1

@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Edoofa AI WhatsApp Lead Bot</title>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;600;700;800&display=swap" rel="stylesheet">
        <style>
            :root {
                --bg-color: #080c14;
                --card-bg: rgba(17, 24, 39, 0.7);
                --card-border: rgba(255, 255, 255, 0.08);
                --text-primary: #f3f4f6;
                --text-secondary: #9ca3af;
                --primary: #3b82f6;
                --primary-glow: rgba(59, 130, 246, 0.35);
                --accent: #8b5cf6;
                --success: #10b981;
            }
            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }
            body {
                background-color: var(--bg-color);
                background-image: 
                    radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.12) 0px, transparent 50%),
                    radial-gradient(at 100% 100%, rgba(139, 92, 246, 0.12) 0px, transparent 50%);
                color: var(--text-primary);
                font-family: 'Inter', sans-serif;
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 2rem 1rem;
                overflow-x: hidden;
            }
            .container {
                max-width: 720px;
                width: 100%;
                background: var(--card-bg);
                backdrop-filter: blur(16px);
                border: 1px solid var(--card-border);
                border-radius: 24px;
                padding: 3rem 2.5rem;
                box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3), 0 0 80px rgba(59, 130, 246, 0.05);
                position: relative;
            }
            .container::before {
                content: '';
                position: absolute;
                top: -1px;
                left: 20%;
                right: 20%;
                height: 1px;
                background: linear-gradient(90deg, transparent, var(--primary), var(--accent), transparent);
            }
            header {
                text-align: center;
                margin-bottom: 2.5rem;
            }
            .badge-container {
                display: inline-flex;
                align-items: center;
                gap: 8px;
                background: rgba(16, 185, 129, 0.1);
                border: 1px solid rgba(16, 185, 129, 0.2);
                padding: 6px 14px;
                border-radius: 9999px;
                font-size: 0.85rem;
                font-weight: 500;
                color: var(--success);
                margin-bottom: 1.5rem;
            }
            .pulse-dot {
                width: 8px;
                height: 8px;
                background-color: var(--success);
                border-radius: 50%;
                box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
                animation: pulse 1.6s infinite;
            }
            @keyframes pulse {
                0% {
                    transform: scale(0.95);
                    box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
                }
                70% {
                    transform: scale(1);
                    box-shadow: 0 0 0 8px rgba(16, 185, 129, 0);
                }
                100% {
                    transform: scale(0.95);
                    box-shadow: 0 0 0 0 rgba(16, 185, 129, 0);
                }
            }
            h1 {
                font-family: 'Outfit', sans-serif;
                font-size: 2.4rem;
                font-weight: 800;
                line-height: 1.2;
                margin-bottom: 0.75rem;
                background: linear-gradient(135deg, #ffffff 30%, #a5b4fc 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                letter-spacing: -0.02em;
            }
            .subtitle {
                color: var(--text-secondary);
                font-size: 1.05rem;
                line-height: 1.6;
                max-width: 580px;
                margin: 0 auto;
            }
            .section-title {
                font-family: 'Outfit', sans-serif;
                font-size: 1.15rem;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: var(--text-secondary);
                margin-bottom: 1.25rem;
                font-weight: 600;
                display: flex;
                align-items: center;
                gap: 10px;
            }
            .section-title::after {
                content: '';
                flex-grow: 1;
                height: 1px;
                background: var(--card-border);
            }
            .flow-container {
                display: flex;
                flex-direction: column;
                gap: 1rem;
                margin-bottom: 2.5rem;
            }
            .flow-step {
                background: rgba(255, 255, 255, 0.02);
                border: 1px solid var(--card-border);
                border-radius: 16px;
                padding: 1.25rem 1.5rem;
                display: flex;
                gap: 1.25rem;
                align-items: flex-start;
                transition: all 0.25s ease;
            }
            .flow-step:hover {
                transform: translateY(-2px);
                border-color: rgba(59, 130, 246, 0.25);
                background: rgba(255, 255, 255, 0.03);
            }
            .step-number {
                background: linear-gradient(135deg, var(--primary), var(--accent));
                color: white;
                font-weight: bold;
                font-family: 'Outfit', sans-serif;
                width: 28px;
                height: 28px;
                border-radius: 8px;
                display: flex;
                align-items: center;
                justify-content: center;
                flex-shrink: 0;
                font-size: 0.9rem;
            }
            .step-content h3 {
                font-family: 'Outfit', sans-serif;
                font-size: 1.05rem;
                font-weight: 600;
                margin-bottom: 0.25rem;
            }
            .step-content p {
                color: var(--text-secondary);
                font-size: 0.92rem;
                line-height: 1.5;
            }
            .tech-grid {
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 0.75rem;
                margin-bottom: 3rem;
            }
            @media (max-width: 540px) {
                .tech-grid {
                    grid-template-columns: 1fr;
                }
                .container {
                    padding: 2rem 1.5rem;
                }
            }
            .tech-pill {
                background: rgba(255, 255, 255, 0.02);
                border: 1px solid var(--card-border);
                border-radius: 12px;
                padding: 0.85rem 1.25rem;
                display: flex;
                align-items: center;
                gap: 10px;
                font-size: 0.9rem;
                font-weight: 500;
            }
            .tech-pill svg {
                width: 18px;
                height: 18px;
                fill: var(--primary);
            }
            .tech-pill span {
                color: var(--text-primary);
            }
            .actions {
                text-align: center;
            }
            .btn-github {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                gap: 12px;
                background: linear-gradient(135deg, var(--primary) 0%, var(--accent) 100%);
                color: white;
                padding: 1rem 2rem;
                text-decoration: none;
                border-radius: 14px;
                font-weight: 600;
                font-family: 'Outfit', sans-serif;
                font-size: 1.05rem;
                transition: all 0.3s ease;
                box-shadow: 0 4px 20px var(--primary-glow);
            }
            .btn-github:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 30px rgba(59, 130, 246, 0.45);
                filter: brightness(1.05);
            }
            .btn-github svg {
                width: 20px;
                height: 20px;
                fill: currentColor;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <div class="badge-container">
                    <span class="pulse-dot"></span>
                    System Live and Running
                </div>
                <h1>Edoofa AI WhatsApp Bot</h1>
                <p class="subtitle">An intelligent CRM integration that captures, parses, and logs student admissions inquiries from WhatsApp using LLMs.</p>
            </header>

            <main>
                <h2 class="section-title">How It Works</h2>
                <div class="flow-container">
                    <div class="flow-step">
                        <div class="step-number">1</div>
                        <div class="step-content">
                            <h3>WhatsApp Inbound</h3>
                            <p>Prospective students send questions on WhatsApp. Twilio receives the message and triggers our Flask webhook.</p>
                        </div>
                    </div>
                    <div class="flow-step">
                        <div class="step-number">2</div>
                        <div class="step-content">
                            <h3>AI Information Extraction</h3>
                            <p>The message is processed by Gemini 2.5 Flash to automatically extract the student's Name and Inquiry.</p>
                        </div>
                    </div>
                    <div class="flow-step">
                        <div class="step-number">3</div>
                        <div class="step-content">
                            <h3>Automatic Sheets Logging</h3>
                            <p>The structured data is instantaneously saved to the Edoofa Leads Google Sheet for the admissions team.</p>
                        </div>
                    </div>
                </div>

                <h2 class="section-title">Tech Stack</h2>
                <div class="tech-grid">
                    <div class="tech-pill">
                        <svg viewBox="0 0 24 24"><path d="M12 2A10 10 0 0 0 2 12a10 10 0 0 0 10 10 10 10 0 0 0 10-10A10 10 0 0 0 12 2zm1 17.93V13h2v-2h-2V9.07a3 3 0 0 1 3-3h1V4.11h-1a5 5 0 0 0-5 5V11H9v2h2v6.93a8 8 0 0 1-1.07-15.86V6h2v-1.89A8 8 0 0 1 13 19.93z"/></svg>
                        <span>Python Flask Backend</span>
                    </div>
                    <div class="tech-pill">
                        <svg viewBox="0 0 24 24"><path d="M19.07 4.93a10 10 0 0 0-14.14 0 10 10 0 0 0 0 14.14 10 10 0 0 0 14.14 0 10 10 0 0 0 0-14.14zM12 17a5 5 0 1 1 5-5 5 5 0 0 1-5 5z"/></svg>
                        <span>Twilio WhatsApp API</span>
                    </div>
                    <div class="tech-pill">
                        <svg viewBox="0 0 24 24"><path d="M12 2L2 22h20L12 2zm0 4.8L18.6 18H5.4L12 6.8z"/></svg>
                        <span>Google Gemini AI</span>
                    </div>
                    <div class="tech-pill">
                        <svg viewBox="0 0 24 24"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-2 10H7v-2h10v2z"/></svg>
                        <span>Google Sheets API</span>
                    </div>
                </div>

                <div class="actions">
                    <a href="https://github.com/Tejasv111/edoofa-whatsapp-bot" class="btn-github">
                        <svg viewBox="0 0 24 24"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>
                        View Project on GitHub
                    </a>
                </div>
            </main>
        </div>
    </body>
    </html>
    """

@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    incoming_msg = request.values.get('Body', '').strip()
    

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


        parts = ai_text.split(",")
        name = parts[0].split(":")[1].strip() 
        inquiry = parts[1].split(":")[1].strip()
        

        sheet.append_row([name, inquiry, "Needs Follow-up"])
        
        reply_text = f"Thanks {name}! I've logged your question: '{inquiry}'. Our admissions team will reach out shortly."
    except Exception as e:

        print(f"Error during AI parsing or Sheets upload: {e}") 
        reply_text = "I received your message, but I'm having trouble logging it right now. We will get back to you!"


    resp = MessagingResponse()
    resp.message(reply_text)
    return str(resp)

if __name__ == "__main__":
    app.run(port=5000, debug=True)