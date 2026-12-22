# 💰 Personal Expense & Budget Tracker

A full-stack, multi-user personal finance management web application built with **Python (Flask)**, **PostgreSQL/SQLite**, **Chart.js**, and **Bootstrap 5**. It enables users to securely track daily income and expenses, visualize spending habits, and export financial reports, while providing an Admin Dashboard to monitor platform usage.

🚀 **Live Demo:** [View Live Application](https://onrender.com)

---

## ✨ Key Features

### 👤 User Features
* **Secure Authentication:** User registration (Signup) and login with hashed passwords (`Werkzeug Security`).
* **Private Data Isolation:** Each user can only view, add, and manage their own personal transactions.
* **Real-Time Balance Calculation:** Automatically calculates Total Income, Total Expense, and Remaining Balance.
* **Visual Analytics:** Interactive Doughnut Chart powered by **Chart.js** showing category-wise expense distribution.
* **Excel / CSV Export:** One-click download of complete transaction history in `.csv` format.

### 🛡️ Admin Features
* **Admin Control Dashboard:** Dedicated `/admin` panel to monitor total registered users and platform-wide transaction counts.
* **User Activity Insights:** View per-user transaction counts, total income, and expense summaries without compromising private notes.
* **User Management:** Ability to remove inactive or spam user accounts along with their associated records.

---

## 🛠️ Tech Stack

* **Backend:** Python 3, Flask, Gunicorn
* **Database:** PostgreSQL (Neon Cloud) for Production, SQLite for Local Development
* **Frontend:** HTML5, CSS3, Bootstrap 5, Chart.js
* **Deployment:** GitHub, Render, UptimeRobot (24/7 Uptime)

---

## 📂 Project Structure

```text
ExpenseTracker/
├── app.py                  # Main Flask application & database logic
├── requirements.txt        # Python dependencies
├── Procfile                # Gunicorn server configuration for Render
├── static/
│   ├── bootstrap.min.css   # Bootstrap 5 styling
│   └── chart.umd.min.js    # Chart.js library
└── templates/
    ├── index.html          # User dashboard & transaction history
    ├── login.html          # User & Admin login page
    ├── register.html       # New user registration page
    └── admin.html          # Admin analytics & user control panel
```

---

## ⚙️ Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd expense-tracker
   ```

2. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application locally:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser. *(A local `expenses.db` SQLite database will be created automatically.)*

---

## 🌐 Environment Variables (For Cloud Deployment)

To deploy on **Render** with **Neon PostgreSQL**, configure the following environment variables:

| Variable | Description |
| :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection string from Neon |
| `SECRET_KEY` | Secret key for Flask session security |
| `ADMIN_PASS` | Password for the `admin` account |

---

## 👨‍💻 Author

**Mohit**  
*Online BCA Student (2025 – 2028) | Python & Full-Stack Web Developer*  
* 🌐 **Portfolio:** [Mohit.dev]((https://my-portfolio-0yff.onrender.com/))
