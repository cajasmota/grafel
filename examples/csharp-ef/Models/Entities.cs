using System.ComponentModel.DataAnnotations.Schema;

namespace Shop.Data;

public class Order {
    public int Id { get; set; }
    public string Status { get; set; } = "new";
}

[Table("customers")]
public class Customer {
    public int Id { get; set; }
}

public class PaymentMethod {
    public int Id { get; set; }
}

public class CatalogItem {
    public int Id { get; set; }
}

public class Shadow {
    public int Id { get; set; }
}
