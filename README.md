# Your Local Shop

Your Local Shop is a **SWE30003 Software Architectures and Design** project by Group 3 at Swinburne University of Technology. The case study is a Hawthorn convenience store that wants an online presence. The unit goal is to practise the architecture lifecycle: requirements, object-oriented design, UML modelling, detailed design, implementation, and reflection.

This repository contains the Assignment 3 implementation. The Flask application exists to realise and check the team’s architecture, not as a production e-commerce product.

## Architecture Purpose

The project follows three assignment stages:

1. **Requirements specification** — domain tasks, workflows, quality attributes, and validation of the proposed system.
2. **Object-oriented design** — candidate classes, CRC cards, UML class relationships, design heuristics, design patterns, and UML sequence diagrams for runtime scenarios.
3. **Detailed design and implementation** — refine the Assignment 2 design, implement it, and critique what the original architecture got right, missed, or left ambiguous.

The implemented system supports customer shopping and staff operations so the design can be demonstrated end to end.

## Case Study Scope

The store needs software support for:

- Customer accounts and login
- Catalogue browsing
- Shopping cart management
- Checkout and mocked payment
- Invoice / receipt records
- Packaging and shipment records
- Staff catalogue updates
- Basic sales reporting

Discounts, loyalty programs, real payment gateways, and courier APIs are outside the current scope.

## Implemented System

The Assignment 3 system is a local Flask web app with customer and staff roles.

**Customer:** register, log in, browse and filter products, manage a cart, check out, and view order history, invoices, and tracking numbers.

**Staff:** manage products and stock, update order status, and view revenue, order count, and average order value.

### Customer features

- Account registration and login
- Catalogue browsing with category filters: Snacks, Drinks, Personal Care, Electronics
- Product detail page with stock count and quantity selection
- Session-based shopping cart with quantity updates and stock limits
- Checkout with delivery address and mocked credit card or online banking payment
- Order history showing items, totals, invoice details, shipment status, and tracking number

### Staff features

- Role-protected dashboard
- Product catalogue management, including price, description, and stock
- Order list with status updates
- Sales analytics: total revenue, orders received, and average order value
- Console alert when stock falls below 5 units after a checkout

## Architecture

The implementation uses Model-View-Controller with a domain layer and a repository layer. This separates presentation, request handling, business objects, and persistence.

```
Browser (Jinja2 templates + JavaScript)
        |
        v
Flask controller (app.py)
        |
        +--> Domain classes (identity, catalogue, shopping, payment, fulfilment)
        |
        +--> Repositories (users, products, orders, inventory)
        |
        v
     SQLite (shop.db)
```

| Layer | Responsibility |
|---|---|
| View | HTML templates and client-side form handling |
| Controller | Flask routes, sessions, validation, and role checks |
| Domain | Business objects such as Product, Cart, Order, Payment, Invoice, and Inventory |
| Repository | SQL access and mapping between rows and domain objects |
| Database | Persistent users, catalogue, inventory, orders, and payments |

The cart is stored in the Flask session between requests. Domain cart objects are rebuilt from that session data when a page needs totals or stock checks.

## Design Patterns

These patterns were identified in the object design and then implemented in Assignment 3.

| Pattern | Location | Purpose |
|---|---|---|
| Singleton | `domain/catalogue.py` — `Inventory` | Keep one shared inventory instance in memory |
| Observer | `Inventory` and `LowStockNotifier` in `app.py` | Notify the server console when stock drops below 5 |
| Strategy | `domain/payment.py` — credit card and online banking gateways | Swap payment processing without changing checkout flow |
| Factory Method | `domain/shopping.py` — `Order.createInvoice()`, `Order.createShipment()` | Create fulfilment records from the order |

## Design Model

Assignment 2 used responsibility-driven design. Domain responsibilities were grouped around identity, catalogue and inventory, shopping and orders, payment, and fulfilment. Runtime behaviour was verified with UML sequence diagrams for catalogue/cart, checkout, staff catalogue updates, and order fulfilment.

Assignment 3 kept the core domain model, then added the controller, view, and persistence layers that Assignment 2 had deliberately left out of the high-level object design.

## Data Model

`database_setup.py` creates these SQLite tables:

| Table | Purpose |
|---|---|
| `users` | Customer and staff accounts, including role |
| `categories` | Product categories |
| `products` | Catalogue items keyed by SKU |
| `inventory` | Stock level for each SKU |
| `orders` | Order header, status, address, invoice, and shipment fields |
| `order_items` | Line items with quantity and price snapshot |
| `payments` | Payment record for a completed order |

Seed data includes 4 categories, 6 products, and demo customer and staff accounts.

## Tech Stack

- Python 3.10+
- Flask
- SQLite
- Jinja2 templates
- HTML, CSS, and JavaScript
- Bootstrap 5

## Project Structure

```
shop_project/
├── app.py                  # Flask controller and routes
├── database_setup.py       # Schema creation and seed data
├── requirements.txt        # Python dependencies
├── run_app.cmd             # Windows launch helper
├── domain/
│   ├── identity.py         # Account, User, Customer, StaffMember
│   ├── catalogue.py        # Product, StoreCatalogue, Inventory
│   ├── shopping.py         # ShoppingCart, Order, LineItem
│   ├── payment.py          # Payment methods and gateways
│   └── fulfilment.py       # Invoice, Shipment, SalesReport
├── repositories/
│   ├── base_repo.py        # Database connection and repository base
│   ├── user_repo.py        # User persistence
│   ├── product_repo.py     # Product persistence
│   ├── inventory_repo.py   # Inventory persistence
│   └── order_repo.py       # Order persistence
├── templates/              # Jinja2 pages
└── static/style.css        # Shared styling
```

## Setup and Run

**Requirements**

- Python 3.10 or higher
- pip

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

Run this once before the first launch. If `shop_project/shop.db` already exists, skip this step.

```bash
cd shop_project
python3 database_setup.py
```

**4. Start the server**

```bash
python3 app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser.

On Windows, `shop_project/run_app.cmd` can initialise the database if needed and start the server.

## Test Credentials

| Role | Login ID | Password |
|---|---|---|
| Customer | `test` | `test` |
| Customer | `user1` | `pass1` |
| Customer | `user2` | `pass2` |
| Staff | `admin` | `admin` |

## Demo Flow

1. Register a customer, or log in with a test account.
2. Filter the catalogue, open a product, and add a quantity that does not exceed stock.
3. Update the cart, check out with a delivery address, and complete mocked payment.
4. Open order history to confirm the invoice and tracking number.
5. Log in as staff to manage products, update order status, and review sales figures.

## Limitations

- This is architecture coursework. The app runs locally and is not a public production deployment.
- Payment is mocked. No real charges are made.
- Passwords are stored as plaintext for this assignment demonstration.
- The low-stock alert is written to the server console.
- Email verification, real logistics APIs, and production authentication are outside the implemented scope.
- Assignment reports and UML source files are not included in this repository.

## Team

Group 3, SWE30003 Software Architectures and Design:

- Akshaay Dev Singh
- Adnaan Ayaz Shaikh
- Song Jun Cheng
- Shin Thant Thi Ri
