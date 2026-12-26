package orders

type OrderService struct{}

func (s OrderService) Create(o *Order) int { return o.Total() }
