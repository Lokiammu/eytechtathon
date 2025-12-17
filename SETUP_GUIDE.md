# Quick Setup Guide - Local Installation

## Step-by-Step Installation

### 1. Install Prerequisites

#### Install Python 3.11+
Download from: https://www.python.org/downloads/

#### Install MongoDB
**Option A: Local MongoDB (Windows)**
- Download: https://www.mongodb.com/try/download/community
- Install and start MongoDB Compass

**Option B: MongoDB Atlas (Cloud - Easier)**
- Sign up: https://www.mongodb.com/cloud/atlas
- Create free cluster
- Get connection string

#### Install Ollama (For Local LLM)
- Download: https://ollama.ai/download
- After installation, pull Mistral:
```bash
ollama pull mistral
```

### 2. Setup Project

```bash
# Navigate to project folder
cd "C:\Users\Asus\yolov8\Mini1\ey tech"

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

Create `.env` file (copy from `.env.example`):

```env
# Application
SECRET_KEY=mysecretkey123

# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=retail_chatbot

# LLM - Using Ollama (Local)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral

# Razorpay (Optional - for payment testing)
RAZORPAY_KEY_ID=your_key
RAZORPAY_KEY_SECRET=your_secret

# Settings
DEFAULT_SEARCH_RADIUS_KM=10
SESSION_TIMEOUT_MINUTES=30
```

### 4. Start Services

**Terminal 1 - Start MongoDB:**
```bash
# If using local MongoDB
mongod

# Or MongoDB Compass - just open it
```

**Terminal 2 - Start Ollama:**
```bash
ollama serve
```

**Terminal 3 - Start Application:**
```bash
# Activate venv
venv\Scripts\activate

# Add sample data (first time only)
python scripts/add_sample_data.py

# Run the application
python run.py
```

### 5. Test the Application

Open browser: http://127.0.0.1:8000/docs

Try the chat endpoint:
```json
POST /chat/message
{
  "message": "Hi"
}
```

## Testing the Full Flow

### Test Conversation:

1. **Start chat:**
   ```json
   POST /chat/message
   {"message": "Hi"}
   ```
   Response: Bot asks for location

2. **Provide PIN code:**
   ```json
   POST /chat/message
   {"message": "500033"}
   Headers: X-Session-ID: <session_id_from_step_1>
   ```
   Response: Location confirmed, asks what you're looking for

3. **Search product:**
   ```json
   POST /chat/message
   {"message": "I need Nike running shoes size 9"}
   Headers: X-Session-ID: <same_session_id>
   ```
   Response: Shows available Nike shoes at nearby store

4. **Buy product:**
   ```json
   POST /chat/message
   {"message": "Yes, buy it"}
   Headers: X-Session-ID: <same_session_id>
   ```
   Response: Order created with payment link

## Common Issues

### "MongoDB connection failed"
- Ensure MongoDB is running
- Check MONGODB_URL in .env

### "LLM provider error"
- Ensure Ollama is running: `ollama serve`
- Check model is downloaded: `ollama list`

### "Module not found"
- Activate virtual environment: `venv\Scripts\activate`
- Reinstall: `pip install -r requirements.txt`

## API Testing with Postman/Thunder Client

Import this collection:

```json
{
  "info": {
    "name": "Retail Chatbot API"
  },
  "item": [
    {
      "name": "Chat - Start Conversation",
      "request": {
        "method": "POST",
        "url": "http://127.0.0.1:8000/chat/message",
        "body": {
          "mode": "raw",
          "raw": "{\"message\": \"Hi\"}"
        },
        "header": [
          {"key": "Content-Type", "value": "application/json"}
        ]
      }
    },
    {
      "name": "Check Nearby Stores",
      "request": {
        "method": "GET",
        "url": "http://127.0.0.1:8000/inventory/stores/nearby?pin_code=500033"
      }
    }
  ]
}
```

## Next Steps

1. ✅ Start all services
2. ✅ Add sample data
3. ✅ Test chat flow
4. 📱 Build a frontend (React/Vue)
5. 🚀 Deploy to production

## Getting Help

- Check logs in terminal for error messages
- Verify all services are running
- Check MongoDB Compass to see data
- Test API endpoints individually using /docs
