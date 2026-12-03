using System.Text.Json;

namespace WorldLine.Contracts;

// PRD §7：日期一律 YYYY-MM-DD；區間為半開 [start, end)。
// LocalizedText（PRD §6.1-3，Q8 待拍板）：{"zh-Hant": "...", "en": "..."}，第一階段只接受這兩個 key。
// 幾何一律 GeoJSON（WGS84）；以 JsonElement 傳遞，Contracts 不依賴 NetTopologySuite。

/// <summary>半開區間 [start, end)。</summary>
public sealed record DatePeriodDto(DateOnly? Start, DateOnly? End);

/// <summary>回應用的時間區間：主區間＋起訖不確定範圍（PRD §7）。</summary>
public sealed record IntervalDto(DateOnly Start, DateOnly End, DatePeriodDto? StartUncertainty = null, DatePeriodDto? EndUncertainty = null);

// ───────────── 來源（R7） ─────────────
public sealed record CreateSourceRequest(
    string? SourceKind, string? Title, string? Publisher, string? Authors = null, string? PublishedText = null,
    string? LicenseCode = null, string? LicenseEvidenceUrl = null, string? Url = null, string? ArchiveUrl = null,
    string? LocalCopyPath = null, string? CatalogId = null, string? Note = null,
    string? Grade = null, string? GradeBasis = null, string? Family = null);

/// <summary>grade：來源等級 A｜B｜C｜X，null＝尚未評等；family：來源家族，同家族只算一個獨立來源（docs/source-rules.md）。</summary>
public sealed record SourceDto(
    Guid Id, string SourceKind, string Title, string Publisher, string? Authors, string? PublishedText,
    string? LicenseCode, string? LicenseEvidenceUrl, string? Url, string? ArchiveUrl, string? LocalCopyPath,
    string? CatalogId, string? Note, string? Grade = null, string? GradeBasis = null, string? Family = null);

// ───────────── 政權（I2、I4、R4） ─────────────
public sealed record RegimeNameInput(
    string? NameKind, string? OriginalText, string? OriginalLang, IReadOnlyDictionary<string, string>? Display,
    Guid? ObserverRegimeId = null, DatePeriodDto? ValidPeriod = null, bool IsPrimary = false);

public sealed record CreateRegimeRequest(string? Slug, string? WikidataQid, IReadOnlyList<RegimeNameInput>? Names);

public sealed record RegimeNameDto(
    Guid Id, string NameKind, string OriginalText, string OriginalLang, IReadOnlyDictionary<string, string> Display,
    Guid? ObserverRegimeId, DatePeriodDto? ValidPeriod, bool IsPrimary);

public sealed record RegimeDto(Guid Id, string Slug, string? WikidataQid, IReadOnlyList<RegimeNameDto> Names);

// ───────────── 戰區與史料快照（§9） ─────────────
public sealed record CreateTheaterRequest(string? Code, IReadOnlyDictionary<string, string>? Name, JsonElement? Extent = null);

public sealed record TheaterDto(Guid Id, string Code, IReadOnlyDictionary<string, string> Name);

public sealed record CreateControlSnapshotRequest(
    Guid? TheaterId, DateOnly? AsOf, string? Attestation = null, DatePeriodDto? AttestedPeriod = null,
    IReadOnlyDictionary<string, string>? AsOfNote = null, IReadOnlyDictionary<string, string>? Title = null);

public sealed record ControlSnapshotDto(
    Guid Id, Guid TheaterId, DateOnly AsOf, string Attestation, DatePeriodDto? AttestedPeriod,
    IReadOnlyDictionary<string, string>? AsOfNote, IReadOnlyDictionary<string, string>? Title);

// ───────────── 控制軸（R6、I1、I3、I6、R7） ─────────────
public sealed record CitationInput(Guid? SourceId, string? Locator, string? Role, string? EvidenceNote);

public sealed record CreateControlRecordRequest(
    Guid? ControllerRegimeId, Guid? SnapshotId, string? ControlType, DatePeriodDto? ValidPeriod, JsonElement? Geometry,
    IReadOnlyList<CitationInput>? Citations, Guid? PatronRegimeId = null,
    DatePeriodDto? StartUncertainty = null, DatePeriodDto? EndUncertainty = null, bool IsDisputed = false);

public sealed record ControlRecordCreatedDto(Guid ControlRecordId, Guid VersionId);

/// <summary>addedAt／additionNote：只有事後追加（POST /events/{id}/citations）的事件引用才有；其餘為 null。</summary>
public sealed record CitationDto(
    Guid SourceId, string SourceTitle, string Publisher, string? LicenseCode, string Locator, string Role, string EvidenceNote,
    string? Grade = null, DateTimeOffset? AddedAt = null, IReadOnlyDictionary<string, string>? AdditionNote = null);

/// <summary>
/// <c>controllerAlignment</c>：控制方在該日期的陣營切片（憲法 §6「陣營」），附引用；
/// 沒有陣營資料時為 null，前端顯示「陣營未建置」，不自行推定。
/// </summary>
public sealed record ControlFeatureProperties(
    Guid ControlRecordId, Guid VersionId, Guid ControllerRegimeId, string ControlType, Guid? PatronRegimeId,
    string TheaterCode, Guid SnapshotId, bool IsDisputed, IntervalDto ValidPeriod, IReadOnlyList<CitationDto> Citations,
    RegimeAlignmentDto? ControllerAlignment = null, IReadOnlyList<SupplementEventDto>? ControllerSupplements = null);

