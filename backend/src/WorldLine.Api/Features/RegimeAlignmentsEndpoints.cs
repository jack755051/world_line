using Microsoft.EntityFrameworkCore;
using NpgsqlTypes;
using WorldLine.Api.Common;
using WorldLine.Api.Domain;
using WorldLine.Api.Infrastructure;
using WorldLine.Contracts;

namespace WorldLine.Api.Features;

/// <summary>
/// 陣營時間切片（憲法 §6「陣營」、PRD §6.3 regime_alignments、§12 Q11 地圖依陣營色系上色）。
/// - 軸心與同盟只依有文件的正式加入判定，系統不依交戰關係推導；每段歸類都須附來源（R8 合格史料）。
/// - 陣營依體系（ww1／ww2，憲法 §6 2026-11-24）分別判定：同一政權在同一體系的有效切片不可重疊（DB EXCLUDE，衝突回 409），不同體系互不影響。
/// - 沒有切片的政權不回傳任何陣營，前端顯示「陣營未建置」。
/// 端點路徑為實作提案（PRD §7 尚未列），待拍板。
/// </summary>
public static class RegimeAlignmentsEndpoints
{
    public static void Map(RouteGroupBuilder read, RouteGroupBuilder write)
    {
        read.MapGet("/regimes/{id:guid}/alignments", List).WithTags("Regimes").WithName("GetRegimeAlignments")
            .Ok<IReadOnlyList<RegimeAlignmentDto>>().Errors(404);
        read.MapGet("/alignments", OnDate).WithTags("Regimes").WithName("GetAlignmentsOnDate")
            .Ok<IReadOnlyList<RegimeAlignmentDto>>().Errors(400);
        read.MapGet("/alignments/systems", Systems).WithTags("Regimes").WithName("GetCampSystems")
            .Ok<IReadOnlyList<CampSystemDto>>();
        read.MapGet("/alignments/supplements", Supplements).WithTags("Regimes").WithName("GetAlignmentSupplementsOnDate")
            .Ok<IReadOnlyList<AlignmentSupplementDto>>().Errors(400);
        write.MapPost("/regimes/{id:guid}/alignments", Create).WithTags("Regimes").WithName("CreateRegimeAlignment")
            .RequiresApiKey().Created<RegimeAlignmentDto>().Errors(400, 401, 404, 409);
        write.MapPost("/regimes/{id:guid}/alignments/{alignmentId:guid}/retraction", Retract).WithTags("Regimes").WithName("RetractRegimeAlignment")
            .RequiresApiKey().Ok<RetractionDto>().Errors(400, 401, 404, 409);
    }

    /// <summary>
    /// 撤回陣營切片（I5：不刪除，只寫一次 retracted_at＋原因；DB trigger 另擋重複撤回與改其他欄位）。
    /// 修正＝撤回舊切片後新增。端點路徑為實作提案（比照 PRD §7 control-records/{id}/retraction），待拍板。
    /// </summary>
    public static async Task<IResult> Retract(Guid id, Guid alignmentId, RetractionRequest req, WorldLineDbContext db, CancellationToken ct)
    {
        var reason = Mapping.RequireText(req.Reason, "reason");
        var row = await db.RegimeAlignments.AsNoTracking().FirstOrDefaultAsync(a => a.Id == alignmentId && a.RegimeId == id, ct)
                  ?? throw ApiError.NotFound("陣營切片");
        if (row.RetractedAt is not null)
            throw new ApiError(StatusCodes.Status409Conflict, ErrorCodes.ConflictingOfficialVersion, $"陣營切片 {alignmentId} 已於 {row.RetractedAt:O} 撤回。");
        var now = DateTimeOffset.UtcNow;
        var n = await db.RegimeAlignments
            .Where(a => a.Id == alignmentId && a.RetractedAt == null)
            .ExecuteUpdateAsync(u => u.SetProperty(a => a.RetractedAt, now).SetProperty(a => a.RetractionReason, reason), ct);
        if (n != 1)
            throw new ApiError(StatusCodes.Status409Conflict, ErrorCodes.ConflictingOfficialVersion, $"陣營切片 {alignmentId} 已被撤回。");
        return ApiResults.Ok(new RetractionDto(alignmentId, now, reason));
    }

