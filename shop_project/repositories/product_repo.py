from .base_repo import Repository, DatabaseConnection
from domain.catalogue import Product, ProductCategory

class ProductRepository(Repository):
    def getById(self, entity_id):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            query = """
                SELECT p.sku, p.name, p.desc, p.price, c.id as cat_id, c.name as cat_name 
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.sku = ?
            """
            db_operation.execute(query, (entity_id,))
            db_row = db_operation.fetchone()
            
            if not db_row:
                return None
            
            category_id = str(db_row['cat_id'])
            category_name = db_row['cat_name']
            category = ProductCategory(category_id, category_name)
            
            product_instance = Product(db_row['sku'], db_row['name'], db_row['desc'], db_row['price'], category)
            return product_instance

    def getAll(self):
        product_list = []
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            query = """
                SELECT p.sku, p.name, p.desc, p.price, c.id as cat_id, c.name as cat_name 
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
            """
            db_operation.execute(query)
            
            for db_row in db_operation.fetchall():
                category_id = str(db_row['cat_id'])
                category_name = db_row['cat_name']
                category = ProductCategory(category_id, category_name)
                
                product_instance = Product(db_row['sku'], db_row['name'], db_row['desc'], db_row['price'], category)
                product_list.append(product_instance)
                
        return product_list

    def save(self, entity):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            
            cat_query = "INSERT OR IGNORE INTO categories (id, name) VALUES (?, ?)"
            db_operation.execute(cat_query, (entity.category.id, entity.category.name))
            
            prod_query = """
                INSERT OR REPLACE INTO products (sku, name, desc, price, category_id)
                VALUES (?, ?, ?, ?, ?)
            """
            prod_values = (entity.sku, entity.name, entity.desc, entity.price, entity.category.id)
            db_operation.execute(prod_query, prod_values)
            
            if db_operation.rowcount > 0:
                return True
            else:
                return False

    def delete(self, entity_id):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("DELETE FROM inventory WHERE sku = ?", (entity_id,))
            db_operation.execute("DELETE FROM products WHERE sku = ?", (entity_id,))

            if db_operation.rowcount > 0:
                return True
            else:
                return False