/// <summary>
/// 陣營「補充」（使用者 2026-10-31 拍板：陣營以最嚴謹的正式文件為主，其他有紀錄者只作補充）：
/// 控制方在該日之前參與、且附引用的事件（宣戰、承認等）。不改變陣營判定，前端標「補充」。實作為 AI 提案・待拍板。
/// </summary>
public sealed record SupplementEventDto(
    Guid EventId, string EventKind, DatePeriodDto Occurred, IReadOnlyDictionary<string, string>? Summary,
    IReadOnlyList<EventParticipantDto> Participants, IReadOnlyList<CitationDto> Citations);

public sealed record ControlFeature(Guid Id, JsonElement Geometry, ControlFeatureProperties Properties)
{
    public string Type => "Feature";
}

public sealed record ControlFeatureCollection(IReadOnlyList<ControlFeature> Features)
{
    public string Type => "FeatureCollection";
}

public sealed record SnapshotRefDto(Guid Id, DateOnly AsOf);

/// <summary>
/// 戰區在該日期的狀態（PRD §6.7）：<c>attested</c>（史料）、<c>interpolated</c>（兩快照之間，推估）。
/// <c>outside</c>（早於第一個或晚於最後一個快照）PRD Story 3 尚為 TODO，暫以此值如實回報，待拍板。
/// </summary>
public sealed record TheaterStateDto(
    string TheaterCode, string State, SnapshotRefDto? AttestingSnapshot, SnapshotRefDto? PrevSnapshot, SnapshotRefDto? NextSnapshot);

/// <summary>
/// <c>coverageNotes</c>：該日有效的涵蓋備註（R9「控制資料缺」及原因，PRD §6.4 選項 C）。
/// 戰區範圍與 reference_land 尚未建置，暫以備註幾何直接呈現缺口（2026-10-31 實作，AI 提案・待拍板）。
/// </summary>
public sealed record ControlMapDto(
    DateOnly Date, ControlFeatureCollection FeatureCollection, IReadOnlyList<TheaterStateDto> Theaters,
    IReadOnlyList<CoverageNoteDto>? CoverageNotes = null);

// ───────────── 控制資料缺（R9、PRD §6.3 control_coverage_notes） ─────────────
/// <summary>reason：no_qualified_source（已調查、無合格來源）| not_yet_digitized（尚未建置／地圖沒畫到）。期間兩端有界。</summary>
public sealed record CreateCoverageNoteRequest(
    Guid? TheaterId, JsonElement? Geometry, DatePeriodDto? ValidPeriod, string? Reason,
    IReadOnlyDictionary<string, string>? Note = null, string? ResearchRef = null);

public sealed record CoverageNoteDto(
    Guid Id, Guid? TheaterId, JsonElement Geometry, DatePeriodDto ValidPeriod, string Reason,
    IReadOnlyDictionary<string, string>? Note, string? ResearchRef);

// ───────────── 時間軸 ─────────────
public sealed record SnapshotSourceDto(Guid SourceId, string Title, string Locator);

/// <summary>時間軸資料範圍：未撤回事件的最早／最晚發生日（前端據此把時間軸往前延伸到 1937 以前，WW1 試驗）。</summary>
public sealed record TimelineExtentDto(DateOnly? EarliestEvent, DateOnly? LatestEvent);

/// <summary>
/// 主權／衝突圖層的變動點（各紀錄有效期間的起訖日，遞增）。兩個相鄰變動點之間每天的 /sovereignty、/conflicts 結果相同；
/// 前端據此判斷換日期是否需要重新載入、播放時預先載入下一段。Version 在任何寫入後改變。
/// ControlPoints：控制區（/control）的變動點，另成一組（控制區的日期條件與主權不同；移植自 992baba）。
/// </summary>
public sealed record TimelineChangePointsDto(long Version, IReadOnlyList<DateOnly> Points, IReadOnlyList<DateOnly> ControlPoints);

public sealed record TimelineSnapshotDto(
    Guid Id, string TheaterCode, DateOnly AsOf, string Attestation, DatePeriodDto? AttestedPeriod,
    IReadOnlyDictionary<string, string>? Title, IReadOnlyList<SnapshotSourceDto> PrimarySources);

// ───────────── 持續關係（§6「政權間互動」(2)） ─────────────
/// <summary>patron_puppet 方向：regimeA＝扶植方、regimeB＝傀儡（Tai 2026-10-28：與控制紀錄的 patronRegimeId 並存）。</summary>
public sealed record CreateRegimeRelationRequest(
    Guid? RegimeAId, Guid? RegimeBId, string? RelationType, DatePeriodDto? ValidPeriod,
    DatePeriodDto? StartUncertainty = null, DatePeriodDto? EndUncertainty = null,
    IReadOnlyDictionary<string, string>? Note = null);

public sealed record RegimeRelationDto(
    Guid Id, Guid RegimeAId, Guid RegimeBId, string RelationType, DatePeriodDto ValidPeriod,
    DatePeriodDto? StartUncertainty, DatePeriodDto? EndUncertainty, IReadOnlyDictionary<string, string>? Note);

