from .base_repo import Repository, DatabaseConnection
from domain.identity import Customer, StaffMember, Account

class UserRepository(Repository):
    def getById(self, entity_id):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("SELECT * FROM users WHERE id = ?", (entity_id,))
            db_row = db_operation.fetchone()
            
            if not db_row:
                return None
                
            account = Account(db_row['login_id'], db_row['password_hash'])
            role = db_row['role']
            
            if role == 'Customer':
                return Customer(db_row['id'], db_row['name'], db_row['email'], db_row['phone'], account)
            else:
                if role == 'StaffMember':
                    return StaffMember(db_row['id'], db_row['name'], db_row['email'], db_row['phone'], account, "")
                    
            return None

    def getAll(self):
        user_list = []
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("SELECT * FROM users")
            
            for db_row in db_operation.fetchall():
                account = Account(db_row['login_id'], db_row['password_hash'])
                role = db_row['role']
                
                if role == 'Customer':
                    customer_user = Customer(db_row['id'], db_row['name'], db_row['email'], db_row['phone'], account)
                    user_list.append(customer_user)
                else:
                    if role == 'StaffMember':
                        staff_user = StaffMember(db_row['id'], db_row['name'], db_row['email'], db_row['phone'], account, "")
                        user_list.append(staff_user)
                        
        return user_list

    def save(self, entity):
        role_label = entity.get_role_string()
            
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            query = """
                INSERT OR REPLACE INTO users (id, name, email, phone, role, login_id, password_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            values = (entity.id, entity.name, entity.email, entity.phone, role_label, entity.account.login_id, entity.account.password_hash)
            db_operation.execute(query, values)
            
            if db_operation.rowcount > 0:
                return True
            else:
                return False

    def delete(self, entity_id):
        with DatabaseConnection() as db_connection:
            db_operation = db_connection.cursor()
            db_operation.execute("DELETE FROM users WHERE id = ?", (entity_id,))
            
            if db_operation.rowcount > 0:
                return True
            else:
                return False
