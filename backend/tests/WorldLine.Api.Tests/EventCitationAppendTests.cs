using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Npgsql;

namespace WorldLine.Api.Tests;

/// <summary>
/// 事後追加事件引用（Tai 2026-11-25，比照 EventParticipantAppendTests）：POST /api/v1/events/{id}/citations。
/// 只新增（原引用、參與方不動）、理由必填、檢查同建立事件時的引用、重複 409、事件不存在 404；
/// 帶 grade 時另寫 event_citation_grades；追加的列仍不可改、不可刪（I5）。
/// </summary>
[Collection(PostGisCollection.Name)]
public sealed class EventCitationAppendTests(PostGisFixture fx)
{
    private static async Task<Guid> Event(ApiTestKit k, Guid belligerent, Guid? source = null) =>
        await k.Id(await k.W.PostAsJsonAsync("/api/v1/events", new
        {
            eventKind = "war",
            occurred = new { start = "1939-09-03", end = "1939-09-04" },
            datePrecision = "day",
            summary = new Dictionary<string, string> { ["zh-Hant"] = "英國對德宣戰", ["en"] = "UK declares war on Germany" },
            participants = new[] { new { regimeId = belligerent, role = "belligerent" } },
            citations = source is { } s ? new[] { new { sourceId = s, locator = "p. 1", evidenceNote = "原有引用" } } : null,
        }));

    private static Task<HttpResponseMessage> Append(ApiTestKit k, Guid ev, Guid? source, string? locator = "No. 118, p. 175",
        string? evidence = "最後通牒原文", string? grade = null, string? gradeBasis = null, bool note = true) =>
        k.W.PostAsJsonAsync($"/api/v1/events/{ev}/citations", new
        {
            sourceId = source, locator, evidenceNote = evidence, grade, gradeBasis,
            note = note ? new Dictionary<string, string> { ["zh-Hant"] = "事件建立時沒有引用，事後補上（Cmd. 6106）", ["en"] = "Event was created without a citation" } : null,
        });