/// <summary>聚焦政權在某日的持續關係。<c>role</c>：patron／puppet（patron_puppet）或 party（其他關係）。</summary>
public sealed record RegimeInteractionDto(Guid CounterpartRegimeId, string Role, RegimeRelationDto Relation);

/// <summary>聚焦面板資料（PRD §7.1）。離散事件需 event_participants，尚未建置，暫不回傳。</summary>
public sealed record RegimeInteractionsDto(Guid RegimeId, DateOnly Date, IReadOnlyList<RegimeInteractionDto> Relations);

// ───────────── 事件（R8、§9） ─────────────
/// <summary>
/// occurred 為事件發生地的「當地日期」（半開區間）；timeNote 為選填多語時間備註
/// （例：「東京時間 12 月 8 日」）。Tai 2026-10-28 修正：不記時區欄位。
/// </summary>
public sealed record CreateEventRequest(
    string? EventKind, DatePeriodDto? Occurred, string? DatePrecision,
    IReadOnlyDictionary<string, string>? TimeNote = null,
    IReadOnlyDictionary<string, string>? Summary = null, Guid? ParentEventId = null, JsonElement? Location = null,
    IReadOnlyList<EventParticipantInput>? Participants = null, IReadOnlyList<EventCitationInput>? Citations = null);

/// <summary>事件參與方（PRD §6.3 event_participants）。role：belligerent | signatory | perpetrator | other（清單待拍板）。</summary>
public sealed record EventParticipantInput(Guid? RegimeId, string? Role);

/// <summary>事件引用（PRD §6.3 event_citations）：來源＋locator（頁碼、文件號）＋審查依據。</summary>
/// <summary>grade／gradeBasis：這一份被引用文件的等級 A｜B｜C 與依據（可不填；填了優先於來源整冊的等級，docs/source-rules.md §2）。</summary>
public sealed record EventCitationInput(Guid? SourceId, string? Locator, string? EvidenceNote, string? Grade = null, string? GradeBasis = null);

/// <summary>addedAt／additionNote：事後追加（方案 A）的參與方才有；隨事件寫入的為 null。</summary>
public sealed record EventParticipantDto(Guid RegimeId, string Role, DateTimeOffset? AddedAt = null, IReadOnlyDictionary<string, string>? AdditionNote = null);

/// <summary>
/// 事後追加事件參與方（方案 A，Tai 2026-10-31）：只新增、不改不刪原有參與方；note 為追加理由（多語，必填）。
/// 事件本身與引用不變；要改事件內容仍走撤回再新增。
/// </summary>
public sealed record AppendEventParticipantRequest(Guid? RegimeId, string? Role, IReadOnlyDictionary<string, string>? Note);

/// <summary>
/// 事後追加事件引用（Tai 2026-11-25，比照 AppendEventParticipantRequest）：只新增、不改不刪原有引用；
/// 檢查同建立事件時的引用（來源存在、locator 必填、授權在允許清單、evidenceNote 必填；grade A｜B｜C 選填，填了要附 gradeBasis）。
/// note 為追加理由（多語，必填）。事件本身與參與方不變。
/// </summary>
public sealed record AppendEventCitationRequest(
    Guid? SourceId, string? Locator, string? EvidenceNote, string? Grade, string? GradeBasis, IReadOnlyDictionary<string, string>? Note);

public sealed record EventDto(
    Guid Id, string EventKind, Guid? ParentEventId, IReadOnlyDictionary<string, string>? Summary,
    DatePeriodDto Occurred, string DatePrecision, IReadOnlyDictionary<string, string>? TimeNote,
    JsonElement? Location, IReadOnlyList<EventParticipantDto>? Participants = null, IReadOnlyList<CitationDto>? Citations = null);

// ───────────── 陣營（憲法 §6「陣營」、PRD §6.3 regime_alignments） ─────────────
/// <summary>
/// 新增陣營切片。system：陣營體系 ww1 | ww2；<b>省略時預設 ww2</b>（向下相容既有呼叫端）。
/// camp 必須屬於該體系：ww1 為 entente | central | co_belligerent | neutral；ww2 為 axis | allies | co_belligerent | neutral。
/// 同一政權在同一體系的有效切片不可重疊（409），不同體系互不影響。
/// side：只在 camp = co_belligerent 時必填，寫站哪一邊（ww1 為 entente | central；ww2 為 axis | allies）；其他陣營不可填。
/// validPeriod.start 必填（正式加入日），迄日未知可留空。
/// citations 至少一筆 role = primary（有 locator、授權在允許清單）。basisEventId 選填（依據事件）。
/// </summary>
public sealed record CreateRegimeAlignmentRequest(
    string? Camp, DatePeriodDto? ValidPeriod, IReadOnlyList<CitationInput>? Citations,
    Guid? BasisEventId = null, IReadOnlyDictionary<string, string>? Note = null, string? System = null, string? Side = null);

/// <summary>陣營切片。system：陣營體系（ww1 | ww2）。side：共同交戰站哪一邊（其他陣營為 null）。validPeriod 為半開區間 [start, end)；end 為 null 表示迄日未定（不推測）。</summary>
/// <summary>
/// 陣營體系的戰爭期間（陣營視角時間軸用）：start／end 取自起訖事件的日期（含首尾兩天）；
/// bothCampsFrom＝該體系兩大陣營都至少有一筆有效正式切片的第一天（沒有則 null）。
/// </summary>
public sealed record CampSystemDto(string System, DateOnly Start, DateOnly End, Guid StartEventId, Guid EndEventId, DateOnly? BothCampsFrom);

