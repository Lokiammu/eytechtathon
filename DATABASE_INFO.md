# Database Information

## Database Status: ✅ POPULATED

Your MongoDB database has been successfully populated with realistic e-commerce data.

## What's in the Database

### 🏪 Stores (4 locations)
1. **Fashion Hub - Hyderabad** (PIN: 500081)
2. **Sneaker Paradise - Bangalore** (PIN: 560095)
3. **Urban Style - Mumbai** (PIN: 400053)
4. **Sports Zone - Delhi** (PIN: 110001)

### 👟 Products (8 items)

#### Nike Products
1. **Nike Air Jordan 1 Retro High OG** - ₹12,995
   - Sizes: 7, 8, 9, 10, 11
   - Color: Chicago Red/White/Black

2. **Nike Air Jordan 3 Retro** - ₹15,995
   - Sizes: 7, 8, 9, 10, 11
   - Color: White Cement

3. **Nike Air Max 90** - ₹8,995
   - Sizes: 7, 8, 9, 10
   - Color: White/Grey/Red

4. **Nike Dunk Low** - ₹7,995
   - Sizes: 7, 8, 9, 10
   - Color: Black/White Panda

#### Adidas Products
5. **Adidas Yeezy Boost 350 V2** - ₹19,995
   - Sizes: 7, 8, 9, 10
   - Color: Zebra

6. **Adidas Ultraboost 22** - ₹14,995
   - Sizes: 7, 8, 9, 10
   - Color: Core Black

#### Other Brands
7. **Puma RS-X³** - ₹7,495
   - Sizes: 7, 8, 9
   - Color: White/Black/Red

8. **New Balance 574** - ₹6,995
   - Sizes: 7, 8, 9, 10
   - Color: Grey/Navy

### 📦 Inventory
- **132 inventory records** across all stores
- Each product variant has 5-15 units in stock per store
- All stores carry all products

## Testing the Chatbot

Now you can test realistic conversations:

### Example 1: Shopping for Nike Air Jordans
```
User: hi
Bot: Hey! Welcome! How can I assist you today?

User: i need to shop today
Bot: To check product availability, please enter your PIN code. For example: 500033

User: 500081
Bot: Great! You're near Fashion Hub - Hyderabad. What are you looking for?

User: nike air jordan
Bot: [Shows Nike Air Jordan 1 and Air Jordan 3 with sizes and prices]

User: i need size 8
Bot: [Confirms size 8 availability and asks if they want to add to cart]
```

### Example 2: Browsing by Location
```
User: 560095
Bot: Found Sneaker Paradise - Bangalore near you. What can I help you find?

User: adidas yeezy
Bot: [Shows Adidas Yeezy Boost 350 V2 available at the store]
```

## Useful Commands

### Reseed the database (if needed)
```bash
python seed_database.py
```

### Verify database data
```bash
python verify_data.py
```

### Start the application
```bash
python run.py
```

Then open: http://127.0.0.1:8000

## Database Collections

- **stores** - Physical store locations with geospatial data
- **products** - Product catalog with variants (size, color)
- **inventory** - Store-specific stock levels
- **sessions** - User chat sessions (created automatically)
- **orders** - Order history (created when users checkout)
- **users** - User profiles (created when users register)

## Notes

- All prices are in Indian Rupees (₹)
- Store locations use real coordinates for geospatial queries
- Text search is enabled on product names, brands, and tags
- Inventory is distributed across all stores with varying quantities
