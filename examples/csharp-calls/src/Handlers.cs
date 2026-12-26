using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Shop.Models;
using Shop.Util;
using static Shop.Util.Util;

namespace Shop.Handlers;

public class Handler : BaseHandler {
    private readonly Repo repo;
    private readonly List<Order> orders = new List<Order>();
    public Repo Repo => repo;

    public Handler(Repo repo) : base(1) { this.repo = repo; }        // CALLS BaseHandler.BaseHandler
    public Handler() : this(new Repo()) { }                        // CALLS Handler.Handler, CREATES Repo

    public void Handle() { }
    public int Value() => base.BaseValue();                        // CALLS BaseHandler.BaseValue
    public void FieldCall() { repo.Get(); }                        // CALLS Repo.Get
    public void PropertyCall() { Repo.Get(); }                     // CALLS Repo.Get
    public void ParamCall(Repo r) { r.Get(); }                     // CALLS Repo.Get
    public void LocalCall() { Repo local = repo; local.Get(); }    // CALLS Repo.Get
    public void VarCall() { var x = repo.Get(); x.Check(); }       // CALLS Repo.Get, Order.Check

    public async Task AwaitCall() {
        var t = await repo.GetAsync();                             // CALLS Repo.GetAsync
        t.Check();                                                 // CALLS Order.Check
    }

    public void ForeachCall() {
        foreach (var o in orders) { o.Check(); }                   // CALLS Order.Check
    }

    public void ThisCall() { this.Handle(); }                      // CALLS Handler.Handle
    public void ConditionalCall(Order? o) { o?.Check(); }          // CALLS Order.Check
    public void BangCall() { repo!.Get(); }                        // CALLS Repo.Get
    public void StaticCall() { Util.Twice(1); }                    // CALLS Util.Twice
    public void UsingStaticCall() { Twice(2); }                    // CALLS Util.Twice
    public void ExtensionCall(Order o) { o.Wrap(); }               // CALLS Util.Wrap

    public void TargetCall() {
        Repo r = new();                                            // CREATES Repo
        r.Get();                                                   // CALLS Repo.Get
    }

    public void InterfaceCall(INotifier n) { n.Send("x"); }        // CALLS INotifier.Send, MAY_CALL EmailNotifier.Send, SmsNotifier.Send

    public void MethodGroupCall() {
        orders.Select(Map).ToList();                               // CALLS outside ext:System.Collections.Generic.List.Select, Handler.Map, outside ext:System.Collections.Generic.IEnumerable.ToList
    }

    public string Map(Order o) {
        o.Check();                                                 // CALLS Order.Check
        return "x";
    }

    public void QueryCall() {
        var q = from o in orders
                where o.Active()                                   // CALLS Order.Active
                select o.Describe();                               // CALLS Order.Describe
    }

    public void UnknownCall() {
        var x = Unclear();                                         // CALLS outside ?Unclear
        x.Do();                                                    // CALLS outside ?Do
    }

    public void LibraryCalls(List<Order> list, Dictionary<string, Order> map, string text) {
        list.First().Check();                                      // CALLS outside ext:System.Collections.Generic.List.First, Order.Check
        list.Where(o => o.Active()).First().Describe();            // CALLS outside ext:System.Collections.Generic.List.Where, Order.Active, outside ext:System.Collections.Generic.IEnumerable.First, Order.Describe
        map.GetValueOrDefault("a").Check();                        // CALLS outside ext:System.Collections.Generic.Dictionary.GetValueOrDefault, Order.Check
        text.Trim().ToUpper();                                     // CALLS outside ext:System.String.Trim, outside ext:System.String.ToUpper
    }

    public void OverloadCall(Calculator calc) {
        calc.Add(1);                                               // CALLS Calculator.Add(int)
        calc.Add(1, 2);                                            // CALLS Calculator.Add(int,int)
        calc.Add("x");                                             // CALLS Calculator.Add(string)
    }

    public void DelegateCall(Notify n) { n("hi"); }                // CALLS Notify
}