/// <summary>
/// 陣營視角的補充（憲法 §6「陣營」：參戰日只作補充，不構成陣營歸類）：政權在該日、該體系沒有陣營切片，
/// 但已在戰爭期間內與某一大陣營的成員交戰。side＝地圖以哪一邊的淡色斜線呈現（交戰對手陣營的對立陣營）；
/// events＝依據的交戰事件（附引用）。這不是陣營切片。
/// </summary>
public sealed record AlignmentSupplementDto(Guid RegimeId, string System, string Side, IReadOnlyList<SupplementEventDto> Events);

public sealed record RegimeAlignmentDto(
    Guid Id, Guid RegimeId, string System, string Camp, DatePeriodDto ValidPeriod, Guid? BasisEventId,
    IReadOnlyDictionary<string, string>? Note, IReadOnlyList<CitationDto> Citations, string? Side = null);

/// <summary>撤回（I5：不硬刪，只寫一次撤回時間與原因）。</summary>
public sealed record RetractionRequest(string? Reason);

public sealed record RetractionDto(Guid Id, DateTimeOffset RetractedAt, string Reason);

/// <summary>
/// 替主權紀錄本身附引文（docs/source-rules.md D5）：支持「這段期間的疆界是這樣」的出處，例如當時地圖集的圖版、劃界條約。
/// grade：被引用那一份文件的等級 A｜B｜C；gradeBasis：評等依據；evidenceNote：這份出處怎麼支持這段疆界。
/// </summary>
public sealed record CreateSovereigntyRecordCitationRequest(Guid? SourceId, string? Locator, string? EvidenceNote, string? Grade, string? GradeBasis);

// ───────────── 主權圖層（法理國界；2026-10-31 試驗 feature/borders-1938-1940，AI 提案・待拍板） ─────────────
/// <summary>
/// 新增主權紀錄。validPeriod.start 必填，迄日未知可留空。geometrySourceId 必須是授權在允許清單的資料集來源；
/// geometryLicense 為此筆幾何的授權（cc0／cc_by…），cc_by／cc_by_sa 必須附 attribution。
/// </summary>
public sealed record CreateSovereigntyRecordRequest(
    Guid? RegimeId, JsonElement? Geometry, DatePeriodDto? ValidPeriod, string? LayerStatus,
    Guid? GeometrySourceId, string? GeometryLocator, string? GeometryLicense, string? Attribution = null,
    Guid? StartEventId = null, Guid? EndEventId = null,
    long? OhmRelationId = null, int? OhmVersion = null, DateTimeOffset? OhmFetchedAt = null,
    string? OhmStartRaw = null, string? OhmEndRaw = null,
    JsonElement? Provenance = null, IReadOnlyDictionary<string, string>? Note = null);

public sealed record SovereigntyRecordDto(
    Guid Id, Guid RegimeId, DatePeriodDto ValidPeriod, string LayerStatus, Guid? StartEventId, Guid? EndEventId,
    Guid GeometrySourceId, string GeometryLocator, string GeometryLicense, string? Attribution,
    long? OhmRelationId, int? OhmVersion, DateTimeOffset? OhmFetchedAt);

/// <summary>疆界變動事件摘要。verification：verified（有合格引用）| pending（待查證：尚無合格引用）。</summary>
public sealed record SovereigntyEventRefDto(
    Guid Id, string EventKind, DatePeriodDto Occurred, IReadOnlyDictionary<string, string>? Summary,
    string Verification, IReadOnlyList<CitationDto> Citations);

/// <summary>
/// 政權相關事件（政權面板的「事件」時間線）：事件結構同主權卡起訖事件（沒有引用＝待查證）；
/// roles＝此政權與事件的關係：參與方角色（belligerent／signatory／other…），或 border_start／border_end（此政權某段國界的起訖變動）。
/// </summary>
public sealed record RegimeEventDto(
    Guid Id, string EventKind, DatePeriodDto Occurred, IReadOnlyDictionary<string, string>? Summary,
    string Verification, IReadOnlyList<CitationDto> Citations, IReadOnlyList<string> Roles,
    IReadOnlyList<ParticipantAdditionDto>? Additions = null);

/// <summary>此政權在該事件中「事後追加」（方案 A）的參與紀錄：角色、追加時間、理由；隨事件寫入的參與方不列。</summary>
public sealed record ParticipantAdditionDto(string Role, DateTimeOffset AddedAt, IReadOnlyDictionary<string, string>? Note);

/// <summary>幾何出處：來源（資料集）＋locator（關係 id／版本）＋此筆幾何授權與署名。</summary>
public sealed record GeometryProvenanceDto(
    Guid SourceId, string SourceTitle, string Publisher, string? SourceLicenseCode, string Locator,
    string GeometryLicense, string? Attribution, long? OhmRelationId, int? OhmVersion, DateTimeOffset? OhmFetchedAt,
    string? OhmStartRaw, string? OhmEndRaw, JsonElement? Flags);

