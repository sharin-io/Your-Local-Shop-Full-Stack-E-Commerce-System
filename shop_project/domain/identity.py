from abc import ABC, abstractmethod

class Account:
    def __init__(self, login_id, password_hash):
        self.login_id = login_id
        self.password_hash = password_hash

    def verifyPassword(self, input_val):
        return self.password_hash == input_val

class Address:
    def __init__(self, street, city, state, zip_code):
        self.street = street
        self.city = city
        self.state = state
        self.zip_code = zip_code

    def getFullAddress(self):
        return self.street + ", " + self.city + ", " + self.state + " " + self.zip_code

class User(ABC):
    def __init__(self, id, name, email, phone, account):
        self.id = id
        self.name = name
        self.email = email
        self.phone = phone
        self.account = account

    @abstractmethod
    def get_role_string(self) -> str:
        pass

class Customer(User):
    def __init__(self, id, name, email, phone, account):
        super().__init__(id, name, email, phone, account)
        self.shopping_cart = None
        self.addresses = []
        self.saved_payments = []

    def get_role_string(self):
        return "Customer"

class StaffMember(User):
    def __init__(self, id, name, email, phone, account, department):
        super().__init__(id, name, email, phone, account)
        self.department = department

    def get_role_string(self):
        return "StaffMember"
