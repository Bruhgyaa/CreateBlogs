# 🚀 Quick Start Guide - AI Blog Generator

## Your API Keys (Already Configured)
- **GEMINI_API_KEY**: `AIzaSyBDjI2aXhkxxnkV1x4qgio1qjZ9MIgSmyY` ✅
- **MODEL**: `gemini-1.5-flash` ✅  
- **SERPER_API_KEY**: `28cf765dc43f6615c9f79b2f82c38282ffa18f93` ✅

## 🎯 Step-by-Step Setup

### 1. Create Environment File
Create a `.env` file in the root directory with your API keys:

```bash
# Create .env file
echo "GEMINI_API_KEY=AIzaSyBDjI2aXhkxxnkV1x4qgio1qjZ9MIgSmyY" > .env
echo "MODEL=gemini-1.5-flash" >> .env
echo "SERPER_API_KEY=28cf765dc43f6615c9f79b2f82c38282ffa18f93" >> .env
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the Backend
```bash
python start_backend.py
```
**Expected Output:**
```
🚀 Starting AI Blog Generator Backend...
📍 API will be available at: http://localhost:8000
📚 API Documentation at: http://localhost:8000/docs
🔍 Health Check at: http://localhost:8000/health
🤖 Using Gemini model: gemini-1.5-flash
✅ GEMINI_API_KEY is set
✅ SERPER_API_KEY is set
```

### 4. Start the Frontend (New Terminal)
```bash
python start_frontend.py
```
**Expected Output:**
```
🎨 Starting AI Blog Generator Frontend...
✅ Backend is running
🚀 Starting Streamlit frontend...
📍 Frontend will be available at: http://localhost:8501
```

### 5. Access Your Application
- **🌐 Frontend**: http://localhost:8501
- **🔌 Backend API**: http://localhost:8000
- **📚 API Docs**: http://localhost:8000/docs

## 🎭 Test Your First Blog Generation

1. **Choose Style**: Select "Classic" or "Professional"
2. **Enter Keywords**: Try "artificial intelligence in healthcare"
3. **Add Links** (optional): 
   - Video: `https://youtube.com/watch?v=dQw4w9WgXcQ`
   - Article: `https://openai.com/blog`
4. **Click Generate**: Watch Gemini create your blog!

## 🔧 Troubleshooting

### If Backend Won't Start:
```bash
# Check if ports are free
netstat -an | findstr :8000
# Kill process if needed
taskkill /F /PID <PID>
```

### If Frontend Won't Start:
```bash
# Check if Streamlit is installed
pip install streamlit
# Check backend connection
curl http://localhost:8000/health
```

### If API Keys Don't Work:
- Verify your `.env` file exists and has correct keys
- Check that the backend shows "✅ GEMINI_API_KEY is set"
- Restart the backend after changing `.env`

## 🎉 You're Ready!

Your AI Blog Generator is now running with:
- ✅ Google Gemini 1.5 Flash for content generation
- ✅ Serper API for enhanced web search
- ✅ Query Fan-Out for rich content expansion
- ✅ Beautiful Streamlit interface
- ✅ FastAPI backend with auto-reload

Generate amazing blogs in seconds! 🚀

