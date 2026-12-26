using Shop.Models;

namespace Shop.Handlers;

public class Service(Repo repo, Customer customer) {
    public Order Load() => repo.Get();                             // CALLS Repo.Get
    public string Who() => customer.Greet();                       // CALLS Customer.Greet
}
