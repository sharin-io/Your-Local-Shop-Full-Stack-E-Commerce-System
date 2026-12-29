import sys
import os
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, session, jsonify, redirect

from repositories.user_repo import UserRepository
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository
from domain.catalogue import Inventory, Product, ProductCategory, StoreCatalogue, InventoryObserver
from domain.identity import Customer, Account, Address
from domain.shopping import OrderStatus, ShoppingCart, Order, OrderItem
from domain.payment import CreditCardMethod, OnlineBankingMethod, CreditCardGateway, OnlineBankingGateway, Payment
from domain.fulfilment import SalesReport

app = Flask(__name__)
app.secret_key = "why_are_you_looking_at_this"

user_repo = UserRepository()
product_repo = ProductRepository()
order_repo = OrderRepository()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/view/cart')
def view_cart():
    active_user_id = session.get('user_id')
    if not active_user_id:
        return render_template('login.html', error="Please log in to view your cart.")

    cart_raw = session.get('cart', {})
    if isinstance(cart_raw, list):
        cart_data = {item['sku']: item.get('quantity', 1) for item in cart_raw}
    else:
        cart_data = cart_raw

    shopping_cart = ShoppingCart(active_user_id)
    inventory = Inventory.getInstance()
    stock_levels = {}

    for sku, quantity in list(cart_data.items()):
        product = product_repo.getById(sku)

        if product:
            max_stock = inventory.getStockLevel(sku)

            # Safety cap in case the session already has too many items
            quantity = min(int(quantity), max_stock)
            cart_data[sku] = quantity

            shopping_cart.addItem(product, quantity)
            stock_levels[sku] = max_stock

    session['cart'] = cart_data
    session.modified = True

    return render_template(
        'cart.html',
        cart=shopping_cart,
        stock_levels=stock_levels
    )

@app.route('/api/cart/add', methods=['POST'])
def api_cart_add():
    if 'user_id' not in session:
        return redirect('/view/login')

    sku = request.form.get('sku')
    try:
        qty = int(request.form.get('quantity', 1))
        if qty < 1:
            qty = 1
    except (ValueError, TypeError):
        qty = 1

    inventory = Inventory.getInstance()
    cart = session.get('cart', {})
    if isinstance(cart, list):
        cart = {item['sku']: item.get('quantity', 1) for item in cart}

    new_total_qty = cart.get(sku, 0) + qty
    if not inventory.validateStock(sku, new_total_qty):
        return jsonify({"success": False, "message": "Requested quantity exceeds available stock."}), 400

    cart[sku] = new_total_qty
    session['cart'] = cart
    session.modified = True

    return redirect('/view/cart')

@app.route('/api/cart/update', methods=['POST'])
def api_cart_update():
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "Please log in."}), 401
        
    sku = request.form.get('sku')
    action = request.form.get('action') 
    
    cart = session.get('cart', {})
    if isinstance(cart, list):
        cart = {item['sku']: item.get('quantity', 1) for item in cart}

    inventory = Inventory.getInstance()

    if action == 'remove':
        cart.pop(sku, None)

    elif sku in cart:
        if action == 'increase':
            max_stock = inventory.getStockLevel(sku)

            if cart[sku] < max_stock:
                cart[sku] += 1
            else:
                cart[sku] = max_stock

        elif action == 'decrease':
            cart[sku] -= 1

            if cart[sku] <= 0:
                del cart[sku]
            
    session['cart'] = cart
    session.modified = True
    
    return jsonify({"success": True})

@app.route('/view/catalogue')
def view_catalogue():
    active_user = session.get('user_id')
    if active_user is None:
        return render_template('login.html')
        
    category_filter = request.args.get('category')
    all_products = product_repo.getAll()

    catalogue = StoreCatalogue()
    catalogue.products = all_products

    if category_filter:
        products_to_show = catalogue.filterByCategory(category_filter)
    else:
        products_to_show = catalogue.products
        
    return render_template('catalogue.html', products=products_to_show)

