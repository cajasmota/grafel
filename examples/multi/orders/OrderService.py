from orders.order import Order


class OrderService:
    def create(self, order: Order) -> int:
        return order.total()