    [Fact]
    public async Task Appends_citation_keeps_existing_ones_and_records_reason()
    {
        var k = new ApiTestKit(fx);
        var uk = await k.Regime("uk");
        var orig = await k.Source(title: "Original source");
        var cmd = await k.Source(kind: "official_record", license: "pd_expired", title: "Cmd. 6106");
        var ev = await Event(k, uk, orig);
        var body = await ApiTestKit.Expect(await Append(k, ev, cmd), HttpStatusCode.Created);
        var data = body.GetProperty("data");
        var cites = data.GetProperty("citations").EnumerateArray().ToList();
        Assert.Equal(2, cites.Count);
        var old = cites.Single(c => c.GetProperty("sourceId").GetGuid() == orig);
        Assert.Equal(JsonValueKind.Null, old.GetProperty("addedAt").ValueKind);
        var added = cites.Single(c => c.GetProperty("sourceId").GetGuid() == cmd);
        Assert.Equal("No. 118, p. 175", added.GetProperty("locator").GetString());
        Assert.NotEqual(JsonValueKind.Null, added.GetProperty("addedAt").ValueKind);
        Assert.Contains("Cmd. 6106", added.GetProperty("additionNote").GetProperty("zh-Hant").GetString());
        // 參與方不動
        Assert.Single(data.GetProperty("participants").EnumerateArray());

        // GET 也看得到
        var got = (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/events/{ev}"), HttpStatusCode.OK)).GetProperty("data");
        Assert.Equal(2, got.GetProperty("citations").GetArrayLength());
    }

    [Fact]
    public async Task Writes_grade_row_when_grade_given()
    {
        var k = new ApiTestKit(fx);
        var uk = await k.Regime("uk");
        var src = await k.Source(kind: "official_record", license: "pd_expired", title: "Cmd. 6106", grade: "B");
        var ev = await Event(k, uk);
        await ApiTestKit.Expect(await Append(k, ev, src, grade: "A"), HttpStatusCode.BadRequest); // 缺 gradeBasis
        await ApiTestKit.Expect(await Append(k, ev, src, grade: "Z", gradeBasis: "x"), HttpStatusCode.BadRequest);
        var body = await ApiTestKit.Expect(await Append(k, ev, src, grade: "A", gradeBasis: "英國己方敕令文書"), HttpStatusCode.Created);
        var c = Assert.Single(body.GetProperty("data").GetProperty("citations").EnumerateArray());
        Assert.Equal("A", c.GetProperty("grade").GetString()); // 文件等級優先於來源整冊的 B

        await using var conn = new NpgsqlConnection(fx.ConnectionString);
        await conn.OpenAsync();
        await using var q = new NpgsqlCommand($"SELECT grade, grade_basis FROM event_citation_grades WHERE event_id = '{ev}' AND source_id = '{src}'", conn);
        await using var r = await q.ExecuteReaderAsync();
        Assert.True(await r.ReadAsync());
        Assert.Equal("A", r.GetString(0));
        Assert.Equal("英國己方敕令文書", r.GetString(1));
        Assert.False(await r.ReadAsync());
    }

    [Fact]
    public async Task Rejects_unknown_unqualified_duplicate_and_missing_fields()
    {
        var k = new ApiTestKit(fx);
        var uk = await k.Regime("uk");
        var src = await k.Source(kind: "official_record", license: "pd_expired", title: "Cmd. 6106");
        var closed = await k.Source(kind: "peer_reviewed", license: null, title: "Closed book");
        var ev = await Event(k, uk);
        await ApiTestKit.Expect(await Append(k, Guid.CreateVersion7(), src), HttpStatusCode.NotFound);
        await ApiTestKit.Expect(await Append(k, ev, Guid.CreateVersion7()), HttpStatusCode.BadRequest);
        await ApiTestKit.Expect(await Append(k, ev, null), HttpStatusCode.BadRequest);
        await ApiTestKit.Expect(await Append(k, ev, closed, locator: " "), HttpStatusCode.BadRequest); // 缺 locator
        await ApiTestKit.Expect(await Append(k, ev, src, locator: " "), HttpStatusCode.BadRequest);
        await ApiTestKit.Expect(await Append(k, ev, src, evidence: null), HttpStatusCode.BadRequest);
        await ApiTestKit.Expect(await Append(k, ev, src, note: false), HttpStatusCode.BadRequest);
        await ApiTestKit.Expect(await Append(k, ev, src), HttpStatusCode.Created);
        await ApiTestKit.Expect(await Append(k, ev, src), HttpStatusCode.Conflict);
        await ApiTestKit.Expect(await Append(k, ev, src, locator: "  No. 118, p. 175 "), HttpStatusCode.Conflict); // trim 後相同
        // 授權不在允許清單的來源也可以引用事實（source-rules §3；Tai 2026-12-01）
        await ApiTestKit.Expect(await Append(k, ev, closed), HttpStatusCode.Created);
        // 同一來源不同 locator 可以
        await ApiTestKit.Expect(await Append(k, ev, src, locator: "No. 120, p. 178"), HttpStatusCode.Created);

        // 已撤回的事件 → 404
        var ev2 = await Event(k, uk);
        await ApiTestKit.Expect(await k.W.PostAsJsonAsync($"/api/v1/events/{ev2}/retraction", new { reason = "測試" }), HttpStatusCode.OK);
        await ApiTestKit.Expect(await Append(k, ev2, src), HttpStatusCode.NotFound);
    }

    [Fact]
    public async Task Appended_rows_are_still_immutable()
    {
        var k = new ApiTestKit(fx);
        var uk = await k.Regime("uk");
        var src = await k.Source(kind: "official_record", license: "pd_expired", title: "Cmd. 6106");
        var ev = await Event(k, uk);
        await ApiTestKit.Expect(await Append(k, ev, src), HttpStatusCode.Created);
        await using var conn = new NpgsqlConnection(fx.ConnectionString);
        await conn.OpenAsync();
        await using var upd = new NpgsqlCommand($"UPDATE event_citations SET addition_note = '{{}}'::jsonb WHERE event_id = '{ev}'", conn);
        await Assert.ThrowsAsync<PostgresException>(() => upd.ExecuteNonQueryAsync());
        await using var del = new NpgsqlCommand($"DELETE FROM event_citations WHERE event_id = '{ev}'", conn);
        await Assert.ThrowsAsync<PostgresException>(() => del.ExecuteNonQueryAsync());
    }
}
