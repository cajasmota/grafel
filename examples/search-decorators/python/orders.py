@dataclass(
    frozen=True,
)
class OrdersReport:
    """A report of orders."""
    total: int = 0
