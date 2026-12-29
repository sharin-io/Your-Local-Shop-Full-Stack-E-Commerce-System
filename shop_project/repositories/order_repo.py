from .base_repo import Repository, DatabaseConnection
from domain.shopping import Order, OrderStatus, OrderItem
from domain.identity import Address
from domain.catalogue import Product, ProductCategory

class OrderRepository(Repository):
    def getById(self, entity_id):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("SELECT * FROM orders WHERE id = ?", (entity_id,))
            order_db_row = db_operation.fetchone()
            
            if not order_db_row:
                return None
                
            status_value = order_db_row['status']
            status = OrderStatus(status_value)
            
            raw_address = order_db_row['delivery_address']
            if raw_address:
                address_parts = raw_address.split(', ')
            else:
                address_parts = []
                
            if len(address_parts) >= 3:
                street = address_parts[0]
                city = address_parts[1]
                state = address_parts[2]
                address = Address(street, city, state, "0000")
            else:
                address = Address("Unknown", "Unknown", "Unknown", "0000")
                
            items_query = """
                SELECT oi.sku, oi.quantity, oi.unit_price_snapshot, 
                       p.name, p.desc, p.price, p.category_id,
                       c.name as cat_name
                FROM order_items oi
                LEFT JOIN products p ON oi.sku = p.sku
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE oi.order_id = ?
            """
            db_operation.execute(items_query, (entity_id,))
            
            order_items_list = []
            for item_db_row in db_operation.fetchall():
                cat_id = str(item_db_row['category_id'])
                cat_name = item_db_row['cat_name']
                if not cat_name:
                    cat_name = "Unknown"
                category = ProductCategory(cat_id, cat_name)
                
                prod_sku = item_db_row['sku']
                prod_name = item_db_row['name']
                if not prod_name:
                    prod_name = "Unknown"
                    
                prod_desc = item_db_row['desc']
                if not prod_desc:
                    prod_desc = ""
                    
                prod_price = item_db_row['price']
                if not prod_price:
                    prod_price = item_db_row['unit_price_snapshot']
                    
                product = Product(prod_sku, prod_name, prod_desc, prod_price, category)
                
                quantity = item_db_row['quantity']
                snapshot_price = item_db_row['unit_price_snapshot']
                order_item = OrderItem(product, quantity, snapshot_price)
                order_items_list.append(order_item)
                
            order_instance = Order(order_db_row['id'], status, order_items_list, address)
            
            # Load Invoice & Shipment details safely if present
            keys = order_db_row.keys()
            
            invoice_id = order_db_row['invoice_id'] if 'invoice_id' in keys else None
            if invoice_id:
                from domain.fulfilment import Invoice
                invoice_issued = order_db_row['invoice_issued'] if 'invoice_issued' in keys else None
                order_instance.invoice = Invoice(invoice_id, order_instance.calculateTotal(), invoice_issued)
                
            tracking_number = order_db_row['tracking_number'] if 'tracking_number' in keys else None
            if tracking_number:
                from domain.fulfilment import Shipment
                shipment = Shipment(f"SHP-{order_instance.id}", tracking_number, raw_address)
                shipment.status = order_db_row['shipment_status'] if 'shipment_status' in keys else "Pending"
                order_instance.shipment = shipment
                
            customer_id = order_db_row['customer_id']
            if customer_id and customer_id != "UNKNOWN":
                from domain.identity import Customer, Account
                order_instance.customer = Customer(customer_id, "", "", "", Account("", ""))
                
            return order_instance

    def getAll(self):
        all_orders_list = []
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("SELECT id FROM orders")
            
            for db_row in db_operation.fetchall():
                order_id = db_row['id']
                retrieved_order = self.getById(order_id)
                if retrieved_order:
                    all_orders_list.append(retrieved_order)
                    
        return all_orders_list

    def save(self, entity):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            
            address_str = ""
            if entity.delivery_address:
                address_str = entity.delivery_address.getFullAddress()
                
            if hasattr(entity, 'customer'):
                if entity.customer:
                    customer_id = entity.customer.id
                else:
                    customer_id = "UNKNOWN"
            else:
                customer_id = "UNKNOWN"
                
            order_query = """
                INSERT OR REPLACE INTO orders (id, customer_id, status, total, delivery_address, invoice_id, invoice_issued, tracking_number, shipment_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            total_value = entity.calculateTotal()
            status_value = entity.status.value if hasattr(entity.status, 'value') else str(entity.status)
            invoice_id = entity.invoice.id if entity.invoice else None
            invoice_issued = entity.invoice.issued_at if entity.invoice else None
            tracking_number = entity.shipment.tracking_number if entity.shipment else None
            shipment_status = entity.shipment.status if entity.shipment else None
            
            db_operation.execute(order_query, (
                entity.id, customer_id, status_value, total_value, address_str,
                invoice_id, invoice_issued, tracking_number, shipment_status
            ))
            
            db_operation.execute("DELETE FROM order_items WHERE order_id = ?", (entity.id,))
            
            for item in entity.items:
                item_query = """
                    INSERT INTO order_items (order_id, sku, quantity, unit_price_snapshot)
                    VALUES (?, ?, ?, ?)
                """
                item_values = (entity.id, item.product.sku, item.quantity, item.unit_price_snapshot)
                db_operation.execute(item_query, item_values)
                
            if hasattr(entity, 'payment'):
                if entity.payment:
                    payment_query = """
                        INSERT OR REPLACE INTO payments (id, order_id, amount, provider_name)
                        VALUES (?, ?, ?, ?)
                    """
                    payment_values = (entity.payment.id, entity.id, entity.payment.amount, entity.payment.method.provider_name)
                    db_operation.execute(payment_query, payment_values)
                    
            return True

    def delete(self, entity_id):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("DELETE FROM payments WHERE order_id = ?", (entity_id,))
            db_operation.execute("DELETE FROM order_items WHERE order_id = ?", (entity_id,))
            db_operation.execute("DELETE FROM orders WHERE id = ?", (entity_id,))
            
            if db_operation.rowcount > 0:
                return True
            else:
                return False