    /// <summary>
    /// 指定日期、指定體系所有政權的有效陣營切片（陣營視角用，憲法 §7 Decision 6）。system 省略＝ww2。
    /// 不論該政權當天有沒有控制區或主權幾何都回傳；沒有切片的政權不在結果內（＝陣營未建置）。
    /// </summary>
    public static async Task<IResult> OnDate(DateOnly? date, string? system, WorldLineDbContext db, CancellationToken ct)
    {
        if (date is not { } d)
            throw ApiError.BadRequest(ErrorCodes.ValidationFailed, "date 為必填（YYYY-MM-DD）。", "date");
        var sys = Mapping.RequireOneOf(system ?? CampSystems.Default, CampSystems.All, "system");
        var rows = await db.RegimeAlignments.AsNoTracking()
            .Where(a => a.RetractedAt == null && a.System == sys && a.ValidPeriod.Contains(d))
            .ToListAsync(ct);
        var dtos = await ToDtosAsync(db, rows.OrderBy(a => a.ValidPeriod.LowerBound).ThenBy(a => a.RegimeId).ToList(), ct);
        return ApiResults.Ok<IReadOnlyList<RegimeAlignmentDto>>(dtos);
    }

    /// <summary>
    /// 陣營體系的戰爭期間（陣營視角時間軸範圍，Tai 2026-11-25）：起訖日期取自 camp_system_periods 指向的歷史事件；
    /// bothCampsFrom＝兩大陣營（<see cref="CampSystems.SidesOf"/>）各自最早有效切片起日的較晚者（任一陣營沒有切片則 null）。
    /// 沒有設定期間的體系不回傳。
    /// </summary>
    public static async Task<IResult> Systems(WorldLineDbContext db, CancellationToken ct)
    {
        var periods = await db.CampSystemPeriods.AsNoTracking().ToListAsync(ct);
        var ids = periods.SelectMany(p => new[] { p.StartEventId, p.EndEventId }).ToList();
        var events = await db.HistoricalEvents.AsNoTracking().Where(e => ids.Contains(e.Id) && e.RetractedAt == null)
            .ToDictionaryAsync(e => e.Id, e => e.Occurred, ct);
        var firsts = await db.RegimeAlignments.AsNoTracking().Where(a => a.RetractedAt == null)
            .GroupBy(a => new { a.System, a.Camp }).Select(g => new { g.Key.System, g.Key.Camp, First = g.Min(a => a.ValidPeriod.LowerBound) })
            .ToListAsync(ct);
        var result = new List<CampSystemDto>();
        foreach (var sys in CampSystems.All)
        {
            var p = periods.FirstOrDefault(x => x.System == sys);
            if (p is null || !events.TryGetValue(p.StartEventId, out var s) || !events.TryGetValue(p.EndEventId, out var e)) continue;
            var mains = CampSystems.SidesOf[sys].Select(c => firsts.FirstOrDefault(f => f.System == sys && f.Camp == c)?.First).ToList();
            DateOnly? both = mains.All(m => m is not null) ? mains.Max() : null;
            result.Add(new CampSystemDto(sys, s.LowerBound, e.LowerBound, p.StartEventId, p.EndEventId, both));
        }
        return ApiResults.Ok<IReadOnlyList<CampSystemDto>>(result);
    }

