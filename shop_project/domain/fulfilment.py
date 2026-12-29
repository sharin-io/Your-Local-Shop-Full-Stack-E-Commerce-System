class Invoice:
    def __init__(self, id, total_amount, issued_at):
        self.id = id
        self.total_amount = total_amount
        self.issued_at = issued_at

    def generatePDF(self):
        return f"Invoice_{self.id}.pdf"

class Shipment:
    def __init__(self, id, tracking_number, delivery_address):
        self.id = id
        self.tracking_number = tracking_number
        self.delivery_address = delivery_address
        self.status = "Pending"

    def updateStatus(self, status):
        self.status = status

class SalesReport:
    def __init__(self, id, period_start, period_end):
        self.id = id
        self.total_revenue = 0.0
        self.period_start = period_start
        self.period_end = period_end

    def generate(self, orders):
        from domain.shopping import OrderStatus
        total = 0.0
        for order in orders:
            if order.status != OrderStatus.CANCELLED:
                total += order.calculateTotal()
        self.total_revenue = total
