import threading
from abc import ABC, abstractmethod

class ProductCategory:
    def __init__(self, id, name):
        self.id = id
        self.name = name

class Product:
    def __init__(self, sku, name, desc, price, category):
        self.sku = sku
        self.name = name
        self.desc = desc
        self.price = price
        self.category = category

    def updatePrice(self, newPrice):
        self.price = newPrice

class StoreCatalogue:
    def __init__(self):
        self.products = []
        self.categories = []

    def searchProducts(self, keyword):
        keyword_lower = keyword.lower()
        results = []
        for p in self.products:
            if keyword_lower in p.name.lower():
                results.append(p)
            elif p.desc and keyword_lower in p.desc.lower():
                results.append(p)
        return results

    def filterByCategory(self, category_name):
        results = []
        for p in self.products:
            if p.category.name == category_name:
                results.append(p)
        return results

class InventoryObserver(ABC):
    @abstractmethod
    def onLowStock(self, sku, qty):
        pass

class Inventory:
    _instance = None
    _lock = threading.RLock()

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(Inventory, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True
        self.observers = []
        from repositories.inventory_repo import InventoryRepository
        self._repository = InventoryRepository()

    @classmethod
    def getInstance(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = cls()
        return cls._instance

    def attach(self, observer):
        with self._lock:
            if observer not in self.observers:
                self.observers.append(observer)

    def detach(self, observer):
        with self._lock:
            if observer in self.observers:
                self.observers.remove(observer)

    def notifyObservers(self, sku, qty):
        for observer in self.observers:
            observer.onLowStock(sku, qty)

    def getStockLevel(self, sku):
        with self._lock:
            return self._repository.getById(sku)

    def setStockLevel(self, sku, qty):
        with self._lock:
            self._repository.save({'sku': sku, 'stock_level': qty})

    def validateStock(self, sku, qty):
        with self._lock:
            return self.getStockLevel(sku) >= qty

    def deductStock(self, sku, qty):
        with self._lock:
            if self.validateStock(sku, qty):
                self._repository.deductStock(sku, qty)
                new_qty = self.getStockLevel(sku)
                if new_qty < 5:
                    self.notifyObservers(sku, new_qty)
                return True
            return False