    /// <summary>
    /// 陣營視角的「已參戰（未簽約／未簽宣言）」補充（憲法 §6「陣營」：參戰日只作補充呈現，不構成陣營歸類；Tai 2026-11-25「2b」）。
    /// 條件：政權在 d 當天、該體系沒有任何有效切片；在該體系戰爭期間內、d 當日或之前，是某場 war 事件的交戰方；
    /// 該事件恰好兩個交戰方（多方事件分不出誰打誰，不採用），另一方在事件當日（沒有就看 d）是該體系兩大陣營之一的有效成員。
    /// side＝另一方陣營的對立陣營（例：英法 1939-09 對德國 → allies）。事件須附引用（同 GET /control 的 controllerSupplements）。
    /// 同一政權若打過兩邊，取最近一場事件那一邊，只列支持那一邊的事件。不寫入、不暗示任何陣營切片。
    /// 政權在該體系曾有、但 d 當日已結束的切片時，切片結束日以前發生的事件不採用——那段參戰已由切片表達，
    /// 切片結束（退出、停戰）後不再以舊宣戰顯示補充（例：羅馬尼亞 1918-03-05 布夫泰預備和約後）；切片結束後的新事件照常採用
    /// （例：義大利 1943-09 退出軸心後對德宣戰）（Tai 2026-11-26「好」）。
    /// </summary>
    public static async Task<IResult> Supplements(DateOnly? date, string? system, WorldLineDbContext db, CancellationToken ct)
    {
        if (date is not { } d)
            throw ApiError.BadRequest(ErrorCodes.ValidationFailed, "date 為必填（YYYY-MM-DD）。", "date");
        var sys = Mapping.RequireOneOf(system ?? CampSystems.Default, CampSystems.All, "system");
        var result = await SupplementsOnAsync(db, d, sys, ct);
        return ApiResults.Ok<IReadOnlyList<AlignmentSupplementDto>>(result);
    }