@app.route('/view/product/<sku>')
def view_product(sku):
    active_user = session.get('user_id')
    if active_user is None:
        return render_template('login.html')
        
    product_data = product_repo.getById(sku)
    
    if not product_data:
        return "<h1>Product Not Found</h1>", 404
        
    inventory = Inventory.getInstance()
    is_in_stock = inventory.validateStock(sku, 1)
    exact_stock_count = inventory.getStockLevel(sku)
    
    return render_template('product_detail.html', product=product_data, in_stock=is_in_stock, stock_count=exact_stock_count)

@app.route('/view/login')
def view_login():
    return render_template('login.html')

@app.route('/view/register')
def view_register():
    return render_template('register.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    login_request = request.get_json()
    if login_request is None:
        return jsonify({"success": False, "message": "Invalid request."}), 400
    username_input = login_request.get('username')
    password_input = login_request.get('password')
    
    all_users = user_repo.getAll()
    for current_user in all_users:
        if current_user.account.login_id == username_input:
            if current_user.account.verifyPassword(password_input):
                session['user_id'] = current_user.id
                session['role'] = current_user.get_role_string()
                return jsonify({"success": True})
                
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/api/register', methods=['POST'])
def api_register():
    register_request = request.get_json()
    if register_request is None:
        return jsonify({"success": False, "message": "Invalid request."}), 400

    name_input = register_request.get('name', '').strip()
    email_input = register_request.get('email', '').strip()
    phone_input = register_request.get('phone', '').strip()
    username_input = register_request.get('username', '').strip()
    password_input = register_request.get('password', '').strip()

    if not all([name_input, email_input, phone_input, username_input, password_input]):
        return jsonify({"success": False, "message": "All fields are required."}), 400

    for existing_user in user_repo.getAll():
        if existing_user.account.login_id == username_input:
            return jsonify({"success": False, "message": "Login ID already taken."}), 400

    new_account = Account(username_input, password_input)
    new_customer_id = str(uuid.uuid4())
    new_customer = Customer(new_customer_id, name_input, email_input, phone_input, new_account)

    save_result = user_repo.save(new_customer)

    if save_result:
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "message": "Failed to save user."}), 500

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.pop('user_id', None)
    session.pop('role', None)
    session.pop('cart', None)
    return jsonify({"success": True})

@app.route('/view/staff')
def view_staff():
    if session.get('role') != 'StaffMember':
        return "Unauthorized Administrative Access", 403
        
    all_products = product_repo.getAll()
    all_orders = order_repo.getAll()
    inventory = Inventory.getInstance()
    sales_report = SalesReport("SR1", "All Time", "All Time")
    sales_report.generate(all_orders)
    
    total_orders = len(all_orders)
    avg_order_value = 0.0
    if total_orders > 0:
        avg_order_value = sales_report.total_revenue / total_orders
        
    return render_template(
        'staff_dashboard.html', 
        products=all_products, 
        orders=all_orders,
        revenue=sales_report.total_revenue,
        total_orders=total_orders,
        avg_order_value=avg_order_value,
        inventory=inventory
    )

@app.route('/api/staff/add_product', methods=['POST'])
def api_staff_add_product():
    if session.get('role') != 'StaffMember':
        return "Unauthorized Administrative Access", 403
        
    request_data = request.get_json()
    if request_data is None:
        return jsonify({"success": False, "message": "Invalid request."}), 400

    cat_id = request_data.get('category_id')
    cat_name = request_data.get('category_name')
    new_category = ProductCategory(cat_id, cat_name)

    sku = request_data.get('sku')
    name = request_data.get('name')
    desc = request_data.get('desc')

    try:
        price = float(request_data.get('price', 0))
        initial_stock = int(request_data.get('initial_stock', 0))
    except (ValueError, TypeError):
        return jsonify({"success": False, "message": "Price and stock must be valid numbers."}), 400

    new_product = Product(sku, name, desc, price, new_category)
    product_repo.save(new_product)

    inventory = Inventory.getInstance()
    inventory.setStockLevel(sku, initial_stock)

    return jsonify({"success": True})

