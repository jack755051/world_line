namespace WorldLine.Api.Domain;

/// <summary>
/// I6、R7 中程式可判斷的部分（PRD §6.8 Domain 服務）。「是否真為公有領域或 CC」「引用是否真的支撐資料」仍需人工審查。
/// </summary>
public static class CitationPolicy
{
    /// <summary>
    /// R7：控制軸 primary citation 允許的授權（公有領域或 CC）。
    /// PRD §6.3 的 license_code 清單為 AI 提案；licence_ouverte_2 不屬於公有領域／CC，故不列入（待拍板）。
    /// </summary>
    public static readonly IReadOnlySet<string> PrimaryLicenseAllowlist =
        new HashSet<string>(StringComparer.Ordinal) { "us_federal_pd", "pd_expired", "cc0", "cc_by", "cc_by_sa" };

    /// <summary>
    /// 人物照片允許的授權：<see cref="PrimaryLicenseAllowlist"/> 加 pd_other（公有領域，理由不是保護期已過或美國聯邦政府作品，
    /// 例：各國政府作品豁免、無著作權標示；原始 Commons 授權標示記在 portrait_license_url／署名）。
    /// docs/source-rules.md §3「只收公有領域或 CC」不限公有領域理由（Tai 2026-12-03「1.也做」）。地圖 primary citation 不適用。
    /// </summary>
    public static readonly IReadOnlySet<string> PortraitLicenseAllowlist =
        new HashSet<string>(PrimaryLicenseAllowlist.Append("pd_other"), StringComparer.Ordinal);

    /// <summary>R7：只標「自製」的來源不採用。比對時忽略大小寫與前後空白（清單為實作提案，待拍板）。</summary>
    private static readonly HashSet<string> SelfMadePublishers =
        new(StringComparer.OrdinalIgnoreCase) { "自製", "自制", "self-made", "self made", "selfmade", "own work" };

    public static bool IsSelfMadePublisher(string publisher) => SelfMadePublishers.Contains(publisher.Trim());

    /// <summary>控制紀錄的 primary citation 是否合格：地圖類、有 locator、授權在允許清單。</summary>
    public static string? WhyNotQualifiedPrimary(Source source, string locator)
    {
        if (!SourceKinds.MapKinds.Contains(source.SourceKind))
            return $"來源「{source.Title}」不是地圖類（{source.SourceKind}）；控制紀錄的 primary citation 必須是 map 或 atlas_map。";
        if (string.IsNullOrWhiteSpace(locator))
            return "primary citation 必須標出圖集與圖號／頁碼（locator）。";
        if (source.LicenseCode is null || !PrimaryLicenseAllowlist.Contains(source.LicenseCode))
            return $"來源「{source.Title}」的授權（{source.LicenseCode ?? "未標示"}）不在允許清單（{string.Join(", ", PrimaryLicenseAllowlist)}）。";
        return null;
    }

    /// <summary>
    /// 陣營切片的 primary citation（憲法 §6「陣營」：每段歸類都須附來源；R8 合格史料）：
    /// 必須有 locator（頁碼／文件號），且授權在允許清單（使用者 2026-10-29：史實資料必須有使用權）。
    /// 來源種類不限地圖（條約原文、官方紀錄、審判紀錄等皆可）。實作提案，待拍板。
    /// </summary>
    public static string? WhyNotQualifiedAlignmentPrimary(Source source, string locator)
    {
        if (string.IsNullOrWhiteSpace(locator))
            return "primary citation 必須標出頁碼、文件號或條文（locator）。";
        if (source.LicenseCode is null || !PrimaryLicenseAllowlist.Contains(source.LicenseCode))
            return $"來源「{source.Title}」的授權（{source.LicenseCode ?? "未標示"}）不在允許清單（{string.Join(", ", PrimaryLicenseAllowlist)}）。";
        return null;
    }

    /// <summary>
    /// 事件引文（source-rules §3「引用事實、抄錄短引文（80 字以內）不受此限」；Tai 2026-12-01 選「照規則改」）：
    /// 只要求 locator（頁碼／文件號）。授權只管圖形與圖片能不能放進產品，不管能不能引用事實，所以事件不檢查授權；
    /// 控制紀錄（WhyNotQualifiedPrimary）、陣營（WhyNotQualifiedAlignmentPrimary）照舊。
    /// </summary>
    public static string? WhyNotQualifiedEventCitation(Source source, string locator)
    {
        _ = source;
        if (string.IsNullOrWhiteSpace(locator))
            return "引用必須標出頁碼、文件號或條文（locator）。";
        return null;
    }
}