    internal static async Task<List<AlignmentSupplementDto>> SupplementsOnAsync(WorldLineDbContext db, DateOnly d, string sys, CancellationToken ct)
    {
        var period = await db.CampSystemPeriods.AsNoTracking().FirstOrDefaultAsync(p => p.System == sys, ct);
        if (period is null) return [];
        var bounds = await db.HistoricalEvents.AsNoTracking()
            .Where(e => (e.Id == period.StartEventId || e.Id == period.EndEventId) && e.RetractedAt == null)
            .ToDictionaryAsync(e => e.Id, e => e.Occurred.LowerBound, ct);
        if (!bounds.TryGetValue(period.StartEventId, out var warStart) || !bounds.TryGetValue(period.EndEventId, out var warEnd)) return [];
        if (d < warStart) return [];
        var until = d < warEnd ? d : warEnd;

        // 戰爭期間內、d 當日或之前、附引用、恰好兩個交戰方的 war 事件
        var bel = EventParticipantRoles.Belligerent;
        var events = await db.HistoricalEvents.AsNoTracking()
            .Where(e => e.RetractedAt == null && e.EventKind == "war"
                        && e.Occurred.LowerBound >= warStart && e.Occurred.LowerBound <= until
                        && db.EventCitations.Any(c => c.EventId == e.Id)
                        && db.EventParticipants.Count(p => p.EventId == e.Id && p.Role == bel) == 2)
            .ToListAsync(ct);
        if (events.Count == 0) return [];
        var eventIds = events.Select(e => e.Id).ToList();
        var pairs = (await db.EventParticipants.AsNoTracking()
                .Where(p => eventIds.Contains(p.EventId) && p.Role == bel)
                .Select(p => new { p.EventId, p.RegimeId })
                .ToListAsync(ct))
            .GroupBy(p => p.EventId).ToDictionary(g => g.Key, g => g.Select(p => p.RegimeId).ToArray());
        var regimeIds = pairs.Values.SelectMany(x => x).Distinct().ToList();
        var slices = await db.RegimeAlignments.AsNoTracking()
            .Where(a => a.RetractedAt == null && a.System == sys && regimeIds.Contains(a.RegimeId))
            .Select(a => new { a.RegimeId, a.Camp, a.ValidPeriod })
            .ToListAsync(ct);
        var mains = CampSystems.SidesOf[sys];
        bool Covers(NpgsqlRange<DateOnly> r, DateOnly x) =>
            (r.LowerBoundInfinite || (r.LowerBoundIsInclusive ? r.LowerBound <= x : r.LowerBound < x))
            && (r.UpperBoundInfinite || (r.UpperBoundIsInclusive ? x <= r.UpperBound : x < r.UpperBound));
        bool HasSliceOn(Guid regime, DateOnly x) => slices.Any(a => a.RegimeId == regime && Covers(a.ValidPeriod, x));
        // d 以前開始、d 當日已結束的切片，在事件日仍未結束（事件發生在切片結束以前）
        bool EndedSliceCovers(Guid regime, DateOnly on) => slices.Any(a => a.RegimeId == regime
            && !a.ValidPeriod.UpperBoundInfinite && !Covers(a.ValidPeriod, d)
            && (a.ValidPeriod.LowerBoundInfinite || a.ValidPeriod.LowerBound <= d)
            && (a.ValidPeriod.UpperBoundIsInclusive ? on <= a.ValidPeriod.UpperBound : on < a.ValidPeriod.UpperBound));
        string? MainCampOn(Guid regime, DateOnly x) =>
            slices.FirstOrDefault(a => a.RegimeId == regime && mains.Contains(a.Camp) && Covers(a.ValidPeriod, x))?.Camp;

        // 政權 → 依事件日排序的（事件, 顯示那一邊）
        var hits = new Dictionary<Guid, List<(HistoricalEvent Event, string Side)>>();
        foreach (var e in events.OrderBy(e => e.Occurred.LowerBound).ThenBy(e => e.Id))
        {
            if (!pairs.TryGetValue(e.Id, out var two) || two.Length != 2) continue;
            var on = e.Occurred.LowerBound;
            for (var i = 0; i < 2; i++)
            {
                var self = two[i];
                var other = two[1 - i];
                if (self == other || HasSliceOn(self, d) || EndedSliceCovers(self, on)) continue;
                var otherCamp = MainCampOn(other, on) ?? MainCampOn(other, d);
                if (otherCamp is null) continue;
                var side = mains.First(c => c != otherCamp);
                if (!hits.TryGetValue(self, out var list)) hits[self] = list = [];
                list.Add((e, side));
            }
        }
        if (hits.Count == 0) return [];
        var used = hits.Values.SelectMany(l => l.Select(h => h.Event)).DistinctBy(e => e.Id).ToList();
        var dtos = (await EventsEndpoints.ToDtosAsync(db, used, ct)).ToDictionary(x => x.Id);
        return hits
            .Select(kv =>
            {
                var side = kv.Value[^1].Side;
                var evs = kv.Value.Where(h => h.Side == side).Select(h => dtos[h.Event.Id])
                    .Select(x => new SupplementEventDto(x.Id, x.EventKind, x.Occurred, x.Summary, x.Participants ?? [], x.Citations ?? []))
                    .ToList();
                return new AlignmentSupplementDto(kv.Key, sys, side, evs);
            })
            .OrderBy(x => x.Events[0].Occurred.Start).ThenBy(x => x.RegimeId)
            .ToList();
    }

    /// <summary>列出政權的有效陣營切片。system（ww1｜ww2）選填：省略時回傳所有體系。</summary>
    public static async Task<IResult> List(Guid id, string? system, WorldLineDbContext db, CancellationToken ct)
    {
        if (system is not null) Mapping.RequireOneOf(system, CampSystems.All, "system");
        if (!await db.Regimes.AnyAsync(x => x.Id == id && x.RetractedAt == null, ct))
            throw ApiError.NotFound("政權");
        var rows = await db.RegimeAlignments.AsNoTracking()
            .Where(a => a.RegimeId == id && a.RetractedAt == null && (system == null || a.System == system))
            .ToListAsync(ct);
        var dtos = await ToDtosAsync(db, rows.OrderBy(a => a.System).ThenBy(a => a.ValidPeriod.LowerBound).ToList(), ct);
        return ApiResults.Ok<IReadOnlyList<RegimeAlignmentDto>>(dtos);
    }

