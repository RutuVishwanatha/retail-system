# 🛒 Retail Store Management System

A production-ready full-stack web application designed for comprehensive retail and procurement operations. It integrates Google Gemini AI as a staff assistant and relies on Supabase (PostgreSQL) for a scalable database backend.

## ✨ Key Features
- **Secure Authentication:** Built-in RBAC (Admin/Staff), CSRF protection, secure cookies, and password hashing (bcrypt). Full Brute Force protection setup via Flask-Limiter.
- **Inventory Management:** Track products in real-time, get low-stock UI alerts, and easily organize products via categories/SKUs.
- **Point of Sale (POS):** Fast checkout interface using a virtual cart. Instantly updates stock levels.
- **Procurement:** Manage verified vendors and track purchase orders securely.
- **AI Assistant:** An integrated 'Chatbot Panel' leveraging Google Generative AI to guide staff through the UI and answer basic store queries.

## 🛠️ Technology Stack
- **Frontend:** Vanilla JS, Semantic HTML5, Custom Built Flexbox/Grid CSS Architecture
- **Backend:** Python (Flask)
- **Database:** Supabase (PostgreSQL with Row Level Security)

## 🚀 Setup Instructions

### 1. Prerequisites
- Python 3.9+
- A [Supabase](https://supabase.com) Project (Free Tier)
- Optional: A [Google AI Studio](https://aistudio.google.com/) API Key (For the Chatbot)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Database Setup (Supabase)
1. Navigate to the SQL Editor in your Supabase Dashboard.
2. Select **New Query** and copy-paste the contents of `supabase_init.sql`.
3. Run the query. This sets up the schema and enforces Row Level Security (RLS).

### 4. Environment Variables
1. Ensure your `.env` file exists in the project root.
2. Populate the parameters:
   - `SUPABASE_URL`: Your Supabase Project URL.
   - `SUPABASE_KEY`: Use your `service_role` key here so the internal API bypasses custom RLS rules for the backend context.
   - `FLASK_SECRET_KEY`: A random robust string for session security.
   - `AI_API_KEY`: Google Generative AI key. 

### 5. Seed Initial Data
To populate the database with a functional sample dataset (Products, Users, Vendors, Stock, Sales):
```bash
python seed.py
```
> **Test Admin Login:** `admin@demo.com` | **Password:** `Admin@123`

### 6. Run the Application
Start the Flask development server:
```bash
python app.py
```
Go to: `http://localhost:5000`

---
*Built with modern architecture and design-first implementation priorities.*
