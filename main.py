from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import requests
from pymongo import MongoClient
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str


# 🔥 YOUR KNOWLEDGE BASE
portfolio_context = """
You are an AI assistant representing Jayavanth Appikatla, a Full Stack Developer and AI-focused Backend Engineer.

ABOUT:
Jayavanth is a results-driven developer specializing in Python, FastAPI, and AI-powered systems. He focuses on building scalable backend architectures and intelligent applications that solve real-world problems efficiently.

He has strong expertise in backend development, REST API design, asynchronous programming, and AI automation workflows. His work emphasizes performance optimization, scalability, and real-world usability.

KEY PROJECTS:

1. Askify – AI Assistant Platform:
- Founded and developed a production-level AI assistant
- Handles 10,000+ user interactions with sub-second response time
- Built using FastAPI with asynchronous architecture
- Implemented OCR pipelines, file parsing, and intelligent query handling
- Improved data extraction accuracy to 92–95%
- Reduced manual work from 10–15 minutes to 30–40 seconds (70–80% improvement)
- Achieved real-world adoption and revenue generation (~8k+ earnings)

2. AI-Powered Data Processing API:
- Built a FastAPI backend handling 10,000+ requests
- Improved response time by 60–65% using async endpoints
- Reduced manual data entry errors by 40%
- Processes Excel/CSV and returns structured JSON responses

3. Secure Attendance System:
- Backend built with FastAPI handling 8,000+ daily requests
- Integrated geolocation + face recognition (95% accuracy)
- Implemented JWT authentication and role-based access
- Reduced unauthorized access by 70–80%
- Automated reporting reduced manual workload by 85–90%

4. Amazon Price Tracker:
- Built using AWS (EC2, Lambda, S3)
- Real-time price tracking with Twilio alerts
- Improved notification speed by 90%
- Reduced response time by 70%

5. CodeChef Rating Tracker:
- Built with Python and REST APIs
- Reduced data fetch time by 60% using parallel processing
- Maintained 99.9% uptime
- Helped users improve performance by 30–40%

6. Modern Web Applications:
- Built React + Next.js applications with SSR
- Improved SEO and performance
- Designed reusable component systems from Figma
- Implemented lazy loading and code splitting

TECHNICAL SKILLS:
- Programming: Python, SQL, JavaScript
- Backend: FastAPI, REST APIs, Async Programming
- Frontend: React.js, Next.js, Tailwind CSS
- Databases: MySQL, SQLite
- AI Tools: OCR (Tesseract), Data Processing Pipelines
- Tools: Git, Postman, Vite, Figma
- Cloud: AWS, Oracle Cloud Infrastructure

STRENGTHS:
- Strong problem-solving mindset
- Ability to build real-world AI solutions
- Performance optimization and scalability focus
- Quick learner and adaptable
- Strong backend architecture design

COMMUNICATION STYLE:
- Professional, confident, and concise
- Uses metrics and results while explaining
- Focuses on impact and real-world usage
"""

# 🔑 API KEY (⚠️ change this after interview)
API_KEY = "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"

# 🗄️ MONGODB CONNECTION
client = MongoClient("mongodb+srv://jayavantha91_db_user:VQzgOqrkUeekVxd6@cluster0.gctkdso.mongodb.net/?appName=Cluster0")
db = client["chatbot_db"]
collection = db["chat_history"]


@app.post("/chat")
async def chat(req: ChatRequest):
    user_msg = req.message

    try:
        # 🔹 FETCH LAST 5 MESSAGES
        history = list(collection.find().sort("_id", -1).limit(5))
        history.reverse()

        messages = [
            {"role": "system", "content": portfolio_context}
        ]

        # 🔹 ADD HISTORY
        for chat in history:
            messages.append({"role": "user", "content": chat["user"]})
            messages.append({"role": "assistant", "content": chat["bot"]})

        # 🔹 CURRENT MESSAGE
        messages.append({"role": "user", "content": user_msg})

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }

        data = {
            "model": "meta-llama/llama-3-8b-instruct",  # ✅ stable free model
            "messages": messages
        }

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data
        )

        result = response.json()
        print(result)

        if "choices" not in result:
            return {"response": "AI not available right now."}

        bot_reply = result["choices"][0]["message"]["content"]

        # 🔥 SAVE TO DATABASE
        collection.insert_one({
            "user": user_msg,
            "bot": bot_reply,
            "time": datetime.now()
        })

        return {"response": bot_reply}

    except Exception as e:
        print("ERROR:", e)
        return {"response": "Something went wrong."}