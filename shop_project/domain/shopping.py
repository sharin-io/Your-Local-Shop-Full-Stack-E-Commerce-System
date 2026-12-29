from __future__ import annotations
from enum import Enum
from abc import ABC
from typing import TYPE_CHECKING, Any, List, Optional

if TYPE_CHECKING:
    from domain.identity import Customer, User
    from domain.catalogue import Product

class OrderStatus(Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    SHIPPED = "SHIPPED"
    CANCELLED = "CANCELLED"

class LineItem(ABC):
    def __init__(self, product, quantity, unit_price_snapshot):
        self.product = product
        self.quantity = quantity
        self.unit_price_snapshot = unit_price_snapshot

    def getSubtotal(self):
        return self.quantity * self.unit_price_snapshot

class CartItem(LineItem):
    def __init__(self, product: Product, quantity: int, price: float):
        super().__init__(product, quantity, price)

class OrderItem(LineItem):
    pass

class ShoppingCart:
    def __init__(self, id):
        self.id = id
        self.items: List[CartItem] = []

    def addItem(self, product: Product, quantity: int):
        for item in self.items:
            if item.product.sku == product.sku:
                item.quantity += quantity
                return 
        
        new_cart_item = CartItem(product, quantity, product.price)
        self.items.append(new_cart_item)

    def removeItem(self, product_sku: str):
        self.items = [item for item in self.items if item.product.sku != product_sku]

    def clearCart(self):
        self.items.clear()

    def calculateTotal(self) -> float:
        total = 0.0
        for item in self.items:
            total += item.getSubtotal()
        return total


class Order:
    def __init__(self, id, status, items, delivery_address):
        self.id = id
        self.status = status
        self.items = items
        self.delivery_address = delivery_address
        self.payment: Any = None
        self.invoice: Any = None
        self.shipment: Any = None
        self.customer: Optional[User] = None

    def calculateTotal(self):
        total = 0.0
        for item in self.items:
            total += item.getSubtotal()
        return total

    def confirmOrder(self):
        self.status = OrderStatus.CONFIRMED

    def cancelOrder(self):
        self.status = OrderStatus.CANCELLED

    def createInvoice(self):
        from domain.fulfilment import Invoice
        import datetime
        self.invoice = Invoice(f"INV-{self.id}", self.calculateTotal(), datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return self.invoice

    def createShipment(self):
        from domain.fulfilment import Shipment
        import random
        tracking_num = f"TRK{random.randint(10000000, 99999999)}"
        self.shipment = Shipment(f"SHP-{self.id}", tracking_num, self.delivery_address.getFullAddress() if hasattr(self.delivery_address, 'getFullAddress') else str(self.delivery_address))
        return self.shipment
