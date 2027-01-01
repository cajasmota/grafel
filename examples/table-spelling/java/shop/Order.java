package shop;

import javax.persistence.Entity;
import javax.persistence.Table;

@Entity
@Table(name = "ORDERS")
public class Order {
    private int total;

    public int getTotal() { return total; }
}
