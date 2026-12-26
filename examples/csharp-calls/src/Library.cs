using System.Collections.Generic;
using System.Threading.Tasks;
using Marten;
using Microsoft.EntityFrameworkCore;
using Xunit;

namespace Shop.Library;

public class Visit {
    public int Rank => 1;
    public bool Active() => true;
    public string Describe() => "visit";
    public void Reject(string reason) { }
}

public class Reader {
    public async Task Read(IDocumentSession session, string id, string reason) {
        var visit = await session.LoadAsync<Visit>(id);            // CALLS outside ext:Marten.IDocumentSession.LoadAsync
        visit.Reject(reason);                                      // CALLS Visit.Reject
    }

    public async Task ReadEvents(IQuerySession session, string id, string reason) {
        var visit = await session.Events.AggregateStreamAsync<Visit>(id); // CALLS outside ext:Marten.IEventStore.AggregateStreamAsync
        visit.Reject(reason);                                      // CALLS Visit.Reject
        var stream = await session.Events.FetchForWriting<Visit>(id); // CALLS outside ext:Marten.IEventStore.FetchForWriting
        var current = stream.Aggregate;
        current.Reject(reason);                                    // CALLS Visit.Reject
    }

    public async Task Query(IQuerySession session) {
        var all = session.Query<Visit>();
        var one = await all.FirstOrDefaultAsync();                 // CALLS outside ext:System.Linq.IQueryable.FirstOrDefaultAsync
        var two = await all.SingleAsync();                         // CALLS outside ext:System.Linq.IQueryable.SingleAsync
        var list = await all.ToListAsync();                        // CALLS outside ext:System.Linq.IQueryable.ToListAsync
        var active = all.Where(v => v.Active()).ToList();          // CALLS Visit.Active, outside ext:System.Linq.IQueryable.Where, outside ext:System.Linq.IQueryable.ToList
    }

    public async Task Find(DbSet<Visit> visits, int id, string reason) {
        var visit = await visits.FindAsync(id);                    // CALLS outside ext:Microsoft.EntityFrameworkCore.DbSet.FindAsync
        visit.Reject(reason);                                      // CALLS Visit.Reject
        var first = await visits.FirstOrDefaultAsync();            // CALLS outside ext:Microsoft.EntityFrameworkCore.DbSet.FirstOrDefaultAsync
    }

    public void Linq(List<Visit> visits) {
        var first = visits.First();                                // CALLS outside ext:System.Collections.Generic.List.First
        var names = visits.Select(v => v.Describe()).ToList();     // CALLS Visit.Describe, outside ext:System.Collections.Generic.List.Select, outside ext:System.Collections.Generic.IEnumerable.ToList
        var ordered = visits.OrderBy(v => v.Rank).ToList();        // CALLS outside ext:System.Collections.Generic.List.OrderBy, outside ext:System.Collections.Generic.IEnumerable.ToList
    }

    public void StaticCalls(string x) {
        var g = Guid.NewGuid();                                    // CALLS outside ext:System.Guid.NewGuid
        var b = string.IsNullOrWhiteSpace(x);                      // CALLS outside ext:System.String.IsNullOrWhiteSpace
        var n = nameof(x);
        Assert.Equal(1, 1);                                        // CALLS outside ext:Xunit.Assert.Equal
    }
}

class Retry
{
    async Task<T> Run<T>(Func<Item, Task<T>> work) => await work(new Item());
    async Task All() => await Run<object?>(async (c) => { await Task.Delay(1); c.Go(); return null; });
}
