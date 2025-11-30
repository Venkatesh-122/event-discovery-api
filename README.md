# 🎯 Event Discovery API

**AI-Powered Event Recommendation Engine for Zoho SalesIQ Chatbot**

---

## 📋 Project Overview

This project builds a **dynamic event recommendation system** that integrates with a Zoho SalesIQ chatbot. Instead of showing hardcoded events, the bot now intelligently recommends events based on user profile (education level, field of study, interests, and location).

### 🎓 Academic Information
- **Student Name:** [Your Name]
- **Institution:** Dhanalakshmi Srinivasan University
- **Program:** B.Tech Computer Science Engineering
- **Project:** Zoho EventClick Submission
- **Date:** November 30, 2025

---

## ✨ Features

- ✅ **OAuth 2.0 Authentication** with Zoho
- ✅ **Real-time Data Integration** with Zoho Sheets (68+ events)
- ✅ **AI-Powered Recommendation Algorithm** with relevance scoring
- ✅ **Personalized Filtering** based on:
  - Education Level (UG, PG, 11th, etc.)
  - Field of Study (CSE, ECE, Mechanical, etc.)
  - Interests (Hackathons, Workshops, Internships, etc.)
  - Location (Bangalore, Delhi, Mumbai, Online, etc.)
- ✅ **RESTful API** with 5+ endpoints
- ✅ **Error Handling & Validation**
- ✅ **CORS Support** for cross-origin requests

---

## 🏗️ Technology Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3.9+ |
| **Framework** | Flask 2.3.3 |
| **API Style** | RESTful JSON |
| **Authentication** | OAuth 2.0 |
| **Data Source** | Zoho Sheets API |
| **Deployment** | Render.com / Railway.app |
| **Version Control** | Git & GitHub |

---

## 📦 Installation Guide

### Step 1: Prerequisites
Install Python 3.9+
Install Git
Create GitHub account
text

### Step 2: Clone Repository
git clone https://github.com/YOUR_USERNAME/event-discovery-api.git
cd event-discovery-api

text

### Step 3: Create Virtual Environment
On Windows
python -m venv venv
venv\Scripts\activate

On Mac/Linux
python3 -m venv venv
source venv/bin/activate

text

### Step 4: Install Dependencies
pip install -r requirements.txt

text

### Step 5: Setup Environment Variables
Copy .env.example to .env (or create .env with contents below)
cp .env.example .env

Edit .env and add your Zoho credentials:
CLIENT_ID=your_client_id_here
CLIENT_SECRET=your_client_secret_here
ORGANIZATION_KEY=your_org_key_here

text

### Step 6: Run Locally
python app.py

API will be available at http://localhost:8000
text

---

## 🚀 API Endpoints

### 1. Health Check
GET /health

Response:
{
"status": "healthy",
"service": "Event Discovery API",
"version": "1.0.0"
}

text

### 2. Start Authentication
GET /auth

Redirects to Zoho login page

text

### 3. OAuth Callback (Automatic)
GET /callback?code=XXXXXX&state=secure_state

Exchanges authorization code for access token

text

### 4. Get Recommended Events (MAIN ENDPOINT)
POST /get-recommended-events

Request Body:
{
"education_level": "UG",
"field": "CSE",
"interests": ["Hackathon", "Workshop"],
"location": "Bangalore"
}

Response:
{
"status": "success",
"user_profile": {...},
"total_events_in_db": 68,
"matching_events_count": 5,
"recommended_events": [
{
"rank": 1,
"event_name": "Smart India Hackathon 2024",
"date": "15/01/2026",
"location": "Pan India",
"type": "Hackathon",
"registration_link": "https://sih.gov.in/",
"relevance_score": 70
},
...
]
}

text

### 5. Test Filtering (For Debugging)
POST /test-filter

Request Body:
{
"education_level": "UG",
"field": "CSE",
"interests": ["Hackathon"],
"location": "Online"
}

Response:
{
"filtered_events": [...]
}

text

---

## 🧠 Recommendation Algorithm

The system uses a **relevance scoring algorithm**:

