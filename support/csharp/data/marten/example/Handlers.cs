using System;
using System.Threading.Tasks;
using Marten;

namespace App.Marten;

public class Visit {
    public Guid Id { get; set; }
    public Visit Approve() { return this; }
}

public class ClaimView {
    public Guid Id { get; set; }
}

public class ApproveVisit {
    public Guid VisitId { get; set; }
}

public class RecordVisit {
    public Guid VisitId { get; set; }
}

public static class VisitHandlers {
    public static async Task Handle(ApproveVisit command, IDocumentSession session) {
        var visit = await session.Events.AggregateStreamAsync<Visit>(command.VisitId);
        session.Events.Append(command.VisitId, visit.Approve());
        await session.SaveChangesAsync();
    }

    public static void Record(RecordVisit c, IDocumentSession session) {
        session.Events.StartStream<Visit>(c.VisitId, c);
    }

    public static async Task<ClaimView> LoadOne(IQuerySession session, Guid id) {
        return await session.LoadAsync<ClaimView>(id);
    }

    public static async Task LoadMany(IQuerySession session, Guid id) {
        await session.LoadManyAsync<ClaimView>(new[] { id });
    }

    public static void QueryViews(IQuerySession session, Guid id) {
        session.Query<ClaimView>().Where(v => v.Id == id);
    }

    public static void Fetch(IQuerySession session, Guid id) {
        session.Events.FetchForWriting<ClaimView>(id);
    }

    public static void Store(ClaimView view, IDocumentSession session) {
        session.Store(view);
    }

    public static void Insert(ClaimView view, IDocumentSession session) {
        session.Insert(view);
    }

    public static void Update(ClaimView view, IDocumentSession session) {
        session.Update(view);
    }

    public static void DeleteByType(Guid id, IDocumentSession session) {
        session.Delete<ClaimView>(id);
    }

    public static void DeleteByValue(ClaimView view, IDocumentSession session) {
        session.Delete(view);
    }

    public static async Task<T> GenericLoad<T>(IDocumentSession session, Guid id) {
        return await session.LoadAsync<T>(id);
    }

    public static void TwoStreams(IDocumentSession session, Guid id) {
        session.Events.AggregateStreamAsync<Visit>(id);
        session.Events.AggregateStreamAsync<ClaimView>(id);
        session.Events.Append(id, new object());
    }

    public static void AppendOnly(IDocumentSession session, Guid id) {
        session.Events.Append(id, new object());
    }

    public static void AppendTyped(IDocumentSession session, Guid id) {
        session.Events.Append<Visit>(id, new object());
    }

    public static async Task SaveOnly(IDocumentSession session) {
        await session.SaveChangesAsync();
    }
}

public class FieldStore {
    private readonly IDocumentSession _session;

    public FieldStore(IDocumentSession session) { _session = session; }

    public Task<Visit> Get(Guid id) {
        return _session.LoadAsync<Visit>(id);
    }
}

public class OpenedStore {
    private readonly IDocumentStore store;

    public OpenedStore(IDocumentStore store) { this.store = store; }

    public Task<Visit> Get(Guid id) {
        var session = store.LightweightSession();
        return session.LoadAsync<Visit>(id);
    }
}

public class FakeSession {
    public object Query<T>() { return null; }
}

public static class NotASession {
    public static void Use(FakeSession fake) {
        fake.Query<ClaimView>();
    }
}
