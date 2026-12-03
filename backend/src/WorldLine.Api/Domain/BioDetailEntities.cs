using NpgsqlTypes;

namespace WorldLine.Api.Domain;

/// <summary>
/// B3 分段生平（ARCHITECTURE §16.2、§16.3、§16.4，2026-11-11；Tai 同意六張新表）。
/// 地圖時間軸不讀這些表（T6）；overlay／GET /leaders 不含段落、經歷、角色。I5 trigger 與部分唯一索引在 migration 建立。
/// </summary>
public abstract class BioDetailCitationBase
{
    public Guid Id { get; set; }
    public Guid SourceId { get; set; }
    public string Locator { get; set; } = "";
    public string Quote { get; set; } = "";
    public string? QuoteLang { get; set; }
    public string? EvidenceNote { get; set; }
    public DateOnly AccessedOn { get; set; }
    /// <summary>來源等級 A｜B；NULL＝未評等。</summary>
    public string? Grade { get; set; }
    public string? DatePrecision { get; set; }
    /// <summary>選填句序區間；本批全空（seed 的字串 claimSpan 併入 EvidenceNote）。</summary>
    public NpgsqlRange<int>? ClaimSpan { get; set; }
    public string? PolicyVersion { get; set; }
    public DateTimeOffset? RetractedAt { get; set; }
    public string? RetractionReason { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
}

/// <summary>生平段落（leader_bio_paragraphs）。同 bio 有效列內 ord 唯一。</summary>
public sealed class LeaderBioParagraph
{
    public Guid Id { get; set; }
    public Guid BioId { get; set; }
    public int Ord { get; set; }
    /// <summary>半開；整段無法定期間才 NULL；上界缺＝無界。</summary>
    public NpgsqlRange<DateOnly>? Period { get; set; }
    public string? PeriodStartPrecision { get; set; }
    public string? PeriodEndPrecision { get; set; }
    /// <summary>jsonb 物件（zh-Hant／en）。</summary>
    public string? Heading { get; set; }
    /// <summary>jsonb 物件（zh-Hant／en）；字數上限只在寫入層檢查。</summary>
    public string Body { get; set; } = "{}";
    public Guid[]? RelatedRecordIds { get; set; }
    public Guid? SupersededBy { get; set; }
    public DateTimeOffset? RetractedAt { get; set; }
    public string? RetractionReason { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public int Version { get; set; }
}

public sealed class LeaderBioParagraphCitation : BioDetailCitationBase
{
    public Guid ParagraphId { get; set; }
}

/// <summary>經歷（person_positions）：只供詳情「經歷」區，不決定出卡。元首／首腦／實質領導種類走 person_roles。</summary>
public sealed class PersonPosition
{
    public Guid Id { get; set; }
    public Guid BioId { get; set; }
    public string SeedKey { get; set; } = "";
    public Guid? RegimeId { get; set; }
    public string? Organization { get; set; }
    public string Title { get; set; } = "{}";
    public string PositionKind { get; set; } = "";
    public NpgsqlRange<DateOnly> Period { get; set; }
    public string? StartPrecision { get; set; }
    public string? EndPrecision { get; set; }
    public string? Note { get; set; }
    public Guid? SupersededBy { get; set; }
    public DateTimeOffset? RetractedAt { get; set; }
    public string? RetractionReason { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public int Version { get; set; }
}

public sealed class PersonPositionCitation : BioDetailCitationBase
{
    public Guid PositionId { get; set; }
}

/// <summary>角色（person_roles）：元首／首腦／實質領導／閣員。不是地圖出卡資料（T13 未決，leader_records 不變）。</summary>
public sealed class PersonRole
{
    public Guid Id { get; set; }
    public Guid BioId { get; set; }
    public string SeedKey { get; set; } = "";
    public Guid? RegimeId { get; set; }
    public string? Organization { get; set; }
    public string Title { get; set; } = "{}";
    public string RoleKind { get; set; } = "";
    public NpgsqlRange<DateOnly> Period { get; set; }
    public string? StartPrecision { get; set; }
    public string? EndPrecision { get; set; }
    public bool Acting { get; set; }
    public string? T14Rule { get; set; }
    public string? Note { get; set; }
    public Guid? SupersededBy { get; set; }
    public DateTimeOffset? RetractedAt { get; set; }
    public string? RetractionReason { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public int Version { get; set; }
}

public sealed class PersonRoleCitation : BioDetailCitationBase
{
    public Guid RoleId { get; set; }
}

/// <summary>
/// 生平 C 級補充區（leader_bio_supplement_c；docs/source-rules.md §2「C 級補充區」，Tai 2026-11-18；入庫與顯示 Tai 2026-12-03）。
/// A／B 用盡時才用 Wikipedia（只限 supplementCOnlyHosts）補到最低篇幅與起迄日；不進 sources 表、不當主內容出處；
/// 日期一律待查證；前端顯示時標「未查證・維基百科補充」。I5 trigger 在 migration 建立（不可 DELETE、撤回不可撤銷）。
/// </summary>
public sealed class LeaderBioSupplementC
{
    public const string DisplayFlag = "未查證・維基百科補充";
    public Guid Id { get; set; }
    public Guid BioId { get; set; }
    /// <summary>clause（補篇幅的子句）｜date（起迄日，一律待查證）。</summary>
    public string Kind { get; set; } = "";
    /// <summary>paragraph:length、position:&lt;seedKey&gt;.start|end、role:&lt;seedKey&gt;.start|end。</summary>
    public string Target { get; set; } = "";
    /// <summary>子句文字 jsonb {"zh-Hant","en"}；date 為 NULL。</summary>
    public string? Text { get; set; }
    public DateOnly? Value { get; set; }
    public string? ValuePrecision { get; set; }
    public string Url { get; set; } = "";
    public string WikiLang { get; set; } = "";
    public string Quote { get; set; } = "";
    public string? QuoteLang { get; set; }
    public string Locator { get; set; } = "";
    public DateOnly AccessedOn { get; set; }
    /// <summary>seed 的 cKey＋順序，重跑時用來判斷同一條。</summary>
    public string SeedKey { get; set; } = "";
    public DateTimeOffset? RetractedAt { get; set; }
    public string? RetractionReason { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
}
