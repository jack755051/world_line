using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Npgsql;

namespace WorldLine.Api.Tests;

/// <summary>
/// 陣營視角「已參戰（未簽宣言／未簽約）」補充（憲法 §6「陣營」：參戰日只作補充，不構成陣營歸類；Tai 2026-11-25「2b」）：
/// GET /alignments/supplements?date&amp;system。只列當日該體系沒有切片、在戰爭期間內與某大陣營成員交戰過的政權；不建立任何切片。
/// 測試資料只寫進 Testcontainers 的測試資料庫（共用容器，所以只比對本測試自己的政權）。
/// </summary>
[Collection(PostGisCollection.Name)]
public sealed class AlignmentSupplementsTests(PostGisFixture fx)
{
    private static object Cite(Guid source, string locator) => new { sourceId = source, locator, evidenceNote = "測試依據" };

    private static object War(string start, Guid[] belligerents, params object[] citations) => new
    {
        eventKind = "war",
        occurred = new { start, end = DateOnly.Parse(start).AddDays(1).ToString("yyyy-MM-dd") },
        datePrecision = "day",
        summary = new Dictionary<string, string> { ["zh-Hant"] = $"開戰 {start}", ["en"] = $"War {start}" },
        participants = belligerents.Select(b => new { regimeId = b, role = "belligerent" }).ToArray(),
        citations,
    };

    private static object Slice(string camp, string start, Guid source, string locator) =>
        new { camp, validPeriod = new { start, end = (string?)null }, citations = new[] { new { sourceId = source, role = "primary", locator, evidenceNote = "條約簽署日" } } };

