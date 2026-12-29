from .base_repo import Repository, DatabaseConnection

class InventoryRepository(Repository):
    def getById(self, sku):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("SELECT stock_level FROM inventory WHERE sku = ?", (sku,))
            db_row = db_operation.fetchone()
            if db_row:
                return db_row['stock_level']
            return 0

    def getAll(self):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("SELECT sku, stock_level FROM inventory")
            return {row['sku']: row['stock_level'] for row in db_operation.fetchall()}

    def save(self, entity):
        sku = entity.get('sku')
        qty = entity.get('stock_level')
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("INSERT OR REPLACE INTO inventory (sku, stock_level) VALUES (?, ?)", (sku, qty))
            return db_operation.rowcount > 0

    def delete(self, sku):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("DELETE FROM inventory WHERE sku = ?", (sku,))
            return db_operation.rowcount > 0

    def deductStock(self, sku, qty):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("UPDATE inventory SET stock_level = stock_level - ? WHERE sku = ?", (qty, sku))
            return db_operation.rowcount > 0
