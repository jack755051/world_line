using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Npgsql;

namespace WorldLine.Api.Tests;

/// <summary>
/// 陣營時間切片（憲法 §6「陣營」、PRD §6.3 regime_alignments）：
/// 每段都要有來源、起日必填、同政權同體系不可重疊（不同體系互不影響）、/control 依日期帶出控制方陣營（沒有就是 null＝陣營未建置）。
/// 測試資料只寫進 Testcontainers 的測試資料庫。
/// </summary>
[Collection(PostGisCollection.Name)]
public sealed class RegimeAlignmentTests(PostGisFixture fx)
{
    private static object Cite(Guid source, string role = "primary", string locator = "Doc. 2643-PS, p. 355") =>
        new { sourceId = source, role, locator, evidenceNote = "條約簽署日" };

    private static object Body(string camp, string? start, string? end, params object[] citations) =>
        new { camp, validPeriod = new { start, end }, citations };

    private static object SysBody(string system, string camp, string? start, string? end, params object[] citations) =>
        new { system, camp, validPeriod = new { start, end }, citations };

    private static object SideBody(string camp, string? side, string? start, string? end, params object[] citations) =>
        new { camp, side, validPeriod = new { start, end }, citations };

    private static Task<HttpResponseMessage> Post(ApiTestKit k, Guid regime, object body) =>
        k.W.PostAsJsonAsync($"/api/v1/regimes/{regime}/alignments", body);

    private static async Task<(ApiTestKit k, Guid regime, Guid source)> Setup(PostGisFixture fx)
    {
        var k = new ApiTestKit(fx);
        var regime = await k.Regime("reich");
        var source = await k.Source(kind: "trial_record", license: "us_federal_pd", title: "NCA V");
        return (k, regime, source);
    }

    [Fact]
    public async Task Alignment_with_primary_citation_is_created_and_listed()
    {
        var (k, regime, source) = await Setup(fx);
        var data = (await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", null, Cite(source))), HttpStatusCode.Created))
            .GetProperty("data");
        Assert.Equal("axis", data.GetProperty("camp").GetString());
        Assert.Equal("1940-09-27", data.GetProperty("validPeriod").GetProperty("start").GetString());
        Assert.Equal(JsonValueKind.Null, data.GetProperty("validPeriod").GetProperty("end").ValueKind);
        var cite = data.GetProperty("citations").EnumerateArray().Single();
        Assert.Equal("NCA V", cite.GetProperty("sourceTitle").GetString());
        Assert.Equal("Doc. 2643-PS, p. 355", cite.GetProperty("locator").GetString());

        var list = (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/regimes/{regime}/alignments"), HttpStatusCode.OK)).GetProperty("data");
        Assert.Equal(1, list.GetArrayLength());
    }

    [Fact]
    public async Task Alignment_without_citation_is_rejected()
    {
        var (k, regime, _) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", null)), HttpStatusCode.BadRequest, "CITATION_REQUIRED");
    }

    [Fact]
    public async Task Alignment_with_only_date_check_citation_is_rejected()
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", null, Cite(source, role: "date_check"))),
            HttpStatusCode.BadRequest, "CITATION_REQUIRED");
    }