    private static async Task<Dictionary<Guid, JsonElement>> Get(ApiTestKit k, string date, string system = "ww2")
    {
        var data = (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/alignments/supplements?date={date}&system={system}"), HttpStatusCode.OK)).GetProperty("data");
        return data.EnumerateArray().ToDictionary(x => x.GetProperty("regimeId").GetGuid());
    }

    [Fact]
    public async Task Belligerents_without_slice_fighting_a_main_camp_member_are_listed_as_supplements()
    {
        var k = new ApiTestKit(fx);
        var de = await k.Regime("de"); var pl = await k.Regime("pl"); var uk = await k.Regime("uk"); var fr = await k.Regime("fr");
        var su = await k.Regime("su"); var fi = await k.Regime("fi"); var cn = await k.Regime("cn"); var jp = await k.Regime("jp");
        var nca = await k.Source(kind: "trial_record", license: "us_federal_pd", title: "NCA V");
        var frus = await k.Source(kind: "official_record", title: "FRUS 1939 I");

        // 戰爭期間 1939-09-01～1945-09-02（camp_system_periods 指向事件）
        await using (var c = new NpgsqlConnection(fx.ConnectionString))
        {
            await c.OpenAsync();
            async Task<object?> Exec(string sql) { await using var cmd = new NpgsqlCommand(sql, c); return await cmd.ExecuteScalarAsync(); }
            var s = (Guid)(await Exec("INSERT INTO historical_events (event_kind, occurred, date_precision) VALUES ('war', daterange('1939-09-01','1939-09-02'), 'day') RETURNING id"))!;
            var e = (Guid)(await Exec("INSERT INTO historical_events (event_kind, occurred, date_precision) VALUES ('surrender', daterange('1945-09-02','1945-09-03'), 'day') RETURNING id"))!;
            await Exec($"INSERT INTO camp_system_periods (system, start_event_id, end_event_id) VALUES ('ww2', '{s}', '{e}') ON CONFLICT (system) DO UPDATE SET start_event_id = EXCLUDED.start_event_id, end_event_id = EXCLUDED.end_event_id");
        }

        // 德國 1939-05-22 起軸心（鋼鐵條約）；日本 1940-09-27 起軸心；波蘭、蘇聯 1942-01-01 起同盟
        foreach (var (r, camp, start, loc) in new[] { (de, "axis", "1939-05-22", "p. 1"), (jp, "axis", "1940-09-27", "p. 2"), (pl, "allies", "1942-01-01", "p. 3"), (su, "allies", "1942-01-01", "p. 4") })
            await ApiTestKit.Expect(await k.W.PostAsJsonAsync($"/api/v1/regimes/{r}/alignments", Slice(camp, start, nca, loc)), HttpStatusCode.Created);

        async Task Post(object body) => await ApiTestKit.Expect(await k.W.PostAsJsonAsync("/api/v1/events", body), HttpStatusCode.Created);
        await Post(War("1937-07-07", [jp, cn], Cite(frus, "p. 10")));        // 戰爭期間以前：不採用
        await Post(War("1939-09-01", [de, pl], Cite(frus, "p. 11")));        // 波蘭對軸心德國 → allies
        await Post(War("1939-09-03", [uk, de]));                             // 沒有引用：不採用
        await Post(War("1939-09-03", [fr, de, uk], Cite(frus, "p. 12")));    // 三個交戰方分不出誰打誰：不採用
        await Post(War("1939-11-30", [su, fi], Cite(frus, "p. 13")));        // 事件當日蘇聯沒有切片；1942 起有 → 芬蘭 axis
        await Post(War("1941-06-22", [de, su], Cite(frus, "p. 14")));        // 蘇聯對德國 → allies（1941-06-22 以後）

        var on1940 = await Get(k, "1940-06-01");
        Assert.Equal("allies", on1940[pl].GetProperty("side").GetString());
        Assert.Equal("ww2", on1940[pl].GetProperty("system").GetString());
        var ev = on1940[pl].GetProperty("events").EnumerateArray().Single();
        Assert.Equal("1939-09-01", ev.GetProperty("occurred").GetProperty("start").GetString());
        Assert.Equal("p. 11", ev.GetProperty("citations")[0].GetProperty("locator").GetString());
        Assert.Equal(2, ev.GetProperty("participants").GetArrayLength());
        foreach (var r in new[] { de, uk, fr, su, fi, cn, jp }) Assert.False(on1940.ContainsKey(r));

        var on1941 = await Get(k, "1941-08-01");
        Assert.Equal("allies", on1941[su].GetProperty("side").GetString());
        Assert.Equal("1941-06-22", on1941[su].GetProperty("events")[0].GetProperty("occurred").GetProperty("start").GetString());
        Assert.False(on1941.ContainsKey(fi)); // 蘇聯在 1939-11-30 與 1941-08-01 都還沒有主陣營切片

        var on1942 = await Get(k, "1942-03-01");
        Assert.Equal("axis", on1942[fi].GetProperty("side").GetString()); // 蘇聯事件當日沒有切片 → 改看選定日期
        Assert.False(on1942.ContainsKey(pl)); // 已有切片：不列補充
        Assert.False(on1942.ContainsKey(su));
        Assert.False(on1942.ContainsKey(cn)); // 1937 事件在戰爭期間以前

        // 補充不會變成切片：GET /alignments 照舊沒有波蘭 1940 的切片
        var slices = (await ApiTestKit.Expect(await k.R.GetAsync("/api/v1/alignments?date=1940-06-01&system=ww2"), HttpStatusCode.OK)).GetProperty("data");
        Assert.DoesNotContain(slices.EnumerateArray(), x => x.GetProperty("regimeId").GetGuid() == pl);

        // 戰爭開始以前沒有補充
        Assert.Empty((await Get(k, "1939-08-01")).Keys.Intersect([pl, su, fi, cn]));
    }

    [Fact]
    public async Task Events_before_an_ended_slice_ended_are_not_supplements_but_later_events_are()
    {
        var k = new ApiTestKit(fx);
        var ah = await k.Regime("ah"); var ro = await k.Regime("ro"); var de = await k.Regime("de");
        var src = await k.Source(kind: "official_record", license: "us_federal_pd", title: "Treaties");

        await using (var c = new NpgsqlConnection(fx.ConnectionString))
        {
            await c.OpenAsync();
            async Task<object?> Exec(string sql) { await using var cmd = new NpgsqlCommand(sql, c); return await cmd.ExecuteScalarAsync(); }
            var s = (Guid)(await Exec("INSERT INTO historical_events (event_kind, occurred, date_precision) VALUES ('war', daterange('1914-07-28','1914-07-29'), 'day') RETURNING id"))!;
            var e = (Guid)(await Exec("INSERT INTO historical_events (event_kind, occurred, date_precision) VALUES ('armistice', daterange('1918-11-11','1918-11-12'), 'day') RETURNING id"))!;
            await Exec($"INSERT INTO camp_system_periods (system, start_event_id, end_event_id) VALUES ('ww1', '{s}', '{e}') ON CONFLICT (system) DO UPDATE SET start_event_id = EXCLUDED.start_event_id, end_event_id = EXCLUDED.end_event_id");
        }

        // 奧匈、德國同盟國；羅馬尼亞協約國 [1916-08-17, 1918-03-05)
        foreach (var (r, start, loc) in new[] { (ah, "1914-07-28", "p. 1"), (de, "1914-07-28", "p. 2") })
            await ApiTestKit.Expect(await k.W.PostAsJsonAsync($"/api/v1/regimes/{r}/alignments", new { system = "ww1", camp = "central", validPeriod = new { start, end = (string?)null }, citations = new[] { new { sourceId = src, role = "primary", locator = loc, evidenceNote = "條約" } } }), HttpStatusCode.Created);
        await ApiTestKit.Expect(await k.W.PostAsJsonAsync($"/api/v1/regimes/{ro}/alignments", new { system = "ww1", camp = "entente", validPeriod = new { start = "1916-08-17", end = "1918-03-05" }, citations = new[] { new { sourceId = src, role = "primary", locator = "p. 3", evidenceNote = "同盟條約" } } }), HttpStatusCode.Created);

        await ApiTestKit.Expect(await k.W.PostAsJsonAsync("/api/v1/events", War("1916-08-27", [ro, ah], Cite(src, "p. 10"))), HttpStatusCode.Created);
        var on1918 = await Get(k, "1918-06-01", "ww1");
        Assert.False(on1918.ContainsKey(ro)); // 1916 宣戰在切片結束以前：退出後不再顯示補充

        await ApiTestKit.Expect(await k.W.PostAsJsonAsync("/api/v1/events", War("1918-11-10", [ro, de], Cite(src, "p. 11"))), HttpStatusCode.Created);
        var on1110 = await Get(k, "1918-11-10", "ww1");
        Assert.Equal("entente", on1110[ro].GetProperty("side").GetString()); // 切片結束後重新參戰：照常列補充
        Assert.Equal("1918-11-10", on1110[ro].GetProperty("events").EnumerateArray().Single().GetProperty("occurred").GetProperty("start").GetString());

        // 內戰（civil_war）不算：與大陣營成員的內戰不會讓另一方被畫成對立陣營
        var rebels = await k.Regime("ah-rebels");
        var civil = new
        {
            eventKind = "civil_war",
            occurred = new { start = "1918-07-01", end = "1918-07-02" },
            datePrecision = "day",
            summary = new Dictionary<string, string> { ["zh-Hant"] = "內戰", ["en"] = "Civil war" },
            participants = new[] { new { regimeId = ah, role = "belligerent" }, new { regimeId = rebels, role = "belligerent" } },
            citations = new[] { Cite(src, "p. 12") },
        };
        await ApiTestKit.Expect(await k.W.PostAsJsonAsync("/api/v1/events", civil), HttpStatusCode.Created);
        Assert.False((await Get(k, "1918-08-01", "ww1")).ContainsKey(rebels));
    }

    [Fact]
    public async Task Supplements_require_date_and_known_system()
    {
        var k = new ApiTestKit(fx);
        await ApiTestKit.Expect(await k.R.GetAsync("/api/v1/alignments/supplements?system=ww2"), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
        await ApiTestKit.Expect(await k.R.GetAsync("/api/v1/alignments/supplements?date=1940-06-01&system=cold_war"), HttpStatusCode.BadRequest);
    }
}
