🚀 SaaS Platform (FastAPI + React)

📌 Overview

This is a full-stack SaaS platform that allows users to access free and premium content with subscription-based access.

It includes authentication, content management, Stripe payments, comments, and admin features.

---

🛠 Tech Stack

Backend

- FastAPI
- SQLAlchemy
- SQLite / PostgreSQL
- Stripe API

Frontend

- React.js
- Tailwind CSS
- Axios

---

✨ Features

- User Registration & Login (JWT Authentication)
- Role-based Access (User / Admin)
- Content Creation & Management
- Premium Content Lock System
- Stripe Subscription Integration
- Comments System
- Admin Dashboard
- Protected Routes

---

📁 Project Structure

saas-platform/
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── models/
│   │   ├── core/
│   │   ├── db/
│   │   └── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── api/
│   │   ├── App.js
│   │   └── index.js
│
└── README.md

---

⚙️ Setup Instructions

🔹 Backend Setup

cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 9000

---

🔹 Frontend Setup

cd frontend
npm install
npm start

---

🔐 Environment Variables

Create a ".env" file in backend:

STRIPE_SECRET_KEY=your_stripe_secret_key
STRIPE_WEBHOOK_SECRET=your_webhook_secret

---

📘 API Documentation

Swagger UI available at:

http://localhost:9000/docs

---

💳 Subscription Flow

1. User logs in
2. Views content
3. Premium content is locked 🔒
4. Clicks "Subscribe"
5. Redirected to Stripe Checkout
6. On success → redirected to frontend
7. Subscription activated and content unlocked

---

🗄 Database Schema

Users

- id (Primary Key)
- email
- password
- role

Content

- id (Primary Key)
- title
- description
- content (URL)
- is_premium
- creator_id (Foreign Key)

Comments

- id (Primary Key)
- content_id (Foreign Key)
- user_id (Foreign Key)
- text

Subscriptions

- id (Primary Key)
- user_id (Foreign Key)
- creator_id (Foreign Key)
- status
- start_date
- expiry_date

---

🔗 API Endpoints (Summary)

Auth

- POST "/auth/register"
- POST "/auth/login"

Content

- GET "/content"
- POST "/content"
- PUT "/content/{id}"
- DELETE "/content/{id}"

Comments

- GET "/content/{id}/comments"
- POST "/content/{id}/comments"

Subscriptions

- POST "/subscriptions/create-checkout-session"
- GET "/subscriptions/status"

---

👨‍💻 Author

Vasanth Reddy

---

✅ Status

Project is fully functional with:

- Authentication
- Subscription payments
- Content locking/unlocking
- Comments system
- Admin features