    public static async Task<IResult> Create(Guid id, CreateRegimeAlignmentRequest req, WorldLineDbContext db, CancellationToken ct)
    {
        if (!await db.Regimes.AnyAsync(x => x.Id == id && x.RetractedAt == null, ct))
            throw ApiError.NotFound("政權");

        // 省略 system＝ww2（向下相容）；camp 必須屬於該體系
        var system = Mapping.RequireOneOf(req.System ?? CampSystems.Default, CampSystems.All, "system");
        var camp = Mapping.RequireOneOf(req.Camp, CampSystems.CampsOf[system], "camp");
        // 共同交戰必填站哪一邊；其他陣營不可填（憲法 §6，Tai 2026-11-24）
        string? side = null;
        if (camp == Camps.CoBelligerent)
            side = Mapping.RequireOneOf(req.Side, CampSystems.SidesOf[system], "side");
        else if (req.Side is not null)
            throw ApiError.BadRequest(ErrorCodes.ValidationFailed, "只有 camp = co_belligerent 時才填 side。", "side");
        if (req.ValidPeriod?.Start is null)
            throw ApiError.BadRequest(ErrorCodes.PeriodRequired, "validPeriod.start 為必填（正式加入日：條約簽署、宣戰或參戰日）；迄日未知可留空。", "validPeriod");
        var period = Mapping.Optional(req.ValidPeriod, "validPeriod")!.Value;

        if (req.BasisEventId is { } ev && !await db.HistoricalEvents.AnyAsync(x => x.Id == ev && x.RetractedAt == null, ct))
            throw ApiError.BadRequest(ErrorCodes.ValidationFailed, "basisEventId 指向的事件不存在。", "basisEventId");

        // 憲法 §6「陣營」：每段歸類都須附來源
        var citations = req.Citations ?? [];
        if (citations.Count == 0)
            throw ApiError.BadRequest(ErrorCodes.CitationRequired, "陣營切片必須附至少一筆來源引用（憲法 §6「陣營」）。", "citations");
        var sourceIds = citations.Select(c => c.SourceId).OfType<Guid>().Distinct().ToList();
        var sources = await db.Sources.AsNoTracking().Where(s => sourceIds.Contains(s.Id)).ToDictionaryAsync(s => s.Id, ct);
        var rows = new List<RegimeAlignmentCitation>();
        for (var i = 0; i < citations.Count; i++)
        {
            var c = citations[i];
            var f = $"citations[{i}]";
            if (c.SourceId is not { } sid || !sources.TryGetValue(sid, out var source))
                throw ApiError.BadRequest(ErrorCodes.CitationRequired, "引用的來源不存在。", $"{f}.sourceId");
            var role = Mapping.RequireOneOf(c.Role ?? CitationRoles.Primary, CitationRoles.All, $"{f}.role");
            if (string.IsNullOrWhiteSpace(c.Locator))
                throw ApiError.BadRequest(ErrorCodes.SourceNotQualified, "引用必須標出頁碼、文件號或條文（locator）。", $"{f}.locator");
            var note = Mapping.RequireText(c.EvidenceNote, $"{f}.evidenceNote");
            if (role == CitationRoles.Primary && CitationPolicy.WhyNotQualifiedAlignmentPrimary(source, c.Locator) is { } why)
                throw ApiError.BadRequest(ErrorCodes.SourceNotQualified, why, $"{f}.sourceId");
            rows.Add(new RegimeAlignmentCitation { SourceId = sid, Locator = c.Locator.Trim(), Role = role, EvidenceNote = note });
        }
        if (!rows.Any(r => r.Role == CitationRoles.Primary))
            throw ApiError.BadRequest(ErrorCodes.CitationRequired, "陣營切片至少要有一筆 role = primary 的引用。", "citations");
        if (rows.GroupBy(r => (r.SourceId, r.Locator)).Any(g => g.Count() > 1))
            throw ApiError.BadRequest(ErrorCodes.ValidationFailed, "同一來源與 locator 的引用重複。", "citations");

        // 同政權同體系的有效切片不可重疊（DB 另有 EXCLUDE 兜底）。先查，給出明確訊息。
        var overlap = await db.RegimeAlignments.AsNoTracking()
            .Where(a => a.RegimeId == id && a.System == system && a.RetractedAt == null && a.ValidPeriod.Overlaps(period))
            .Select(a => new { a.Id, a.Camp })
            .FirstOrDefaultAsync(ct);
        if (overlap is not null)
            throw new ApiError(StatusCodes.Status409Conflict, ErrorCodes.ConflictingOfficialVersion,
                $"此政權在重疊期間已有 {system} 體系的陣營切片（{overlap.Camp}，id {overlap.Id}）。陣營改變請先撤回或分段，不可重疊。");

        var a = new RegimeAlignment
        {
            Id = Guid.CreateVersion7(),
            RegimeId = id,
            System = system,
            Camp = camp,
            Side = side,
            ValidPeriod = period,
            BasisEventId = req.BasisEventId,
            Note = Mapping.OptionalLocalized(req.Note, "note"),
            Citations = rows,
        };
        db.RegimeAlignments.Add(a);
        await db.SaveChangesAsync(ct); // 切片與引用同一 transaction
        var dto = (await ToDtosAsync(db, [a], ct)).Single();
        return ApiResults.Created($"/api/v1/regimes/{id}/alignments/{a.Id}", dto);
    }