@app.route('/api/staff/update_product', methods=['POST'])
def api_staff_update_product():
    if session.get('role') != 'StaffMember':
        return "Unauthorized Administrative Access", 403
        
    request_data = request.get_json()
    if request_data is None:
        return jsonify({"success": False, "message": "Invalid request."}), 400

    sku = request_data.get('sku')
    new_desc = request_data.get('desc')
    new_stock = request_data.get('stock')

    try:
        new_price = float(request_data.get('price', 0))
    except (ValueError, TypeError):
        return jsonify({"success": False, "message": "Price must be a valid number."}), 400

    target_product = product_repo.getById(sku)
    if target_product:
        target_product.updatePrice(new_price)
        target_product.desc = new_desc
        product_repo.save(target_product)
        if new_stock is not None:
            inventory = Inventory.getInstance()
            inventory.setStockLevel(sku, new_stock)
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "message": "Product not found."}), 404

@app.route('/api/staff/delete_product', methods=['POST'])
def api_staff_delete_product():
    if session.get('role') != 'StaffMember':
        return "Unauthorized Administrative Access", 403
        
    request_data = request.get_json()
    sku = request_data.get('sku')
    
    delete_success = product_repo.delete(sku)
    if delete_success:
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "message": "Failed to delete"}), 500

@app.route('/api/staff/update_order', methods=['POST'])
def api_staff_update_order():
    if session.get('role') != 'StaffMember':
        return "Unauthorized Administrative Access", 403
        
    request_data = request.get_json()
    if request_data is None:
        return jsonify({"success": False, "message": "Invalid request."}), 400

    order_id = request_data.get('order_id')
    new_status_str = request_data.get('status')
    
    target_order = order_repo.getById(order_id)
    if target_order:
        try:
            new_status_enum = OrderStatus[new_status_str]
            target_order.status = new_status_enum
            order_repo.save(target_order)
            return jsonify({"success": True})
        except KeyError:
            return jsonify({"success": False, "message": "Invalid status"}), 400
    else:
        return jsonify({"success": False, "message": "Order not found"}), 404

class LowStockNotifier(InventoryObserver):
    def onLowStock(self, sku, qty):
        print(f"[LOW STOCK ALERT] Observer notification: Product {sku} is low in stock ({qty} units remaining).")

Inventory.getInstance().attach(LowStockNotifier())

@app.route('/view/checkout')
def view_checkout():
    active_user = session.get('user_id')
    if active_user is None:
        return render_template('login.html')
    return render_template('checkout.html')

@app.route('/view/orders')
def view_orders():
    active_user = session.get('user_id')
    if active_user is None:
        return render_template('login.html')
    return render_template('orders.html')

@app.route('/api/cart')
def api_cart():
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
    cart_raw = session.get('cart', {})
    if isinstance(cart_raw, list):
        cart_items = cart_raw
    else:
        cart_items = [{"sku": k, "quantity": v} for k, v in cart_raw.items()]
        
    items_data = []
    total = 0.0
    for item in cart_items:
        sku = item.get('sku')
        qty = item.get('quantity', 0)
        prod = product_repo.getById(sku)
        if prod:
            subtotal = prod.price * qty
            total += subtotal
            items_data.append({
                "sku": sku,
                "name": prod.name,
                "price": prod.price,
                "quantity": qty,
                "subtotal": subtotal
            })
    return jsonify({"success": True, "items": items_data, "total": total})

