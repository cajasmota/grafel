class Order { void b() {} }
class Cust  { void b() {} }
class Holder {
  Order t;
  Runnable make() {
    return new Runnable() {
      public void run() {
        Cust t = new Cust();
        t.b();
      }
    };
  }
}
