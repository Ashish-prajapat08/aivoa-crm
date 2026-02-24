# 🤖 AI CRM HCP Module

An AI-powered CRM module for Healthcare Professionals (HCPs) built with **FastAPI**, **LangGraph**, **Supabase**, and **React**.

## 🌟 Features

- 🤖 **AI-Powered Interaction Logging** - Natural language processing for logging HCP interactions
- 📊 **Intelligent Analytics** - Automated sentiment analysis and entity extraction
- 🔍 **Smart Search** - Search HCPs by name, specialty, or hospital
- 📝 **Auto-Generated Summaries** - AI-generated interaction summaries
- 🎯 **Follow-up Recommendations** - AI-suggested follow-up actions
- 🔄 **Real-time Updates** - Powered by Supabase

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **LangGraph** - AI agent orchestration
- **Groq** - Fast LLM inference (Gemma2-9B-IT model)
- **Supabase** - PostgreSQL database with real-time capabilities
- **SQLAlchemy** - ORM for database operations

### Frontend
- **React** - UI library
- **Vite** - Build tool
- **Redux Toolkit** - State management
- **Axios** - HTTP client

## 📁 Project Structure

```
Aivoa-crm/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── database.py             # Supabase & SQLAlchemy config
│   ├── models.py               # Database models
│   ├── schemas.py              # Pydantic schemas
│   ├── langgraph_agent.py      # AI agent implementation
│   ├── requirements.txt        # Python dependencies
│   ├── supabase_init.sql       # Database initialization script
│   └── .env                    # Environment variables
├── frontend/
│   └── src/
│       ├── components/         # React components
│       ├── store/              # Redux store
│       └── App.jsx             # Main app component
├── SUPABASE_SETUP.md          # Detailed Supabase setup guide
└── README.md                   # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Supabase account (free tier)
- Groq API key (free tier)

### 1. Clone & Setup

```bash
# Clone the repository
cd Aivoa-crm

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
npm install
```

### 2. Get Groq API Key

1. Visit [console.groq.com](https://console.groq.com/keys)
2. Sign up and create an API key
3. Add to `backend/.env`

### 3. Configure Environment Variables

Edit `backend/.env`:

```bash
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key

# Database URL
DATABASE_URL=postgresql://postgres.[project-ref]:[password]@aws-0-[region].pooler.supabase.com:6543/postgres

# Groq API Key
GROQ_API_KEY=gsk_your_groq_api_key

# Server Config
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### 4. Run the Application

**Terminal 1 - Backend:**
```bash
cd backend
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

**Access the app:**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📊 Database Schema

### HCP Table
Stores Healthcare Professional information:
- Basic info (name, specialty, hospital)
- Contact details (email, phone)
- Location (city, state, country)
- Tier classification

### HCP Interaction Table
Logs all interactions with HCPs:
- Interaction details (type, date, time)
- Meeting info (attendees, topics, materials)
- AI insights (sentiment, summary, entities)
- Follow-up actions

## 🤖 AI Agent Tools

The LangGraph agent has 5 specialized tools:

1. **log_interaction** - Log new HCP interactions with AI analysis
2. **edit_interaction** - Update existing interactions
3. **search_hcp** - Find HCPs by various criteria
4. **analyze_sentiment** - Deep sentiment analysis of notes
5. **generate_follow_up** - AI-generated follow-up recommendations

## 📡 API Endpoints

### Health & Info
- `GET /` - API info
- `GET /health` - Health check
- `GET /api/tools` - List available AI tools

### HCPs
- `POST /api/hcps` - Create HCP
- `GET /api/hcps` - List all HCPs
- `GET /api/hcps/search?query=` - Search HCPs

### Interactions
- `POST /api/interactions` - Create interaction
- `GET /api/interactions` - List interactions
- `GET /api/interactions/{id}` - Get interaction
- `PUT /api/interactions/{id}` - Update interaction
- `DELETE /api/interactions/{id}` - Delete interaction

### AI Chat
- `POST /api/chat` - Chat with AI agent

## 🔒 Security

- ✅ Environment variables for sensitive data
- ✅ CORS configuration
- ✅ Supabase Row Level Security (RLS) ready
- ✅ API key authentication

## 🌐 Deployment

### Backend (Railway/Render/Fly.io)
1. Connect your repository
2. Add environment variables from `.env`
3. Deploy

### Frontend (Vercel/Netlify)
1. Connect your repository
2. Set build command: `npm run build`
3. Set output directory: `dist`
4. Add environment variables
5. Deploy

### Supabase
- Already cloud-hosted
- No additional deployment needed
- Enable RLS for production

## 📚 Documentation

- [Supabase Setup Guide](./SUPABASE_SETUP.md) - Complete Supabase configuration
- [FastAPI Docs](https://fastapi.tiangolo.com/) - FastAPI documentation
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/) - LangGraph guide
- [Groq Docs](https://console.groq.com/docs) - Groq API documentation

## 🆘 Troubleshooting

**Database Connection Issues:**
- Verify Supabase credentials in `.env`
- Check if project is paused in Supabase dashboard
- Ensure password in DATABASE_URL is correct

**AI Agent Not Working:**
- Verify GROQ_API_KEY is valid
- Check Groq API quota/limits
- Review backend logs for errors

**CORS Errors:**
- Add frontend URL to CORS_ORIGINS in `.env`
- Restart backend after changes

## 📝 License

MIT License - feel free to use this project for your own purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

**Built with ❤️ using Supabase, FastAPI, and LangGraph**