@app.route('/api/checkout', methods=['POST'])
def api_checkout():
    active_user_id = session.get('user_id')
    if active_user_id is None:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    customer = user_repo.getById(active_user_id)
    if not customer:
        return jsonify({"success": False, "message": "Customer not found."}), 404
        
    data = request.get_json()
    address_data = data.get('address')
    payment_data = data.get('payment_method')
    
    if not address_data or not payment_data:
        return jsonify({"success": False, "message": "Missing delivery address or payment details."}), 400

    required_address_fields = ['street', 'city', 'state', 'postcode']
    if not all(address_data.get(f, '').strip() for f in required_address_fields):
        return jsonify({"success": False, "message": "All address fields are required."}), 400
        
    cart_raw = session.get('cart', {})
    if isinstance(cart_raw, list):
        cart_items = cart_raw
    else:
        cart_items = [{"sku": k, "quantity": v} for k, v in cart_raw.items()]
        
    if not cart_items:
        cart_items = data.get('cart_items', [])
        
    if not cart_items:
        return jsonify({"success": False, "message": "Your cart is empty."}), 400
        
    inventory = Inventory.getInstance()
    order_items = []
    
    for item in cart_items:
        sku = item.get('sku')
        qty = int(item.get('quantity', 0))
        
        if not inventory.validateStock(sku, qty):
            return jsonify({"success": False, "message": f"Product {sku} has insufficient stock."}), 400
            
        product = product_repo.getById(sku)
        if not product:
            return jsonify({"success": False, "message": f"Product {sku} not found."}), 404
            
        order_items.append(OrderItem(product, qty, product.price))
        
    address = Address(
        street=address_data.get('street'),
        city=address_data.get('city'),
        state=address_data.get('state'),
        zip_code=address_data.get('postcode')
    )
    
    order_id = str(uuid.uuid4())
    order = Order(order_id, OrderStatus.PENDING, order_items, address)
    order.customer = customer
    
    payment_type = payment_data.get('type')
    
    if payment_type == 'CreditCard':
        method = CreditCardMethod(
            provider_name=payment_data.get('provider'),
            card_number=payment_data.get('card_number'),
            expiry_date=payment_data.get('expiry')
        )
        gateway = CreditCardGateway()
    elif payment_type == 'OnlineBanking':
        method = OnlineBankingMethod(
            provider_name=payment_data.get('provider'),
            bank_name=payment_data.get('bank_name'),
            account_number=payment_data.get('account_number')
        )
        gateway = OnlineBankingGateway()
    else:
        return jsonify({"success": False, "message": "Unsupported payment type."}), 400
        
    if not method.validate():
        return jsonify({"success": False, "message": "Payment method validation failed."}), 400
        
    payment = Payment(str(uuid.uuid4()), order.calculateTotal(), method)
    payment_result = payment.processPayment(gateway)
    
    if not payment_result.get('success'):
        order.cancelOrder()
        return jsonify({"success": False, "message": payment_result.get('message', 'Payment failed.')}), 400
        
    order.confirmOrder()
    order.payment = payment
    
    for item in order.items:
        inventory.deductStock(item.product.sku, item.quantity)
        
    order.createInvoice()
    order.createShipment()
    
    save_result = order_repo.save(order)
    if not save_result:
        return jsonify({"success": False, "message": "Failed to save order record."}), 500
        
    if 'cart' in session:
        session.pop('cart')
        
    return jsonify({
        "success": True,
        "order_id": order.id,
        "invoice_id": order.invoice.id,
        "tracking_number": order.shipment.tracking_number,
        "transaction_ref": payment_result.get("transaction_ref")
    })

@app.route('/api/orders')
def api_orders():
    active_user = session.get('user_id')
    if active_user is None:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    all_orders = order_repo.getAll()
    user_orders = []
    for order in all_orders:
        if order.customer and order.customer.id == active_user:
            items_data = []
            for item in order.items:
                items_data.append({
                    "sku": item.product.sku,
                    "product_name": item.product.name,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price_snapshot,
                    "subtotal": item.getSubtotal()
                })
                
            user_orders.append({
                "id": order.id,
                "status": order.status.value if hasattr(order.status, 'value') else str(order.status),
                "total": order.calculateTotal(),
                "delivery_address": order.delivery_address.getFullAddress() if hasattr(order.delivery_address, 'getFullAddress') else str(order.delivery_address),
                "items": items_data,
                "invoice_id": order.invoice.id if order.invoice else None,
                "invoice_issued": order.invoice.issued_at if order.invoice else None,
                "shipment_status": order.shipment.status if order.shipment else None,
                "tracking_number": order.shipment.tracking_number if order.shipment else None
            })
            
    user_orders.reverse()
    return jsonify({"success": True, "orders": user_orders})

if __name__ == '__main__':
    app.run(debug=True)