/// <summary>
/// 主權圖層要素屬性。地圖依 regimeSlug 上色（一個政權一種顏色）；陣營只作補充（regimeAlignment），不決定填色。
/// confidence：這筆國界的可信程度 verified｜needs_check（docs/source-rules.md §5，取自 v_record_confidence）；
/// confidenceBasis：依據。start_event_*＝依起始事件的出處（接續前一筆、形狀相同的紀錄沿用前一筆的）；baseline＝1908 起點時既有；
/// startDatePrecision：起始日能由出處確定到的精度 month｜year（null＝到日，或尚未標示）。record_citation_*＝依這筆國界自己的引文（recordCitations）；new_no_event＝新出現但沒有事件；change_no_event＝疆界有變但沒有事件；minor_revision_no_event＝形狀細微差異未確認；dataset_only＝尚未判定來歷。
/// </summary>
public sealed record SovereigntyFeatureProperties(
    Guid RecordId, Guid RegimeId, string RegimeSlug, string LayerStatus, DatePeriodDto ValidPeriod,
    SovereigntyEventRefDto? StartEvent, SovereigntyEventRefDto? EndEvent, GeometryProvenanceDto Geometry,
    IReadOnlyDictionary<string, string>? Note, RegimeAlignmentDto? RegimeAlignment = null, OccupationRefDto? Occupation = null,
    string? Confidence = null, string? ConfidenceBasis = null, IReadOnlyList<CitationDto>? RecordCitations = null,
    string? StartDatePrecision = null, IReadOnlyList<SovereigntyDisputeDto>? Disputes = null);

/// <summary>
/// 主權爭議（憲法 R6、I3）：同一塊地有不只一方主張。summary＝爭議點；claims＝各方的主張。
/// 系統不裁判誰對。掛在主權紀錄上回傳時，claims 含這筆紀錄自己那一方與其他各方。
/// kind：contested＝各方爭奪同一塊地（畫面標「主權爭議」）；layered＝名義上的宗主權與實際治理並存（畫面標「主權並存」）。
/// </summary>
public sealed record SovereigntyDisputeDto(
    Guid Id, string Slug, IReadOnlyDictionary<string, string> Summary, IReadOnlyList<SovereigntyDisputeClaimDto> Claims, string Kind = "contested");

/// <summary>
/// 爭議裡某一方的主張。recordId＝畫出這一方主張範圍的主權紀錄；null＝這一方的主張查無出處，沒有畫範圍。
/// position＝主張什麼、誰承認。effective＝當時實際生效的是不是這一方（null＝未判定或本身有爭議）。
/// </summary>
public sealed record SovereigntyDisputeClaimDto(
    Guid ClaimantRegimeId, string ClaimantRegimeSlug, Guid? RecordId, IReadOnlyDictionary<string, string> Position, bool? Effective);

/// <summary>新增主權爭議：slug、爭議點（多語）、至少兩方的主張。同一方跨好幾筆前後相接的主權紀錄時，每筆紀錄各給一列。</summary>
public sealed record CreateSovereigntyDisputeRequest(
    string? Slug, IReadOnlyDictionary<string, string>? Summary, IReadOnlyList<CreateSovereigntyDisputeClaimRequest>? Claims, string? Kind = null);

public sealed record CreateSovereigntyDisputeClaimRequest(
    Guid? ClaimantRegimeId, Guid? RecordId, IReadOnlyDictionary<string, string>? Position, bool? Effective = null);

/// <summary>
/// 佔領歸屬（主權圖層依佔領國上色）。controlKind：annexed（併入，最深）| civil_administration（帝國專員／總督轄區，中等）|
/// military_administration（軍事管理，最淺）。verification：依據事件有引用＝verified，否則 pending（待查證）。
/// coOccupied＝共同佔領但缺分區幾何，只記主要佔領方。
/// </summary>
public sealed record OccupationRefDto(
    Guid Id, Guid OccupierRegimeId, string OccupierSlug, string ControlKind, bool CoOccupied, DatePeriodDto ValidPeriod,
    SovereigntyEventRefDto? BasisEvent, string Verification, IReadOnlyDictionary<string, string>? Note);

/// <summary>新增佔領歸屬（依被佔領政權＋期間；同政權有效期間不可重疊）。</summary>
public sealed record CreateOccupationAttributionRequest(
    Guid? OccupiedRegimeId, Guid? OccupierRegimeId, string? ControlKind, DatePeriodDto? ValidPeriod,
    Guid? BasisEventId = null, bool? CoOccupied = null, IReadOnlyDictionary<string, string>? Note = null);

public sealed record OccupationAttributionDto(
    Guid Id, Guid OccupiedRegimeId, Guid OccupierRegimeId, string ControlKind, DatePeriodDto ValidPeriod,
    Guid? BasisEventId, bool CoOccupied, IReadOnlyDictionary<string, string>? Note);

public sealed record SovereigntyFeature(Guid Id, JsonElement Geometry, SovereigntyFeatureProperties Properties)
{
    public string Type => "Feature";
}

public sealed record SovereigntyFeatureCollection(IReadOnlyList<SovereigntyFeature> Features)
{
    public string Type => "FeatureCollection";
}

public sealed record SovereigntyMapDto(DateOnly Date, SovereigntyFeatureCollection FeatureCollection);

/// <summary>GET /sovereignty/dispute-zones?date=：當天各筆主權爭議的重疊範圍；沒有爭議時 features 為空。</summary>
public sealed record DisputeZonesDto(DateOnly Date, DisputeZoneCollection FeatureCollection);

