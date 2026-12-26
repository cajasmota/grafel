class Order { void b() {} }
class Cust  { void b() {} }
class Holder {
  Order t;
  void make() {
    Runnable r = new Runnable() {
      public void run() { t.b(); }
    };
    Cust t = new Cust();
    t.b();
  }
}
