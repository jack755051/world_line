using System.Net.Http.Json;
using System.Text.Json;
using Npgsql;

namespace WorldLine.Api.Tests;

/// <summary>
/// 生平 C 級補充區（leader_bio_supplement_c；docs/source-rules.md §2，Tai 2026-12-03）：
/// 只收 Wikipedia 網址、引文 ≤80 字、clause／date 形狀、I5（不可 DELETE、撤回不可撤銷），GET /leader-bios/{id} 回傳 supplementC 並帶顯示標記。
/// </summary>
[Collection(PostGisCollection.Name)]
public sealed class BioSupplementCTests(PostGisFixture fx)
{
    private async Task<NpgsqlConnection> OpenAsync()
    {
        var c = new NpgsqlConnection(fx.ConnectionString);
        await c.OpenAsync();
        return c;
    }

    private static async Task<object?> ScalarAsync(NpgsqlConnection c, string sql)
    {
        await using var cmd = new NpgsqlCommand(sql, c);
        return await cmd.ExecuteScalarAsync();
    }

    private static string Clause(Guid bio, string url = "https://en.wikipedia.org/wiki/X", string quote = "'born in 1880'", string key = "k1") => $$"""
        INSERT INTO leader_bio_supplement_c (bio_id, kind, target, text, url, wiki_lang, quote, locator, accessed_on, seed_key)
        VALUES ('{{bio}}', 'clause', 'paragraph:length', '{"zh-Hant":"他生於1880年。","en":"He was born in 1880."}', '{{url}}', 'en', {{quote}}, '條目正文', '2026-12-03', '{{key}}') RETURNING id
        """;

    [Fact]
    public async Task Supplement_is_returned_with_display_flag_and_dates_keep_precision()
    {
        await using var c = await OpenAsync();
        var bio = (Guid)(await ScalarAsync(c, "INSERT INTO leader_bios (name) VALUES ('Supplement Person') RETURNING id"))!;
        await ScalarAsync(c, Clause(bio));
        await ScalarAsync(c, $"""
            INSERT INTO leader_bio_supplement_c (bio_id, kind, target, value, value_precision, url, wiki_lang, quote, locator, accessed_on, seed_key)
            VALUES ('{bio}', 'date', 'position:pm-1920.end', '1921-03-01', 'month', 'https://fr.wikipedia.org/wiki/Y', 'fr', 'mars 1921', '條目正文', '2026-12-03', 'k2') RETURNING id
            """);
        var k = new ApiTestKit(fx);
        var d = (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/leader-bios/{bio}"), System.Net.HttpStatusCode.OK)).GetProperty("data");
        var s = d.GetProperty("supplementC");
        Assert.Equal("未查證・維基百科補充", s.GetProperty("displayFlag").GetString());
        Assert.Equal("C", s.GetProperty("grade").GetString());
        var items = s.GetProperty("items").EnumerateArray().ToList();
        Assert.Equal(2, items.Count);
        var date = Assert.Single(items, x => x.GetProperty("kind").GetString() == "date");
        Assert.Equal("1921-03-01", date.GetProperty("value").GetString());
        Assert.Equal("month", date.GetProperty("valuePrecision").GetString());
        var clause = Assert.Single(items, x => x.GetProperty("kind").GetString() == "clause");
        Assert.Equal("他生於1880年。", clause.GetProperty("text").GetProperty("zh-Hant").GetString());
    }

    [Fact]
    public async Task Bio_without_supplement_returns_null()
    {
        await using var c = await OpenAsync();
        var bio = (Guid)(await ScalarAsync(c, "INSERT INTO leader_bios (name) VALUES ('No Supplement') RETURNING id"))!;
        var k = new ApiTestKit(fx);
        var d = (await ApiTestKit.Expect(await k.R.GetAsync($"/api/v1/leader-bios/{bio}"), System.Net.HttpStatusCode.OK)).GetProperty("data");
        Assert.True(!d.TryGetProperty("supplementC", out var s) || s.ValueKind == JsonValueKind.Null);
    }

    [Theory]
    [InlineData("https://www.britannica.com/x", "'q'")]          // 只收 Wikipedia
    [InlineData("http://en.wikipedia.org/wiki/X", "'q'")]        // 只收 https
    [InlineData("https://en.wikipedia.org/wiki/X", "'   '")]      // 引文不可空白
    public async Task Non_wikipedia_url_or_blank_quote_is_rejected(string url, string quote)
    {
        await using var c = await OpenAsync();
        var bio = (Guid)(await ScalarAsync(c, "INSERT INTO leader_bios (name) VALUES ('Bad Supplement') RETURNING id"))!;
        await Assert.ThrowsAsync<PostgresException>(() => ScalarAsync(c, Clause(bio, url, quote)));
    }

    [Fact]
    public async Task Quote_over_80_chars_is_rejected()
    {
        await using var c = await OpenAsync();
        var bio = (Guid)(await ScalarAsync(c, "INSERT INTO leader_bios (name) VALUES ('Long Quote') RETURNING id"))!;
        await Assert.ThrowsAsync<PostgresException>(() => ScalarAsync(c, Clause(bio, quote: $"'{new string('a', 81)}'")));
    }

    [Fact]
    public async Task Rows_cannot_be_deleted_and_retraction_is_final()
    {
        await using var c = await OpenAsync();
        var bio = (Guid)(await ScalarAsync(c, "INSERT INTO leader_bios (name) VALUES ('I5 Supplement') RETURNING id"))!;
        var id = (Guid)(await ScalarAsync(c, Clause(bio)))!;
        await Assert.ThrowsAsync<PostgresException>(() => ScalarAsync(c, $"DELETE FROM leader_bio_supplement_c WHERE id = '{id}'"));
        await ScalarAsync(c, $"UPDATE leader_bio_supplement_c SET retracted_at = now(), retraction_reason = 'A／B 已補到' WHERE id = '{id}'");
        await Assert.ThrowsAsync<PostgresException>(() =>
            ScalarAsync(c, $"UPDATE leader_bio_supplement_c SET retracted_at = NULL WHERE id = '{id}'"));
    }
}
