package orders

type Order struct {
	Price int
}

func (o *Order) Total() int { return o.Price }
