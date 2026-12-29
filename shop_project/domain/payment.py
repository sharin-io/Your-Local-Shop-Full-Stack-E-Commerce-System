from abc import ABC, abstractmethod

class PaymentMethod(ABC):
    def __init__(self, provider_name):
        self.provider_name = provider_name

    @abstractmethod
    def getMaskedDetails(self) -> str:
        pass

    @abstractmethod
    def validate(self) -> bool:
        pass

class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, amount, method) -> dict:
        pass

class CreditCardMethod(PaymentMethod):
    def __init__(self, provider_name, card_number, expiry_date):
        super().__init__(provider_name)
        self.card_number = card_number
        self.expiry_date = expiry_date

    def getMaskedDetails(self):
        if not self.card_number or len(str(self.card_number)) < 4:
            return "**** **** **** ?????"
        last_four = str(self.card_number)[-4:]
        return f"**** **** **** {last_four}"

    def validate(self):
        if self.card_number and len(str(self.card_number)) >= 13:
            return True
        return False

class OnlineBankingMethod(PaymentMethod):
    def __init__(self, provider_name, bank_name, account_number):
        super().__init__(provider_name)
        self.bank_name = bank_name
        self.account_number = account_number

    def getMaskedDetails(self):
        if not self.account_number or len(str(self.account_number)) < 4:
            return f"{self.bank_name} Account: ****????"
        last_four = str(self.account_number)[-4:]
        return f"{self.bank_name} Account: ****{last_four}"

    def validate(self):
        if self.account_number:
            return True
        return False

class Payment:
    def __init__(self, id, amount, method):
        self.id = id
        self.amount = amount
        self.method = method

    def processPayment(self, gateway):
        return gateway.charge(self.amount, self.method)

class CreditCardGateway(PaymentGateway):
    def charge(self, amount, method):
        if not isinstance(method, CreditCardMethod):
            return {"success": False, "message": "Invalid payment method for Credit Card gateway."}
        if method.validate():
            import uuid
            return {"success": True, "transaction_ref": f"CC-{uuid.uuid4().hex[:8].upper()}"}
        else:
            return {"success": False, "message": "Card validation failed (card number must be at least 13 digits)."}

class OnlineBankingGateway(PaymentGateway):
    def charge(self, amount, method):
        if not isinstance(method, OnlineBankingMethod):
            return {"success": False, "message": "Invalid payment method for Online Banking gateway."}
        if method.validate():
            import uuid
            return {"success": True, "transaction_ref": f"OB-{uuid.uuid4().hex[:8].upper()}"}
        else:
            return {"success": False, "message": "Bank account validation failed (account number cannot be empty)."}
