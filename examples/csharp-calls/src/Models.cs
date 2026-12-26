using System.Threading.Tasks;

namespace Shop.Models;

public delegate void Notify(string message);

public interface INotifier { void Send(string message); }
public class EmailNotifier : INotifier { public void Send(string message) { } }
public class SmsNotifier : INotifier { public void Send(string message) { } }

public class Customer(string name) {
    public string Greet() => name;
}

public class Order {
    public bool Active() => true;
    public string Describe() => "order";
    public void Check() { }
}

public class BaseHandler {
    protected int count;
    public BaseHandler(int n) { count = n; }
    public int BaseValue() => count;
}

public class Repo {
    public Order Get() => new Order();
    public Task<Order> GetAsync() => Task.FromResult(new Order());
}

public class Calculator {
    public int Add(int a) => a;
    public int Add(int a, int b) => a + b;
    public string Add(string a) => a;
}