    /// <summary>指定日期、指定體系各政權有效的陣營切片（給 GET /control、主權圖層用）。沒有切片的政權不在結果內。</summary>
    internal static async Task<Dictionary<Guid, RegimeAlignmentDto>> ActiveOnAsync(
        WorldLineDbContext db, IReadOnlyCollection<Guid> regimeIds, DateOnly d, string system, CancellationToken ct)
    {
        if (regimeIds.Count == 0) return [];
        var rows = await db.RegimeAlignments.AsNoTracking()
            .Where(a => a.RetractedAt == null && a.System == system && regimeIds.Contains(a.RegimeId) && a.ValidPeriod.Contains(d))
            .ToListAsync(ct);
        var dtos = await ToDtosAsync(db, rows, ct);
        // EXCLUDE 保證同政權同體系同日最多一筆
        return dtos.ToDictionary(x => x.RegimeId);
    }

    private static async Task<List<RegimeAlignmentDto>> ToDtosAsync(WorldLineDbContext db, List<RegimeAlignment> rows, CancellationToken ct)
    {
        var ids = rows.Select(r => r.Id).ToList();
        var cites = (await (
                from c in db.RegimeAlignmentCitations.AsNoTracking()
                join s in db.Sources on c.SourceId equals s.Id
                where ids.Contains(c.RegimeAlignmentId)
                orderby c.Role, s.Title, c.Locator
                select new { c.RegimeAlignmentId, Dto = new CitationDto(s.Id, s.Title, s.Publisher, s.LicenseCode, c.Locator, c.Role, c.EvidenceNote) })
            .ToListAsync(ct))
            .ToLookup(x => x.RegimeAlignmentId, x => x.Dto);
        return rows.Select(a => new RegimeAlignmentDto(
            a.Id, a.RegimeId, a.System, a.Camp, Mapping.ToDto((NpgsqlRange<DateOnly>?)a.ValidPeriod)!, a.BasisEventId,
            Mapping.ReadLocalizedOrNull(a.Note), cites[a.Id].ToList(), a.Side)).ToList();
    }
}
