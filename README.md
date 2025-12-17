# Retail Chatbot E-commerce System

AI-powered conversational e-commerce platform with location-based inventory management.

## Features

- 🤖 **AI Chatbot**: Natural conversation using Mistral AI or local Ollama models
- 📍 **Location-based Inventory**: Find products at nearest stores using PIN code
- 🛒 **Smart Shopping Cart**: Context-aware product recommendations
- 💳 **Payment Integration**: Razorpay payment links
- 📦 **Order Tracking**: Real-time order status updates
- 🔄 **Returns Management**: Easy return/exchange flow

## Architecture

```
User Input → API Gateway → LangGraph Brain → Specialized Nodes → Database
                                  ↓
                    [Location, Sales, Support, Transaction]
```

## Prerequisites

1. **Python 3.11+**
2. **MongoDB** (running locally or cloud)
3. **Mistral AI API Key** OR **Ollama** installed locally
4. **Razorpay Account** (for payments)

## Local Setup Instructions

### Step 1: Install MongoDB

**Windows:**
```bash
# Download from: https://www.mongodb.com/try/download/community
# Or use MongoDB Atlas (cloud): https://www.mongodb.com/cloud/atlas
```

**Start MongoDB:**
```bash
# If installed locally
mongod
```

### Step 2: Install Ollama (Optional - for local LLM)

**Windows:**
```bash
# Download from: https://ollama.ai/download
# After installation, pull Mistral model:
ollama pull mistral
```

### Step 3: Clone and Setup Project

```bash
cd "C:\Users\Asus\yolov8\Mini1\ey tech"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Copy example file
copy .env.example .env
```

Edit `.env` with your settings:

```env
# Application
APP_NAME="Retail Chatbot E-commerce"
ENVIRONMENT=development
DEBUG=True
SECRET_KEY=your-random-secret-key-here

# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=retail_chatbot

# LLM Provider (Choose one)

# Option 1: Use Mistral AI (Cloud)
LLM_PROVIDER=mistral
MISTRAL_API_KEY=your-mistral-api-key
MISTRAL_MODEL=mistral-large-latest

# Option 2: Use Ollama (Local)
# LLM_PROVIDER=ollama
# OLLAMA_BASE_URL=http://localhost:11434
# OLLAMA_MODEL=mistral

# Razorpay (Get from: https://dashboard.razorpay.com/app/keys)
RAZORPAY_KEY_ID=your-razorpay-key-id
RAZORPAY_KEY_SECRET=your-razorpay-secret

# Geospatial
DEFAULT_SEARCH_RADIUS_KM=10
MAX_SEARCH_RADIUS_KM=50

# Session
SESSION_TIMEOUT_MINUTES=30
```

### Step 5: Run the Application

```bash
# Make sure MongoDB is running
# Make sure Ollama is running (if using local LLM)

# Run the application
python run.py
```

The application will start at: **http://127.0.0.1:8000**

### Step 6: Access the API

- **Interactive Docs**: http://127.0.0.1:8000/docs
- **API Root**: http://127.0.0.1:8000
- **Health Check**: http://127.0.0.1:8000/health

## API Endpoints

### Chat Endpoint

**POST** `/chat/message`

```json
{
  "message": "I need running shoes",
  "user_id": "optional-user-id"
}
```

Headers:
```
X-Session-ID: your-session-id (optional, will be created if not provided)
```

### Inventory Management

**POST** `/inventory/stores/create` - Create a new store
**GET** `/inventory/stores/nearby?pin_code=500033` - Find nearby stores
**POST** `/inventory/products/create` - Add product to catalog
**POST** `/inventory/inventory/add` - Add inventory to store
**GET** `/inventory/inventory/check-availability` - Check product availability

### Orders

**GET** `/orders/{order_id}` - Get order details
**GET** `/orders/user/{user_id}` - Get user's orders
**POST** `/orders/{order_id}/return` - Initiate return

## Testing the System

### 1. Create Sample Data

Run the sample data script:
```bash
python scripts/add_sample_data.py
```

### 2. Test Chat Flow

Using curl:
```bash
curl -X POST http://127.0.0.1:8000/chat/message \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"Hi\"}"
```

Using Python:
```python
import requests

response = requests.post(
    "http://127.0.0.1:8000/chat/message",
    json={"message": "I need Nike shoes"}
)
print(response.json())
```

### 3. Test Full Flow

1. **Start conversation**: "Hi"
2. **Provide location**: "500033" (PIN code)
3. **Search product**: "I need Nike running shoes"
4. **Buy product**: "Yes, buy it"
5. **Track order**: "Track order #ORD-XXX"

## Project Structure

```
retail-chatbot-system/
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── api/
│   │   ├── routes/          # API endpoints
│   │   └── dependencies.py  # Session management
│   ├── brain/               # AI Core (LangGraph)
│   │   ├── graph.py         # State machine
│   │   ├── state.py         # State schema
│   │   ├── prompts/         # LLM prompts
│   │   └── nodes/           # Specialized logic
│   ├── services/            # External integrations
│   │   ├── database.py      # MongoDB
│   │   ├── geo_engine.py    # Location logic
│   │   ├── llm_provider.py  # Mistral/Ollama
│   │   └── payment.py       # Razorpay
│   └── models/              # Database schemas
├── requirements.txt
├── run.py
└── .env
```

## How It Works

### Conversation Flow

1. **User sends message** → API receives request
2. **Session check** → Get/create session from MongoDB
3. **Location check** → If no PIN code, ask for it
4. **Intent classification** → LLM determines intent (discovery/tracking/return)
5. **Route to node** → Send to specialized node (Sales/Support/Transaction)
6. **Process request** → Node executes logic (search products, check inventory)
7. **Update session** → Save state to MongoDB
8. **Return response** → Send bot reply to user

### Location-based Inventory

1. User provides PIN code (e.g., "500033")
2. System converts PIN → Coordinates (lat/lng)
3. MongoDB geospatial query finds nearest stores
4. When user searches product, system checks inventory at nearest store only
5. Shows only products available nearby

## Troubleshooting

### MongoDB Connection Error
- Ensure MongoDB is running: `mongod`
- Check connection string in `.env`

### LLM API Error
- **Mistral**: Verify API key is correct
- **Ollama**: Ensure Ollama is running (`ollama serve`)
- Check model is pulled (`ollama pull mistral`)

### Import Errors
- Activate virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`

### Port Already in Use
- Change port in `run.py`: `port=8001`

## Next Steps

1. Add sample stores and products (see `scripts/add_sample_data.py`)
2. Test the chat flow via `/docs` interface
3. Integrate with a frontend (React/Vue)
4. Add authentication for users
5. Deploy to production (Railway, Render, AWS)

## License

MIT License
