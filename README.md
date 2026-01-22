# CivicEye: AI-Powered Civic Reporting Agent

CivicEye is a multimodal AI agent that incentivizes citizens to report infrastructure issues (potholes, garbage) by offering instant cashback. It uses **Qdrant** to detect duplicate reports and prevent fraud.

## 🚀 Setup Instructions

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt

2. Run the Agent:
python bot.py

3. Usage:

--Open the Telegram Bot.

--Send a photo of a pothole -> Get Rewarded.

--Send the same photo again -> Duplicate Detected (No Reward).

--Link UPI: /link_upi yourname@upi

🛠️ Technology Stack
---Memory: Qdrant (Vector Database)

---Vision: CLIP (OpenAI/HuggingFace)

---Interface: Telegram Bot API