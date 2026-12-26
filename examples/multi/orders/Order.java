package orders;

@Entity
@Table(name = "orders")
public class Order {
    private int price;

    public int total() { return price; }
}
