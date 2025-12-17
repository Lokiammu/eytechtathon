# Testing Guide - E-commerce Chatbot

## ✅ System Status

All components are working and database is populated with real data.

## Quick Test Commands

```bash
# 1. Verify database data
python verify_data.py

# 2. Test location/geocoding
python test_location.py

# 3. Test product search
python test_product_search.py

# 4. Start the application
python run.py
```

## Test Conversation Flows

### Flow 1: Complete Shopping Journey

```
User: hi
Bot: Hey! Welcome! How can I assist you today?

User: i need to shop today
Bot: To check product availability, please enter your 6-digit PIN code.

User: 500005
Bot: Great! I found 1 store near PIN code 500005.
     Nearest store: Fashion Hub - Hyderabad
     Address: Hi-Tech City, Madhapur, Hyderabad
     Distance: 18.2 km away

     What product are you looking for?

User: nike air jordan
Bot: [Shows Nike Air Jordan products with sizes and prices from database]

User: i need size 8
Bot: [Confirms size 8 availability]

User: add to cart
Bot: [Adds product to cart]
```

### Flow 2: Different PIN Codes

**PIN 500081 - Hyderabad**
- Nearest: Fashion Hub - Hyderabad (0 km - exact match)

**PIN 560095 - Bangalore**
- Nearest: Sneaker Paradise - Bangalore (0 km - exact match)

**PIN 400053 - Mumbai**
- Nearest: Urban Style - Mumbai (0 km - exact match)

**PIN 110001 - Delhi**
- Nearest: Sports Zone - Delhi (0 km - exact match)

### Flow 3: Product Search Variations

**"nike air jordan"**
- Nike Air Jordan 3 Retro (₹15,995)
- Nike Air Jordan 1 Retro High OG (₹12,995)

**"adidas yeezy"**
- Adidas Yeezy Boost 350 V2 (₹19,995)
- Adidas Ultraboost 22 (₹14,995)

**"sneakers"**
- All sneaker products (8 results)

**"jordan 3"**
- Nike Air Jordan 3 Retro

### Flow 4: Size Variations

All products have multiple size options:
- Nike Air Jordan 1 & 3: Sizes 7, 8, 9, 10, 11
- Nike Air Max 90: Sizes 7, 8, 9, 10
- Adidas products: Sizes 7, 8, 9, 10
- Other brands: Sizes 7, 8, 9 (varies)

## Expected Behavior

### ✅ Context Retention
- Bot remembers user's PIN code throughout conversation
- Bot remembers product mentions
- Bot remembers size preferences
- Bot stays in shopping flow once started

### ✅ Question Asking
- Asks for PIN code if not provided
- Asks for size if user mentions product without size
- Asks for color if multiple colors available
- Asks ONE question at a time

### ✅ Data Retrieval
- Shows REAL store names and addresses from database
- Shows REAL product names and prices from database
- Shows REAL inventory availability
- Calculates REAL distances using geospatial queries

## Troubleshooting

### Issue: Bot gives generic responses
**Solution:** Restart the application to reload changes
```bash
# Stop server (Ctrl+C)
python run.py
```

### Issue: No products found
**Check:**
1. Database is populated: `python verify_data.py`
2. Product search works: `python test_product_search.py`
3. Search uses correct keywords (brand names, product names)

### Issue: No stores found
**Check:**
1. PIN code is valid Indian PIN (6 digits)
2. Stores exist in database: `python verify_data.py`
3. Geocoding works: `python test_location.py`

### Issue: LLM errors (401 Unauthorized)
**Check .env file:**
- `LLM_PROVIDER=ollama` (for local Ollama)
- Or add valid `MISTRAL_API_KEY` (for Mistral AI)

**Restart Ollama if needed:**
```bash
ollama serve
```

## Database Summary

- **Stores:** 4 (Hyderabad, Bangalore, Mumbai, Delhi)
- **Products:** 8 (Nike, Adidas, Puma, New Balance)
- **Inventory:** 132 records (all products at all stores)
- **Stock:** 5-15 units per variant per store

## API Endpoints

- `POST /chat/message` - Send chat message
- `GET /chat/history` - Get conversation history
- `DELETE /chat/session` - Clear session

## Files Created

- `seed_database.py` - Database seeding script
- `verify_data.py` - Data verification script
- `test_location.py` - Location/geo testing
- `test_product_search.py` - Product search testing
- `DATABASE_INFO.md` - Database documentation
- `TESTING_GUIDE.md` - This file
