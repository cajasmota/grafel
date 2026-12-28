using System.Data;
using System.Text;
using System.Threading.Tasks;
using Dapper;
using Marten;
using Npgsql;

namespace Data.Dapper;

public class Claim { }

public class Store {
    private const string Sql = "select * from billing.claim_log";
    private readonly IDocumentSession _store;

    public Store(IDocumentSession store) { _store = store; }

    public async Task Save(IDbConnection conn) {
        await conn.ExecuteAsync(@"
            insert into billing.claim_log (id) select id from claim_audit", new { id = 1 });
    }

    public async Task<Claim> ReadConst(IDbConnection conn) {
        return await conn.QueryFirstOrDefaultAsync<Claim>(Sql);
    }

    public void Delete(IDbConnection conn) {
        var sql = @"delete from billing.claim_log where id = @id";
        conn.Execute(sql, new { id = 1 });
    }

    public object ReadSchema(IDbConnection conn, string schema) {
        return conn.Query($"select * from {schema}.claim");
    }

    public object ReadTable(IDbConnection conn, string table) {
        return conn.Query($"select * from {table}");
    }

    public object ReadConcat(IDbConnection conn, string table) {
        return conn.Query("select * from " + table);
    }

    public object ReadBuilder(IDbConnection conn, string table) {
        var sql = new StringBuilder();
        sql.Append("select * from ").Append(table);
        return conn.Query(sql.ToString());
    }

    private readonly NpgsqlDataSource _dataSource;

    public async Task<int> CountOpened(string phase) {
        await using var conn = await _dataSource.OpenConnectionAsync();
        return await conn.ExecuteScalarAsync<int>("select count(*) from billing.batch where phase = @phase", new { phase });
    }

    public async Task Purge(string cs) {
        await using var connection = new NpgsqlConnection(cs);
        await connection.ExecuteAsync("truncate table billing.batch");
    }

    public string Name(int id) { return $"batch {id} ".Trim(); }

    public object MartenQuery() {
        return _store.Query<Claim>();
    }
}