    [Fact]
    public async Task Primary_citation_without_usage_rights_is_rejected()
    {
        var (k, regime, _) = await Setup(fx);
        var unlicensed = await k.Source(kind: "peer_reviewed", license: null, title: "paper");
        await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", null, Cite(unlicensed))),
            HttpStatusCode.BadRequest, "SOURCE_NOT_QUALIFIED");
    }

    [Fact]
    public async Task Citation_without_locator_is_rejected()
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", null, Cite(source, locator: " "))),
            HttpStatusCode.BadRequest, "SOURCE_NOT_QUALIFIED");
    }

    [Fact]
    public async Task Start_date_is_required()
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, Body("axis", null, "1943-09-08", Cite(source))), HttpStatusCode.BadRequest, "PERIOD_REQUIRED");
    }

    [Fact]
    public async Task Unknown_camp_is_rejected()
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, Body("fascist", "1940-09-27", null, Cite(source))), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
    }

    [Fact]
    public async Task Unknown_regime_returns_404()
    {
        var (k, _, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, Guid.NewGuid(), Body("axis", "1940-09-27", null, Cite(source))), HttpStatusCode.NotFound);
    }

    [Fact] // 陣營隨時間改變（例：義大利 1943）→ 分段；相接可以，重疊不行
    public async Task Same_regime_segments_may_touch_but_not_overlap()
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", "1943-09-08", Cite(source))), HttpStatusCode.Created);
        await ApiTestKit.Expect(await Post(k, regime, SideBody("co_belligerent", "allies", "1943-10-13", null, Cite(source, locator: "p. 2"))), HttpStatusCode.Created);
        await ApiTestKit.Expect(await Post(k, regime, Body("allies", "1943-09-07", "1943-10-13", Cite(source, locator: "p. 3"))),
            HttpStatusCode.Conflict, "CONFLICTING_OFFICIAL_VERSION");
        await ApiTestKit.Expect(await Post(k, regime, Body("neutral", "1943-09-08", "1943-10-13", Cite(source, locator: "p. 4"))), HttpStatusCode.Created);
    }

    [Fact] // 憲法 §6（2026-11-24）：一戰體系可建協約國切片，list 回傳 system
    public async Task Ww1_entente_alignment_is_created()
    {
        var (k, regime, source) = await Setup(fx);
        var data = (await ApiTestKit.Expect(await Post(k, regime, SysBody("ww1", "entente", "1914-09-05", "1918-11-11", Cite(source))), HttpStatusCode.Created))
            .GetProperty("data");
        Assert.Equal("ww1", data.GetProperty("system").GetString());
        Assert.Equal("entente", data.GetProperty("camp").GetString());

        var list = (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/regimes/{regime}/alignments?system=ww1"), HttpStatusCode.OK)).GetProperty("data");
        Assert.Equal("ww1", list.EnumerateArray().Single().GetProperty("system").GetString());
        list = (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/regimes/{regime}/alignments?system=ww2"), HttpStatusCode.OK)).GetProperty("data");
        Assert.Equal(0, list.GetArrayLength());
        await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/regimes/{regime}/alignments?system=cold_war"), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
    }

    [Theory] // 陣營必須屬於該體系
    [InlineData("ww1", "axis")]
    [InlineData("ww1", "allies")]
    [InlineData("ww2", "entente")]
    [InlineData("ww2", "central")]
    [InlineData("cold_war", "neutral")]
    public async Task Camp_outside_its_system_is_rejected(string system, string camp)
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, SysBody(system, camp, "1914-09-05", null, Cite(source))), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
    }

    [Fact] // 不同體系互不影響；同體系重疊 → 409
    public async Task Same_regime_may_hold_one_alignment_per_system()
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, SysBody("ww1", "neutral", "1914-08-01", null, Cite(source))), HttpStatusCode.Created);
        await ApiTestKit.Expect(await Post(k, regime, SysBody("ww2", "axis", "1940-09-27", null, Cite(source, locator: "p. 2"))), HttpStatusCode.Created);
        await ApiTestKit.Expect(await Post(k, regime, SysBody("ww1", "central", "1930-01-01", "1931-01-01", Cite(source, locator: "p. 3"))),
            HttpStatusCode.Conflict, "CONFLICTING_OFFICIAL_VERSION");
        await ApiTestKit.Expect(await Post(k, regime, SysBody("ww2", "allies", "1943-01-01", "1944-01-01", Cite(source, locator: "p. 4"))),
            HttpStatusCode.Conflict, "CONFLICTING_OFFICIAL_VERSION");
    }

    [Fact] // 向下相容：省略 system＝ww2
    public async Task Missing_system_defaults_to_ww2()
    {
        var (k, regime, source) = await Setup(fx);
        var data = (await ApiTestKit.Expect(await Post(k, regime, Body("allies", "1942-01-01", null, Cite(source))), HttpStatusCode.Created)).GetProperty("data");
        Assert.Equal("ww2", data.GetProperty("system").GetString());
        await ApiTestKit.Expect(await Post(k, regime, Body("entente", "1914-09-05", null, Cite(source, locator: "p. 2"))), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
    }

    [Fact] // GET /control?system=：controllerAlignment 依體系取（預設 ww2）
    public async Task Control_alignment_follows_requested_system()
    {
        var (k, regime, source) = await Setup(fx);
        var map = await k.Source();
        var theater = await k.Theater("wsys");
        var snap = await k.Snapshot(theater, "1917-06-01");
        var cr = await k.Id(await k.PostControl(ApiTestKit.ControlBody(regime, snap, map, "1917-06-01", "1918-01-01", ApiTestKit.Square(40, 40, 1))), "controlRecordId");
        await ApiTestKit.Expect(await Post(k, regime, SysBody("ww1", "central", "1914-08-01", "1918-11-11", Cite(source))), HttpStatusCode.Created);

        async Task<JsonElement> Alignment(string query) =>
            (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/control?date=1917-07-01{query}"), HttpStatusCode.OK))
                .GetProperty("data").GetProperty("featureCollection").GetProperty("features").EnumerateArray()
                .Single(f => f.GetProperty("properties").GetProperty("controlRecordId").GetGuid() == cr).GetProperty("properties").GetProperty("controllerAlignment");

        Assert.Equal(JsonValueKind.Null, (await Alignment("")).ValueKind);
        var al = await Alignment("&system=ww1");
        Assert.Equal("ww1", al.GetProperty("system").GetString());
        Assert.Equal("central", al.GetProperty("camp").GetString());
        await ApiTestKit.Expect(await k.R.GetAsync("/api/v1/control?date=1917-07-01&system=x"), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
    }

    [Fact] // GET /control：依日期帶出控制方陣營；日期在切片之前 → null（前端顯示「陣營未建置」）
    public async Task Control_features_carry_controller_alignment_on_that_date()
    {
        var (k, regime, source) = await Setup(fx);
        var map = await k.Source();
        var theater = await k.Theater("west");
        var snap = await k.Snapshot(theater, "1940-07-15");
        var cr = await k.Id(await k.PostControl(ApiTestKit.ControlBody(regime, snap, map, "1940-07-15", "1942-11-11", ApiTestKit.Square(30, 30, 1))), "controlRecordId");
        await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", null, Cite(source))), HttpStatusCode.Created);

        async Task<JsonElement> Props(string date) =>
            (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/control?date={date}"), HttpStatusCode.OK))
                .GetProperty("data").GetProperty("featureCollection").GetProperty("features").EnumerateArray()
                .Single(f => f.GetProperty("properties").GetProperty("controlRecordId").GetGuid() == cr).GetProperty("properties");

        Assert.Equal(JsonValueKind.Null, (await Props("1940-08-15")).GetProperty("controllerAlignment").ValueKind);
        var al = (await Props("1940-10-01")).GetProperty("controllerAlignment");
        Assert.Equal("axis", al.GetProperty("camp").GetString());
        Assert.Equal("NCA V", al.GetProperty("citations")[0].GetProperty("sourceTitle").GetString());
    }

    [Fact] // DB 兜底：EXCLUDE 不重疊、I5 不可刪除、只允許寫入撤回
    public async Task Schema_guards_exclusion_delete_and_update()
    {
        var (_, regime, _) = await Setup(fx);
        await using var c = new NpgsqlConnection(fx.ConnectionString);
        await c.OpenAsync();
        async Task<object?> Exec(string sql) { await using var cmd = new NpgsqlCommand(sql, c); return await cmd.ExecuteScalarAsync(); }

        var id = (Guid)(await Exec($"INSERT INTO regime_alignments (regime_id, camp, valid_period) VALUES ('{regime}', 'axis', daterange('1940-09-27', NULL)) RETURNING id"))!;
        var ex = await Assert.ThrowsAsync<PostgresException>(() =>
            Exec($"INSERT INTO regime_alignments (regime_id, camp, valid_period) VALUES ('{regime}', 'allies', daterange('1943-01-01','1944-01-01'))"));
        Assert.Equal(PostgresErrorCodes.ExclusionViolation, ex.SqlState);

        ex = await Assert.ThrowsAsync<PostgresException>(() => Exec($"INSERT INTO regime_alignments (regime_id, camp, valid_period) VALUES ('{regime}', 'axis', daterange(NULL, '1939-01-01'))"));
        Assert.Equal(PostgresErrorCodes.CheckViolation, ex.SqlState);

        // 體系：預設 ww2；不同體系可重疊；陣營須屬於該體系
        Assert.Equal("ww2", await Exec($"SELECT system FROM regime_alignments WHERE id = '{id}'"));
        await Exec($"INSERT INTO regime_alignments (regime_id, system, camp, valid_period) VALUES ('{regime}', 'ww1', 'neutral', daterange('1940-01-01', NULL))");
        ex = await Assert.ThrowsAsync<PostgresException>(() => Exec($"INSERT INTO regime_alignments (regime_id, system, camp, valid_period) VALUES ('{regime}', 'ww1', 'axis', daterange('1914-01-01','1915-01-01'))"));
        Assert.Equal(PostgresErrorCodes.CheckViolation, ex.SqlState);
        ex = await Assert.ThrowsAsync<PostgresException>(() => Exec($"INSERT INTO regime_alignments (regime_id, system, camp, valid_period) VALUES ('{regime}', 'ww3', 'neutral', daterange('1914-01-01','1915-01-01'))"));
        Assert.Equal(PostgresErrorCodes.CheckViolation, ex.SqlState);

        ex = await Assert.ThrowsAsync<PostgresException>(() => Exec($"DELETE FROM regime_alignments WHERE id = '{id}'"));
        Assert.Equal(PostgresErrorCodes.RestrictViolation, ex.SqlState);

        ex = await Assert.ThrowsAsync<PostgresException>(() => Exec($"UPDATE regime_alignments SET camp = 'allies' WHERE id = '{id}'"));
        Assert.Equal(PostgresErrorCodes.RestrictViolation, ex.SqlState);

        // 撤回後，同期間可以再建一筆（EXCLUDE 只看有效切片）
        await Exec($"UPDATE regime_alignments SET retracted_at = now(), retraction_reason = '測試撤回' WHERE id = '{id}'");
        await Exec($"INSERT INTO regime_alignments (regime_id, camp, valid_period) VALUES ('{regime}', 'allies', daterange('1943-01-01','1944-01-01'))");
        ex = await Assert.ThrowsAsync<PostgresException>(() => Exec($"UPDATE regime_alignments SET retraction_reason = 'x' WHERE id = '{id}'"));
        Assert.Equal(PostgresErrorCodes.RestrictViolation, ex.SqlState);
    }

    [Fact] // 憲法 §6（Tai 2026-11-24）：共同交戰必填站哪一邊，值須是該體系兩大陣營之一；其他陣營不可填
    public async Task Co_belligerent_requires_side_of_its_system()
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, Body("co_belligerent", "1941-12-21", null, Cite(source))), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
        await ApiTestKit.Expect(await Post(k, regime, SideBody("co_belligerent", "entente", "1941-12-21", null, Cite(source))), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
        await ApiTestKit.Expect(await Post(k, regime, SideBody("axis", "axis", "1941-12-21", null, Cite(source))), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
        var data = (await ApiTestKit.Expect(await Post(k, regime, SideBody("co_belligerent", "axis", "1941-12-21", null, Cite(source))), HttpStatusCode.Created))
            .GetProperty("data");
        Assert.Equal("axis", data.GetProperty("side").GetString());
        var ww1 = (await ApiTestKit.Expect(await Post(k, regime, new { system = "ww1", camp = "co_belligerent", side = "entente",
            validPeriod = new { start = "1917-04-06", end = "1918-11-11" }, citations = new[] { Cite(source) } }), HttpStatusCode.Created)).GetProperty("data");
        Assert.Equal("entente", ww1.GetProperty("side").GetString());
    }

    [Fact] // 陣營視角（Decision 6）：指定日期、體系的全部有效切片
    public async Task Alignments_on_date_lists_active_slices_of_system()
    {
        var (k, regime, source) = await Setup(fx);
        await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", "1943-09-03", Cite(source))), HttpStatusCode.Created);
        await ApiTestKit.Expect(await Post(k, regime, SysBody("ww1", "entente", "1915-05-23", "1918-11-11", Cite(source, locator: "p. 9"))), HttpStatusCode.Created);
        var on = (await ApiTestKit.Expect(await k.R.GetAsync("/api/v1/alignments?date=1942-06-01"), HttpStatusCode.OK)).GetProperty("data");
        Assert.Contains(on.EnumerateArray(), x => x.GetProperty("regimeId").GetGuid() == regime && x.GetProperty("camp").GetString() == "axis");
        var ww1 = (await ApiTestKit.Expect(await k.R.GetAsync("/api/v1/alignments?date=1942-06-01&system=ww1"), HttpStatusCode.OK)).GetProperty("data");
        Assert.DoesNotContain(ww1.EnumerateArray(), x => x.GetProperty("regimeId").GetGuid() == regime);
        await ApiTestKit.Expect(await k.R.GetAsync("/api/v1/alignments"), HttpStatusCode.BadRequest, "VALIDATION_FAILED");
    }

    [Fact] // 陣營體系期間（Tai 2026-11-25）：起訖取自事件日期；兩大陣營都有切片後才有 bothCampsFrom
    public async Task Camp_systems_return_period_from_events_and_both_camps_date()
    {
        var (k, regime, source) = await Setup(fx);
        var other = await k.Regime("allied");
        await using var c = new NpgsqlConnection(fx.ConnectionString);
        await c.OpenAsync();
        async Task<object?> Exec(string sql) { await using var cmd = new NpgsqlCommand(sql, c); return await cmd.ExecuteScalarAsync(); }
        var s = (Guid)(await Exec("INSERT INTO historical_events (event_kind, occurred, date_precision) VALUES ('war', daterange('1939-09-01','1939-09-02'), 'day') RETURNING id"))!;
        var e = (Guid)(await Exec("INSERT INTO historical_events (event_kind, occurred, date_precision) VALUES ('surrender', daterange('1945-09-02','1945-09-03'), 'day') RETURNING id"))!;
        await Exec($"INSERT INTO camp_system_periods (system, start_event_id, end_event_id) VALUES ('ww2', '{s}', '{e}') ON CONFLICT (system) DO UPDATE SET start_event_id = EXCLUDED.start_event_id, end_event_id = EXCLUDED.end_event_id");

        await ApiTestKit.Expect(await Post(k, regime, Body("axis", "1940-09-27", null, Cite(source))), HttpStatusCode.Created);
        await ApiTestKit.Expect(await Post(k, other, Body("allies", "1942-01-01", null, Cite(source, locator: "p. 3"))), HttpStatusCode.Created);
        var data = (await ApiTestKit.Expect(await k.R.GetAsync("/api/v1/alignments/systems"), HttpStatusCode.OK)).GetProperty("data");
        var ww2 = data.EnumerateArray().Single(x => x.GetProperty("system").GetString() == "ww2");
        Assert.Equal("1939-09-01", ww2.GetProperty("start").GetString());
        Assert.Equal("1945-09-02", ww2.GetProperty("end").GetString());
        Assert.Equal(s, ww2.GetProperty("startEventId").GetGuid());
        Assert.NotEqual(JsonValueKind.Null, ww2.GetProperty("bothCampsFrom").ValueKind);
    }
}
