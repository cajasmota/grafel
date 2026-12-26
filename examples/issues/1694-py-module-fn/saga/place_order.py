from saga.steps import inventory
import saga.steps.payment

class PlaceOrderSaga:
    def run(self, order):
        inventory.reserve(order)
        saga.steps.payment.charge(order)
