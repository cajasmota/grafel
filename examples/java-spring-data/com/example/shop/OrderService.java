package com.example.shop;

import java.util.List;

public class OrderService {
    private final OrderRepository orders;
    private final CustomerRepository customers;
    private final GhostRepository ghosts;

    public OrderService(OrderRepository orders, CustomerRepository customers, GhostRepository ghosts) {
        this.orders = orders;
        this.customers = customers;
        this.ghosts = ghosts;
    }

    public List<Order> byCustomer(String customer) {
        return orders.findByCustomer(customer);
    }

    public List<Order> byStatus(String status) {
        return orders.findByStatus(status);
    }

    public List<Order> nativeByStatus(String status) {
        return orders.nativeByStatus(status);
    }

    public void archive(String customer, String status) {
        orders.archive(customer, status);
    }

    public Order place(Order order) {
        return orders.saveOrder(order);
    }

    public List<Customer> allCustomers() {
        return customers.findAll();
    }

    public void removeCustomer(Customer customer) {
        customers.delete(customer);
    }

    public List<Ghost> allGhosts() {
        return ghosts.findAll();
    }
}