/// <summary>主權爭議在地圖上的範圍：各方主張紀錄互相重疊的部分。只有一方畫得出範圍的爭議沒有 zone。</summary>
public sealed record DisputeZoneProperties(Guid DisputeId, string Slug, IReadOnlyDictionary<string, string> Summary, IReadOnlyList<string> ClaimantRegimeSlugs);

public sealed record DisputeZoneFeature(Guid Id, JsonElement Geometry, DisputeZoneProperties Properties)
{
    public string Type => "Feature";
}

public sealed record DisputeZoneCollection(IReadOnlyList<DisputeZoneFeature> Features)
{
    public string Type => "FeatureCollection";
}

// ───────────── 衝突圖示（交叉雙劍；2026-10-31 試驗 feature/borders-1938-1940，AI 提案・待拍板） ─────────────
/// <summary>
/// 新增衝突。regimeAId／regimeBId＝交戰雙方；startEventId（開戰事件）必填，endEventId（停戰／投降）可空。
/// 顯示期間由事件推得：[開戰日, 結束日 + 1)。location＝圖示位置（GeoJSON Point），locationMethod 說明位置怎麼算的。
/// </summary>
public sealed record CreateConflictRecordRequest(
    Guid? RegimeAId, Guid? RegimeBId, Guid? StartEventId, Guid? EndEventId,
    JsonElement? Location, string? LocationMethod, IReadOnlyDictionary<string, string>? Note = null);

public sealed record ConflictRecordDto(
    Guid Id, Guid RegimeAId, Guid RegimeBId, Guid StartEventId, Guid? EndEventId, DatePeriodDto ValidPeriod,
    JsonElement Location, string LocationMethod);

/// <summary>衝突圖示屬性：起訖事件與主權卡同一結構（事件名稱、日期、查證狀態、出處）。</summary>
public sealed record ConflictFeatureProperties(
    Guid RecordId, Guid RegimeAId, string RegimeASlug, Guid RegimeBId, string RegimeBSlug, DatePeriodDto ValidPeriod,
    SovereigntyEventRefDto StartEvent, SovereigntyEventRefDto? EndEvent, string LocationMethod,
    IReadOnlyDictionary<string, string>? Note, bool? Adjacent = null, ConflictArcDto? Arc = null);

/// <summary>
/// 遠距交戰虛線弧（Tai 2026-10-31）：當日雙方「控制範圍」（自身主權紀錄＋以其為佔領方的佔領區）不相接時才有；
/// from／to＝雙方當日主權紀錄的 ST_PointOnSurface（[經度, 緯度]）。雙劍放在弧線中點（前端計算）。
/// 有事件地點時（開戰事件的 location，或 locationMethod 以「開戰地點」開頭的衝突位置）優先用事件地點當其中一端：
/// 地點在某方控制範圍內或 1 度內（例：珍珠港在美國夏威夷）→ 該方端點＝事件地點；都不在（例：哥打巴魯在英屬馬來亞，殖民地尚未建置）
/// → 端點離事件地點較遠的一方（殖民宗主國）改用事件地點。另一端改用該方控制範圍中離事件地點最近的點（弧線短、雙劍在事件附近）。
/// eventEnd＝"from"／"to" 標示哪一端是事件地點，沒有則為 null。
/// </summary>
public sealed record ConflictArcDto(double[] From, double[] To, string? EventEnd = null);

public sealed record ConflictFeature(Guid Id, JsonElement Geometry, ConflictFeatureProperties Properties)
{
    public string Type => "Feature";
}

public sealed record ConflictFeatureCollection(IReadOnlyList<ConflictFeature> Features)
{
    public string Type => "FeatureCollection";
}

public sealed record ConflictMapDto(DateOnly Date, ConflictFeatureCollection FeatureCollection);

// ───────────── 首都（capital_records；2026-11-02 試驗，AI 提案・待拍板） ─────────────
/// <summary>
/// 新增首都紀錄。regimeId＝政權；cityName＝雙語城市名；location＝GeoJSON Point（WGS84）；
/// validPeriod＝半開區間 [start, end)，end 為 null 表示至今仍有效；sourceRef＝出處文字（查不到標「待查證」）。
/// </summary>
public sealed record CreateCapitalRecordRequest(
    Guid? RegimeId, IReadOnlyDictionary<string, string>? CityName, JsonElement? Location,
    string? ValidStart, string? ValidEnd, string? SourceRef, string? Note = null);

public sealed record CapitalRecordDto(
    Guid Id, Guid RegimeId, IReadOnlyDictionary<string, string> CityName,
    JsonElement Location, DatePeriodDto ValidPeriod, string? SourceRef, string? Note);

/// <summary>地圖首都圖層：依日期查，每筆含城市名（多語）、座標（GeoJSON Point）與出處查證狀態。</summary>
public sealed record CapitalFeature(
    Guid RecordId, Guid RegimeId, string RegimeSlug,
    IReadOnlyDictionary<string, string> CityName,
    JsonElement Location, DatePeriodDto ValidPeriod,
    string? SourceRef);

public sealed record CapitalMapDto(DateOnly Date, IReadOnlyList<CapitalFeature> Features);

