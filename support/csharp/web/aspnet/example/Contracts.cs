namespace Web;

public interface IOrderLookup { string Find(); }

public class CreateOrderRequest { public string Name { get; set; } }
public class UpdateOrderRequest { public int Id { get; set; } }
public class SearchOrders { public string Text { get; set; } }
public class OrderDto { public int Id { get; set; } public string Name { get; set; } }
public class OrderService { public string Work { get; set; } }
public class CatalogServices { public string Work { get; set; } }
public class CatalogItem { public int Id { get; set; } }
public class Page<T> { public int Total { get; set; } }
public class HookData { public string Name { get; set; } }
public class HookStore { public string Work { get; set; } }
public class RegisteredService { public string Work { get; set; } }
public class CatalogDb { public string Work { get; set; } }
public class ShopContext : Microsoft.EntityFrameworkCore.DbContext { }