Score Calculation:
├─ Type/Interests Match: +40 points (highest priority)
├─ Field Match: +30 points
├─ Location Match: +20 points
└─ Education Level Match: +10 points

Total: Events with score > 0 are recommended
Sort: By score (descending)
Return: Top 5 events

text

---

## 🌐 Deployment Guide

### Option 1: Deploy to Render.com (Recommended)

1. **Create Render Account**
   - Go to render.com
   - Sign up with GitHub

2. **Create New Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select `main` branch

3. **Configure Deployment**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`

4. **Add Environment Variables**
   - Go to Environment section
   - Add all variables from `.env`:
     - `CLIENT_ID`
     - `CLIENT_SECRET`
     - `ORGANIZATION_KEY`
     - `SHEET_ID`
     - `FLASK_ENV=production`
     - `REDIRECT_URI=https://your-app-name.onrender.com/callback`

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (2-3 minutes)
   - Get your live URL

### Option 2: Deploy to Railway.app

1. Create account at railway.app
2. Connect GitHub
3. Create new project from repo
4. Add environment variables
5. Deploy

---

## 🤖 Bot Integration Guide

### Step 1: Get Your API URL
After deployment, note your API URL:
https://your-app-name.onrender.com

text

### Step 2: Modify Bot in Zoho SalesIQ
1. Open your Zoho SalesIQ bot
2. Find the "Recommended Events" node
3. Add webhook action to call your API:
POST https://your-deployed-api.onrender.com/get-recommended-events

text

### Step 3: Map Bot Variables to API
- Map user_education_level → education_level
- Map user_field → field
- Map user_interests → interests
- Map user_location → location

### Step 4: Parse Response
Extract from API response:
- recommended_events array
- Display top 5 events

---

## 📊 Project Structure

event-discovery-api/
├── app.py # Main Flask application
├── config.py # Configuration management
├── requirements.txt # Python dependencies
├── .env # Environment variables (DO NOT COMMIT)
├── .env.example # Environment template
├── .gitignore # Git ignore rules
├── README.md # This file
└── venv/ # Virtual environment

text

---

## 🔐 Security Notes

⚠️ **Important Security Practices:**

1. **Never commit `.env` file to GitHub**
   - Use `.gitignore` to exclude it
   - Use `.env.example` for template

2. **Keep Client Secret safe**
   - Don't share in emails/messages
   - Use environment variables in production

3. **Use HTTPS in production**
   - Update REDIRECT_URI to HTTPS

4. **Validate all inputs**
   - API validates user profile data
   - Prevents injection attacks

---

## 🧪 Testing

### Test Locally
Terminal 1: Start API
python app.py

Terminal 2: Test endpoints
curl http://localhost:8000/health

Test with dummy data (no auth needed)
curl -X POST http://localhost:8000/test-filter
-H "Content-Type: application/json"
-d '{"education_level":"UG","field":"CSE","interests":["Hackathon"],"location":"Online"}'

text

---

## 🐛 Troubleshooting

### Issue: "No access token"
**Solution:** Call `/auth` endpoint first to authenticate

### Issue: "Missing environment variables"
**Solution:** Check `.env` file has all required variables

### Issue: Zoho API errors
**Solution:** Verify Organization Key and Sheet ID are correct

### Issue: CORS errors
**Solution:** Already configured in `app.py`

---

## 📈 Future Enhancements

- [ ] Database integration (PostgreSQL)
- [ ] Caching layer (Redis)
- [ ] User preferences storage
- [ ] Advanced filtering options
- [ ] Event notifications
- [ ] Analytics dashboard
- [ ] Mobile app integration

---

## 📞 Support & Questions

- Check `/` endpoint for API documentation
- Review code comments in `app.py`
- Test with `/test-filter` endpoint

---

## 📜 License

Open source for educational purposes

---

## 👨‍💼 Author

**Your Name**  
B.Tech CSE Student  
Dhanalakshmi Srinivasan University  
Email: your.email@example.com  
GitHub: https://github.com/YOUR_USERNAME

---

## 🎉 Acknowledgments

- Zoho