// ───────────── 領導人（leader_records；2026-11-03 試驗，AI 提案・待拍板） ─────────────
/// <summary>
/// 新增領導人紀錄。role：head_of_state（國家元首）| head_of_government（政府首腦）。
/// validFrom 必填（YYYY-MM-DD）；validTo 可空（開放迄日）。source 必填；verified=false 表示待查證。
/// personId 選填：指向 leader_bios 的現有生平紀錄。
/// </summary>
public sealed record CreateLeaderRecordRequest(
    Guid? RegimeId, string? Name, string? NameZh, string? Role, string? Title,
    string? ValidFrom, string? ValidTo, string? Source, string? SourceUrl = null,
    bool Verified = true, Guid? PersonId = null);

public sealed record LeaderRecordDto(
    Guid Id, Guid RegimeId, string Name, string? NameZh, string Role, string? Title,
    DatePeriodDto ValidPeriod, string Source, string? SourceUrl, bool Verified,
    Guid? PersonId = null);

/// <summary>
/// 領導人紀錄（GET 回應）。role：head_of_state（國家元首）| head_of_government（政府首腦）。
/// verified=false 表示待查證（找不到可信出處）。
/// bio：若已連結 leader_bios，回傳生平摘要（不含 fieldSources）。
/// </summary>
public sealed record LeaderFeature(
    Guid RecordId, Guid RegimeId, string RegimeSlug,
    string Name, string? NameZh, string Role, string? Title,
    DatePeriodDto ValidPeriod, string Source, string? SourceUrl, bool Verified,
    Guid? PersonId = null, LeaderBioSummaryDto? Bio = null,
    IReadOnlyList<BioDetailCitationDto>? Citations = null);

public sealed record LeaderMapDto(DateOnly Date, IReadOnlyList<LeaderFeature> Features);

// ───────────── 領導人生平（leader_bios；2026-11-03 試驗，AI 提案・待拍板） ─────────────
/// <summary>
/// 新增領導人生平。一人一筆，多次任期共用。
/// birthDate 為 YYYY-MM-DD（可只知年份，配合 birthDatePrecision = "year"）。
/// fieldSources：各欄位出處 {"birthDate": {"source": "...", "url": "..."}, ...}。
/// isTest=true 標記測試資料；summary 測試資料應以「【測試資料】」開頭。
/// </summary>
public sealed record CreateLeaderBioRequest(
    string? Name,
    string? NameZh = null,
    string? BirthDate = null,
    string? BirthDatePrecision = null,
    string? DeathDate = null,
    IReadOnlyDictionary<string, string>? BirthPlace = null,
    IReadOnlyDictionary<string, string>? Party = null,
    IReadOnlyDictionary<string, string>? Summary = null,
    JsonElement? FieldSources = null,
    bool IsTest = false,
    string? DeathDatePrecision = null,
    string? WikidataQid = null,
    CreateLeaderPortraitRequest? Portrait = null,
    IReadOnlyList<CreateLeaderBioFieldCitationRequest>? Citations = null);

/// <summary>
/// 照片（2026-11-07）：只收允許授權（us_federal_pd、pd_expired、cc0、cc_by、cc_by_sa）。
/// url 為圖檔、sourceUrl 為出處頁（如 Commons 檔案頁）；attribution、retrievedOn（查證授權日期）必填。
/// </summary>
public sealed record CreateLeaderPortraitRequest(
    string? Url, string? SourceUrl, string? Author, string? LicenseCode, string? LicenseUrl,
    string? Attribution, string? RetrievedOn);

/// <summary>生平欄位引用：field 見 LeaderBioFields；locator 必填（頁碼／條目／段落）；accessedOn 為查證日期。</summary>
public sealed record CreateLeaderBioFieldCitationRequest(
    string? Field, Guid? SourceId, string? Locator, string? EvidenceNote = null, string? AccessedOn = null);

/// <summary>撤回重寫生平（I5）：撤回舊筆＋建立新筆＋把任期改連到新筆＋複製舊筆未撤回的引用，一次完成。</summary>
public sealed record ReviseLeaderBioRequest(string? Reason, CreateLeaderBioRequest? Bio);

public sealed record LeaderPortraitDto(
    string Url, string SourceUrl, string? Author, string LicenseCode, string? LicenseUrl,
    string Attribution, string RetrievedOn);

/// <summary>
/// 生平欄位引用。quote：引自該來源的原文短引（逐字，≤ 80 字，見 ARCHITECTURE §16.7.4）；
/// DB 為 NULL 時輸出 null（不轉空字串）。quoteLang：引文語言（BCP 47），可為 null。
/// grade：這筆引用文件的等級 A｜B｜C（docs/source-rules.md §2；前端每筆來源都顯示等級）；datePrecision：此出處能支撐的日期精度 day｜month｜year。
/// </summary>
public sealed record LeaderBioFieldCitationDto(
    Guid Id, string Field, string Locator, string? EvidenceNote, string AccessedOn, SourceDto Source,
    string? Quote = null, string? QuoteLang = null, string? Grade = null, string? DatePrecision = null);

