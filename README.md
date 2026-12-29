# Your Local Shop — SWE30003 Assignment 3

Online convenience store system built with Flask and SQLite, implementing MVC architecture with four design patterns: Singleton, Observer, Strategy, and Factory Method.

---

## Group 3 — Members

| Name | Student ID |
|---|---|
| Akshaay Dev Singh | 105245903 |
| Adnaan Ayaz Shaikh | 105017102 |
| Song Jun Cheng | 105315725 |
| Shin Thant Thi Ri | 104842811 |

---

## Requirements

- Python 3.10 or higher
- pip


## Setup and Run

**1. Create and activate a virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows
```

**2. Install dependencies**

```bash
pip install -r shop_project/requirements.txt
```

**3. Initialise the database**

Run this once before the first launch. If `shop.db` already exists, skip this step.

```bash
cd shop_project
python3 database_setup.py
```

**4. Start the server**

```bash
python3 app.py
```

Then open `http://127.0.0.1:5000` in your browser.

> **Windows shortcut:** double-click `shop_project/run_app.cmd` — it initialises the database automatically if needed and starts the server.


## Test Credentials

| Role     | Login ID | Password |
|----------|----------|----------|
| Customer | `test`   | `test`   |
| Customer | `user1`  | `pass1`  |
| Customer | `user2`  | `pass2`  |
| Staff    | `admin`  | `admin`  |


## Project Structure

```
shop_project/
├── app.py                  # Flask controller — all routes
├── database_setup.py       # Schema creation and seed data
├── requirements.txt        # Python dependencies
├── domain/
│   ├── identity.py         # Account, User, Customer, StaffMember
│   ├── catalogue.py        # Product, StoreCatalogue, Inventory (Singleton + Observer)
│   ├── shopping.py         # ShoppingCart, Order, LineItem (Factory Method)
│   ├── payment.py          # PaymentMethod, PaymentGateway (Strategy)
│   └── fulfilment.py       # Invoice, Shipment, SalesReport
├── repositories/
│   ├── base_repo.py        # DatabaseConnection, Repository (abstract)
│   ├── user_repo.py        # UserRepository
│   ├── product_repo.py     # ProductRepository
│   └── order_repo.py       # OrderRepository
└── templates/              # Jinja2 HTML templates
```

## Design Patterns

| Pattern        | Location                          | Purpose                                      |
|----------------|-----------------------------------|----------------------------------------------|
| Singleton      | `catalogue.py` — `Inventory`      | Single shared inventory instance             |
| Observer       | `catalogue.py` — `LowStockNotifier` in `app.py` | Console alert when stock drops below 5 |
| Strategy       | `payment.py` — `CreditCardGateway`, `OnlineBankingGateway` | Swappable payment processing |
| Factory Method | `shopping.py` — `Order.createInvoice()`, `Order.createShipment()` | Deferred fulfilment object creation |


## Notes

- Passwords are stored as plaintext in the database for this assignment demonstration.
- Payment processing is mocked — no real charges are made.
- The low-stock alert fires to the server console when stock falls below 5 units after a checkout.