/// <summary>人物詳情的任期清單（含已結束任期）。validPeriod.end 不含當天。</summary>
/// <remarks>citations：任期的結構化引文（leader_record_citations，帶等級；docs/source-rules.md §6 D6）。source／sourceUrl 是舊格式自由文字出處。</remarks>
public sealed record LeaderTermDto(
    Guid RecordId, Guid RegimeId, string RegimeSlug, IReadOnlyDictionary<string, string>? RegimeName,
    string Role, string? Title, DatePeriodDto ValidPeriod, string Source, string? SourceUrl,
    IReadOnlyList<BioDetailCitationDto>? Citations = null);

/// <summary>
/// 生平摘要（GET /leaders 回應內嵌用，不含 fieldSources）。
/// birthDate 為 YYYY-MM-DD；birthDatePrecision：day | month | year（null＝精確度未知）。
/// </summary>
public sealed record LeaderBioSummaryDto(
    Guid Id,
    string Name,
    string? NameZh,
    string? BirthDate,
    string? BirthDatePrecision,
    string? DeathDate,
    IReadOnlyDictionary<string, string>? Summary,
    string? DeathDatePrecision = null,
    LeaderPortraitDto? Portrait = null);

/// <summary>領導人生平完整資料（GET /leader-bios/{id} 回應，含 fieldSources）。</summary>
public sealed record LeaderBioDto(
    Guid Id,
    string Name,
    string? NameZh,
    string? BirthDate,
    string? BirthDatePrecision,
    string? DeathDate,
    IReadOnlyDictionary<string, string>? BirthPlace,
    IReadOnlyDictionary<string, string>? Party,
    IReadOnlyDictionary<string, string>? Summary,
    JsonElement? FieldSources,
    bool IsTest,
    DateTimeOffset? RetractedAt,
    string? RetractionReason,
    DateTimeOffset CreatedAt,
    string? DeathDatePrecision = null,
    string? WikidataQid = null,
    LeaderPortraitDto? Portrait = null,
    Guid? SupersededBy = null,
    IReadOnlyList<LeaderBioFieldCitationDto>? FieldCitations = null,
    IReadOnlyList<LeaderTermDto>? Terms = null,
    IReadOnlyList<BioParagraphDto>? Paragraphs = null,
    IReadOnlyList<BioPositionDto>? Positions = null,
    IReadOnlyList<BioRoleDto>? Roles = null,
    IReadOnlyList<BioGapDto>? Gaps = null,
    BioSupplementCDto? SupplementC = null);

/// <summary>B3 段落／經歷／角色引文（§16.4.1）：Source 含 title／url／publisher。claimSpan 本批全空。</summary>
public sealed record BioDetailCitationDto(
    Guid Id, string Locator, string Quote, string? QuoteLang, string? EvidenceNote, string AccessedOn,
    string? Grade, string? DatePrecision, SourceDto Source);

/// <summary>生平段落（只在詳情；不進 GET /leaders／overlay）。heading／body 為雙語物件。</summary>
public sealed record BioParagraphDto(
    Guid Id, int Ord, DatePeriodDto? Period, string? PeriodStartPrecision, string? PeriodEndPrecision,
    IReadOnlyDictionary<string, string>? Heading, IReadOnlyDictionary<string, string> Body,
    IReadOnlyList<BioDetailCitationDto> Citations);

/// <summary>經歷（不決定出卡、地圖不讀）。period.end 為 null＝無界。</summary>
public sealed record BioPositionDto(
    Guid Id, string SeedKey, Guid? RegimeId, IReadOnlyDictionary<string, string>? Organization,
    IReadOnlyDictionary<string, string> Title, string PositionKind, DatePeriodDto Period,
    string? StartPrecision, string? EndPrecision, string? Note, IReadOnlyList<BioDetailCitationDto> Citations);

/// <summary>角色（元首／首腦／實質領導／閣員）；非地圖出卡資料（T13 未決）。</summary>
public sealed record BioRoleDto(
    Guid Id, string SeedKey, Guid? RegimeId, IReadOnlyDictionary<string, string>? Organization,
    IReadOnlyDictionary<string, string> Title, string RoleKind, DatePeriodDto Period,
    string? StartPrecision, string? EndPrecision, bool Acting, string? T14Rule, string? Note,
    IReadOnlyList<BioDetailCitationDto> Citations);

/// <summary>未解決缺口（來源矛盾／待補）。</summary>
public sealed record BioGapDto(Guid Id, string Target, string GapKind, string? Note, string CheckedOn);

/// <summary>
/// 生平 C 級補充區（§2「C 級補充區」）：A／B 用盡時以 Wikipedia 補到最低篇幅與起迄日。不是主內容；
/// 顯示時必須標 <see cref="DisplayFlag"/>，日期一律待查證。沒有補充時整個欄位為 null。
/// </summary>
public sealed record BioSupplementCDto(string DisplayFlag, string Grade, IReadOnlyList<BioSupplementCItemDto> Items);

/// <summary>kind＝clause 有 text；kind＝date 有 value／valuePrecision（target 指向 position:&lt;seedKey&gt;.start|end 等）。</summary>
public sealed record BioSupplementCItemDto(
    Guid Id, string Kind, string Target, IReadOnlyDictionary<string, string>? Text, string? Value, string? ValuePrecision,
    string Url, string WikiLang, string Quote, string? QuoteLang, string Locator, string AccessedOn);

/// <summary>把現有 LeaderRecord 連結到 LeaderBio（PATCH /leader-records/{id}/person）。</summary>
public sealed record LinkLeaderPersonRequest(Guid? PersonId);
