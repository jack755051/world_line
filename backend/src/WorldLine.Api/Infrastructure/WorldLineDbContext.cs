using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using WorldLine.Api.Domain;

namespace WorldLine.Api.Infrastructure;

/// <summary>PRD §6.3 M0 最小 schema。DB 層約束照 PRD；I5 trigger 在獨立 migration（手寫 SQL）。</summary>
public sealed class WorldLineDbContext(DbContextOptions<WorldLineDbContext> options) : DbContext(options)
{
    public DbSet<Source> Sources => Set<Source>();
    public DbSet<Regime> Regimes => Set<Regime>();
    public DbSet<RegimeName> RegimeNames => Set<RegimeName>();
    public DbSet<Theater> Theaters => Set<Theater>();
    public DbSet<ControlSnapshot> ControlSnapshots => Set<ControlSnapshot>();
    public DbSet<ControlRecord> ControlRecords => Set<ControlRecord>();
    public DbSet<ControlRecordVersion> ControlRecordVersions => Set<ControlRecordVersion>();
    public DbSet<ControlRecordCitation> ControlRecordCitations => Set<ControlRecordCitation>();
    public DbSet<ReferenceLand> ReferenceLand => Set<ReferenceLand>();
    public DbSet<RegimeRelation> RegimeRelations => Set<RegimeRelation>();
    public DbSet<HistoricalEvent> HistoricalEvents => Set<HistoricalEvent>();
    public DbSet<RegimeAlignment> RegimeAlignments => Set<RegimeAlignment>();
    public DbSet<CampSystemPeriod> CampSystemPeriods => Set<CampSystemPeriod>();
    public DbSet<RegimeAlignmentCitation> RegimeAlignmentCitations => Set<RegimeAlignmentCitation>();
    public DbSet<EventParticipant> EventParticipants => Set<EventParticipant>();
    public DbSet<EventCitation> EventCitations => Set<EventCitation>();
    public DbSet<EventCitationGrade> EventCitationGrades => Set<EventCitationGrade>();
    public DbSet<SovereigntyRecordLink> SovereigntyRecordLinks => Set<SovereigntyRecordLink>();
    public DbSet<SovereigntyRecordCitation> SovereigntyRecordCitations => Set<SovereigntyRecordCitation>();
    public DbSet<SovereigntyDispute> SovereigntyDisputes => Set<SovereigntyDispute>();
    public DbSet<SovereigntyDisputeClaim> SovereigntyDisputeClaims => Set<SovereigntyDisputeClaim>();
    public DbSet<ControlCoverageNote> ControlCoverageNotes => Set<ControlCoverageNote>();
    public DbSet<SovereigntyRecord> SovereigntyRecords => Set<SovereigntyRecord>();
    public DbSet<ConflictRecord> ConflictRecords => Set<ConflictRecord>();
    public DbSet<OccupationAttribution> OccupationAttributions => Set<OccupationAttribution>();
    public DbSet<CapitalRecord> CapitalRecords => Set<CapitalRecord>();
    public DbSet<LeaderBio> LeaderBios => Set<LeaderBio>();
    public DbSet<LeaderRecord> LeaderRecords => Set<LeaderRecord>();
    public DbSet<LeaderBioFieldCitation> LeaderBioFieldCitations => Set<LeaderBioFieldCitation>();
    public DbSet<LeaderRecordCitation> LeaderRecordCitations => Set<LeaderRecordCitation>();
    public DbSet<LeaderBioGap> LeaderBioGaps => Set<LeaderBioGap>();
    public DbSet<LeaderBioSupplementC> LeaderBioSupplementCs => Set<LeaderBioSupplementC>();
    public DbSet<LeaderBioParagraph> LeaderBioParagraphs => Set<LeaderBioParagraph>();
    public DbSet<LeaderBioParagraphCitation> LeaderBioParagraphCitations => Set<LeaderBioParagraphCitation>();
    public DbSet<PersonPosition> PersonPositions => Set<PersonPosition>();
    public DbSet<PersonPositionCitation> PersonPositionCitations => Set<PersonPositionCitation>();
    public DbSet<PersonRole> PersonRoles => Set<PersonRole>();
    public DbSet<PersonRoleCitation> PersonRoleCitations => Set<PersonRoleCitation>();
    // 戰役 C1（ARCHITECTURE §19.1）；設定在 BattleModel.cs。
    public DbSet<BattleProfile> BattleProfiles => Set<BattleProfile>();
    public DbSet<BattlePhase> BattlePhases => Set<BattlePhase>();
    public DbSet<BattleMapFeature> BattleMapFeatures => Set<BattleMapFeature>();
    public DbSet<BattleUnit> BattleUnits => Set<BattleUnit>();
    public DbSet<BattleProfileCitation> BattleProfileCitations => Set<BattleProfileCitation>();
    public DbSet<BattlePhaseCitation> BattlePhaseCitations => Set<BattlePhaseCitation>();
    public DbSet<BattleMapFeatureCitation> BattleMapFeatureCitations => Set<BattleMapFeatureCitation>();
    public DbSet<BattleUnitCitation> BattleUnitCitations => Set<BattleUnitCitation>();

    private static string InList(string column, IEnumerable<string> values) =>
        $"{column} IN ({string.Join(", ", values.Select(v => $"'{v}'"))})";

    private static void Timestamps<T>(EntityTypeBuilder<T> e, bool updated) where T : class
    {
        e.Property<DateTimeOffset>("CreatedAt").HasDefaultValueSql("now()");
        if (updated) e.Property<DateTimeOffset>("UpdatedAt").HasDefaultValueSql("now()");
    }

    protected override void OnModelCreating(ModelBuilder b)
    {
        b.HasPostgresExtension("postgis");
        b.HasPostgresExtension("btree_gist");

        b.Entity<Source>(e =>
        {
            e.ToTable("sources", t =>
            {
                t.HasCheckConstraint("ck_sources_source_kind", InList("source_kind", SourceKinds.All));
                t.HasCheckConstraint("ck_sources_publisher_not_blank", "btrim(publisher) <> ''");
                t.HasCheckConstraint("ck_sources_grade", "grade IS NULL OR " + InList("grade", SourceGrades.All));
                t.HasCheckConstraint("ck_sources_grade_basis", "grade IS NULL OR grade_basis IS NOT NULL");
            });
            e.Property(x => x.Grade).HasMaxLength(1);
            e.Property(x => x.Family).HasMaxLength(64);
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.SourceKind).HasMaxLength(32);
            e.Property(x => x.LicenseCode).HasMaxLength(32);
            e.Property(x => x.Version).HasDefaultValue(0).IsConcurrencyToken();
            Timestamps(e, updated: true);
        });

        b.Entity<Regime>(e =>
        {
            e.ToTable("regimes");
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Slug).HasMaxLength(80);
            e.HasIndex(x => x.Slug).IsUnique();
            e.Property(x => x.WikidataQid).HasMaxLength(20);
            e.Property(x => x.Version).HasDefaultValue(0).IsConcurrencyToken();
            e.HasMany(x => x.Names).WithOne().HasForeignKey(n => n.RegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
            Timestamps(e, updated: true);
        });

        b.Entity<RegimeName>(e =>
        {
            e.ToTable("regime_names", t =>
            {
                t.HasCheckConstraint("ck_regime_names_name_kind", InList("name_kind", NameKinds.All));
                // AI 提案（PRD §6.3）：代稱必須標視角
                t.HasCheckConstraint("ck_regime_names_exonym_observer", "name_kind = 'self' OR observer_regime_id IS NOT NULL");
                t.HasCheckConstraint("ck_regime_names_display_object", "jsonb_typeof(display) = 'object'");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.NameKind).HasMaxLength(8);
            e.Property(x => x.OriginalLang).HasMaxLength(16);
            e.Property(x => x.Display).HasColumnType("jsonb");
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.IsPrimary).HasDefaultValue(false);
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.ObserverRegimeId).OnDelete(DeleteBehavior.Restrict);
            Timestamps(e, updated: false);
        });

        b.Entity<Theater>(e =>
        {
            e.ToTable("theaters");
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Code).HasMaxLength(40);
            e.HasIndex(x => x.Code).IsUnique();
            e.Property(x => x.Name).HasColumnType("jsonb");
            e.Property(x => x.Extent).HasColumnType("geometry(MultiPolygon,4326)");
            Timestamps(e, updated: false);
        });

        b.Entity<ControlSnapshot>(e =>
        {
            e.ToTable("control_snapshots", t =>
            {
                t.HasCheckConstraint("ck_control_snapshots_attestation", InList("attestation", Attestations.All));
                t.HasCheckConstraint("ck_control_snapshots_interval_period", "(attestation = 'interval') = (attested_period IS NOT NULL)");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.AsOfNote).HasColumnType("jsonb");
            e.Property(x => x.Title).HasColumnType("jsonb");
            e.Property(x => x.Attestation).HasMaxLength(8).HasDefaultValue(Attestations.Point);
            e.Property(x => x.AttestedPeriod).HasColumnType("daterange");
            e.HasIndex(x => new { x.TheaterId, x.AsOf }).IsUnique();
            e.HasOne<Theater>().WithMany().HasForeignKey(x => x.TheaterId).OnDelete(DeleteBehavior.Restrict);
            Timestamps(e, updated: false);
        });

        b.Entity<ControlRecord>(e =>
        {
            e.ToTable("control_records");
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.ControllerRegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasMany(x => x.Versions).WithOne().HasForeignKey(v => v.ControlRecordId).OnDelete(DeleteBehavior.Restrict);
            Timestamps(e, updated: false);
        });

        b.Entity<ControlRecordVersion>(e =>
        {
            e.ToTable("control_record_versions", t =>
            {
                t.HasCheckConstraint("ck_crv_control_type", InList("control_type", ControlTypes.All));
                // I1：疆域資料兩端必須有界
                t.HasCheckConstraint("ck_crv_valid_period_bounded", "NOT lower_inf(valid_period) AND NOT upper_inf(valid_period)");
                t.HasCheckConstraint("ck_crv_geom_valid", "ST_IsValid(geom)");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.ControlType).HasMaxLength(24);
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.StartUncertainty).HasColumnType("daterange");
            e.Property(x => x.EndUncertainty).HasColumnType("daterange");
            e.Property(x => x.Geom).HasColumnType("geometry(MultiPolygon,4326)");
            e.Property(x => x.IsDisputed).HasDefaultValue(false);
            e.Property(x => x.IsRetraction).HasDefaultValue(false);
            e.HasOne<ControlSnapshot>().WithMany().HasForeignKey(x => x.SnapshotId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.PatronRegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<ControlRecordVersion>().WithMany().HasForeignKey(x => x.SupersededBy).OnDelete(DeleteBehavior.Restrict);
            e.HasMany(x => x.Citations).WithOne().HasForeignKey(c => c.ControlRecordVersionId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.ValidPeriod).HasMethod("gist").HasFilter("superseded_by IS NULL").HasDatabaseName("ix_crv_current_period");
            e.HasIndex(x => x.Geom).HasMethod("gist").HasFilter("superseded_by IS NULL").HasDatabaseName("ix_crv_current_geom");
            Timestamps(e, updated: false);
        });

        b.Entity<ControlRecordCitation>(e =>
        {
            e.ToTable("control_record_citations", t =>
                t.HasCheckConstraint("ck_crc_role", InList("role", CitationRoles.All)));
            e.HasKey(x => new { x.ControlRecordVersionId, x.SourceId, x.Locator });
            e.Property(x => x.Role).HasMaxLength(24).HasDefaultValue(CitationRoles.Primary);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
        });

        b.Entity<ReferenceLand>(e =>
        {
            e.ToTable("reference_land");
            e.Property(x => x.Geom).HasColumnType("geometry(MultiPolygon,4326)");
            e.HasIndex(x => x.Geom).HasMethod("gist").HasDatabaseName("ix_reference_land_geom");
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
        });

        b.Entity<RegimeRelation>(e =>
        {
            e.ToTable("regime_relations", t =>
            {
                t.HasCheckConstraint("ck_regime_relations_type", InList("relation_type", RelationTypes.All));
                t.HasCheckConstraint("ck_regime_relations_distinct", "regime_a_id <> regime_b_id");
                t.HasCheckConstraint("ck_regime_relations_start_bounded", "NOT lower_inf(valid_period)");
                t.HasCheckConstraint("ck_regime_relations_note_object", "note IS NULL OR jsonb_typeof(note) = 'object'");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.RelationType).HasMaxLength(24);
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.StartUncertainty).HasColumnType("daterange");
            e.Property(x => x.EndUncertainty).HasColumnType("daterange");
            e.Property(x => x.Note).HasColumnType("jsonb");
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeAId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeBId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.ValidPeriod).HasMethod("gist").HasDatabaseName("ix_regime_relations_period");
            Timestamps(e, updated: false);
        });

        b.Entity<HistoricalEvent>(e =>
        {
            e.ToTable("historical_events", t =>
            {
                t.HasCheckConstraint("ck_historical_events_kind", InList("event_kind", EventKinds.All));
                t.HasCheckConstraint("ck_historical_events_precision", InList("date_precision", DatePrecisions.All));
                t.HasCheckConstraint("ck_historical_events_occurred_bounded", "NOT lower_inf(occurred) AND NOT upper_inf(occurred)");
                t.HasCheckConstraint("ck_historical_events_time_note_object", "time_note IS NULL OR jsonb_typeof(time_note) = 'object'");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.EventKind).HasMaxLength(16);
            e.Property(x => x.Summary).HasColumnType("jsonb");
            e.Property(x => x.Occurred).HasColumnType("daterange");
            e.Property(x => x.DatePrecision).HasMaxLength(8);
            e.Property(x => x.TimeNote).HasColumnType("jsonb");
            e.Property(x => x.Location).HasColumnType("geometry(Geometry,4326)");
            e.Property(x => x.Version).HasDefaultValue(0).IsConcurrencyToken();
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.ParentEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.Occurred).HasMethod("gist").HasDatabaseName("ix_events_occurred");
            Timestamps(e, updated: true);
        });

        // 陣營時間切片（憲法 §6「陣營」、PRD §6.3）。EXCLUDE（同政權有效切片不重疊）在 migration 以 SQL 建立。
        b.Entity<CampSystemPeriod>(e =>
        {
            e.ToTable("camp_system_periods", t => t.HasCheckConstraint("ck_camp_system_periods_system", InList("system", CampSystems.All)));
            e.HasKey(x => x.System);
            e.Property(x => x.System).HasMaxLength(8);
            e.Property(x => x.CreatedAt).HasDefaultValueSql("now()");
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.StartEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.EndEventId).OnDelete(DeleteBehavior.Restrict);
        });
        b.Entity<RegimeAlignment>(e =>
        {
            e.ToTable("regime_alignments", t =>
            {
                t.HasCheckConstraint("ck_regime_alignments_system", InList("system", CampSystems.All));
                // 陣營必須屬於該體系（一戰不可為 axis、二戰不可為 entente…）
                t.HasCheckConstraint("ck_regime_alignments_camp", string.Join(" OR ",
                    CampSystems.All.Select(sys => $"(system = '{sys}' AND {InList("camp", CampSystems.CampsOf[sys])})")));
                // 共同交戰必填站哪一邊（該體系兩大陣營之一）；其他陣營不填。撤回的切片不受限（I5：舊切片只能撤回後重寫）
                t.HasCheckConstraint("ck_regime_alignments_side", "retracted_at IS NOT NULL OR (camp <> 'co_belligerent' AND side IS NULL) OR " + string.Join(" OR ",
                    CampSystems.All.Select(sys => $"(camp = 'co_belligerent' AND system = '{sys}' AND {InList("side", CampSystems.SidesOf[sys])})")));
                // 起點＝條約簽署／參戰日，必須有界；迄日未知可無界（同 regime_relations）
                t.HasCheckConstraint("ck_regime_alignments_start_bounded", "NOT lower_inf(valid_period) AND NOT isempty(valid_period)");
                t.HasCheckConstraint("ck_regime_alignments_note_object", "note IS NULL OR jsonb_typeof(note) = 'object'");
                t.HasCheckConstraint("ck_regime_alignments_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.System).HasMaxLength(8).HasDefaultValue(CampSystems.Default);
            e.Property(x => x.Camp).HasMaxLength(16);
            e.Property(x => x.Side).HasMaxLength(16);
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.Note).HasColumnType("jsonb");
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.BasisEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasMany(x => x.Citations).WithOne().HasForeignKey(c => c.RegimeAlignmentId).OnDelete(DeleteBehavior.Restrict);
            Timestamps(e, updated: false);
        });

        b.Entity<RegimeAlignmentCitation>(e =>
        {
            e.ToTable("regime_alignment_citations", t =>
                t.HasCheckConstraint("ck_rac_role", InList("role", CitationRoles.All)));
            e.HasKey(x => new { x.RegimeAlignmentId, x.SourceId, x.Locator });
            e.Property(x => x.Role).HasMaxLength(24).HasDefaultValue(CitationRoles.Primary);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
        });

        // 事件參與方與引用（PRD §6.3；2026-10-31 實作，AI 提案・待拍板）。I5 trigger 在 migration 以 SQL 建立。
        b.Entity<EventParticipant>(e =>
        {
            e.ToTable("event_participants", t =>
            {
                t.HasCheckConstraint("ck_event_participants_role", InList("role", EventParticipantRoles.All));
                // 事後追加（方案 A）：追加時間與理由必須同時有或同時沒有
                t.HasCheckConstraint("ck_event_participants_addition", "(added_at IS NULL) = (addition_note IS NULL) AND (addition_note IS NULL OR jsonb_typeof(addition_note) = 'object')");
            });
            e.HasKey(x => new { x.EventId, x.RegimeId, x.Role });
            e.Property(x => x.Role).HasMaxLength(16);
            e.Property(x => x.AdditionNote).HasColumnType("jsonb");
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.EventId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeId).OnDelete(DeleteBehavior.Restrict);
        });

        b.Entity<EventCitation>(e =>
        {
            e.ToTable("event_citations", t =>
            {
                // 事後追加（Tai 2026-11-25）：追加時間與理由必須同時有或同時沒有
                t.HasCheckConstraint("ck_event_citations_addition", "(added_at IS NULL) = (addition_note IS NULL) AND (addition_note IS NULL OR jsonb_typeof(addition_note) = 'object')");
            });
            e.HasKey(x => new { x.EventId, x.SourceId, x.Locator });
            e.Property(x => x.AdditionNote).HasColumnType("jsonb");
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.EventId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
        });

        // 主權紀錄的來歷（docs/source-rules.md D5）。guard trigger 在 migration 以 SQL 建立。
        b.Entity<SovereigntyRecordLink>(e =>
        {
            e.ToTable("sovereignty_record_links", t =>
            {
                t.HasCheckConstraint("ck_sovereignty_record_links_kind", "kind IN ('baseline', 'continuation', 'minor_revision', 'change', 'new', 'beyond_source')");
                t.HasCheckConstraint("ck_sovereignty_record_links_continuation", "kind <> 'continuation' OR continues_record_id IS NOT NULL");
                t.HasCheckConstraint("ck_sovereignty_record_links_start_date_precision", "start_date_precision IS NULL OR start_date_precision IN ('day', 'month', 'year')");
                t.HasCheckConstraint("ck_sovereignty_record_links_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Kind).HasMaxLength(16);
            e.Property(x => x.StartDatePrecision).HasMaxLength(8);
            e.Property(x => x.CreatedAt).HasDefaultValueSql("now()");
            e.HasOne<SovereigntyRecord>().WithMany().HasForeignKey(x => x.RecordId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<SovereigntyRecord>().WithMany().HasForeignKey(x => x.ContinuesRecordId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.StartEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.RecordId).IsUnique().HasFilter("retracted_at IS NULL").HasDatabaseName("ux_sovereignty_record_links_live");
        });

        // 主權紀錄本身的引文（docs/source-rules.md D5）。guard trigger 在 migration 以 SQL 建立。
        b.Entity<SovereigntyRecordCitation>(e =>
        {
            e.ToTable("sovereignty_record_citations", t =>
            {
                t.HasCheckConstraint("ck_sovereignty_record_citations_grade", "grade IN ('A', 'B', 'C')");
                t.HasCheckConstraint("ck_sovereignty_record_citations_text", "btrim(locator) <> '' AND btrim(evidence_note) <> '' AND btrim(grade_basis) <> ''");
                t.HasCheckConstraint("ck_sovereignty_record_citations_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Grade).HasMaxLength(1);
            e.Property(x => x.CreatedAt).HasDefaultValueSql("now()");
            e.HasOne<SovereigntyRecord>().WithMany().HasForeignKey(x => x.RecordId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => new { x.RecordId, x.SourceId, x.Locator }).IsUnique().HasFilter("retracted_at IS NULL")
                .HasDatabaseName("ux_sovereignty_record_citations_live");
        });

        // 主權爭議（憲法 R6、I3）。guard trigger 在 migration 以 SQL 建立。
        b.Entity<SovereigntyDispute>(e =>
        {
            e.ToTable("sovereignty_disputes", t =>
            {
                t.HasCheckConstraint("ck_sovereignty_disputes_slug", "slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'");
                t.HasCheckConstraint("ck_sovereignty_disputes_summary_object", "jsonb_typeof(summary) = 'object'");
                t.HasCheckConstraint("ck_sovereignty_disputes_kind", "kind IN ('contested', 'layered')");
                t.HasCheckConstraint("ck_sovereignty_disputes_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Slug).HasMaxLength(80);
            e.Property(x => x.Kind).HasMaxLength(16).HasDefaultValue("contested");
            e.Property(x => x.Summary).HasColumnType("jsonb");
            e.Property(x => x.CreatedAt).HasDefaultValueSql("now()");
            e.HasIndex(x => x.Slug).IsUnique().HasFilter("retracted_at IS NULL").HasDatabaseName("ux_sovereignty_disputes_slug_live");
        });
        b.Entity<SovereigntyDisputeClaim>(e =>
        {
            e.ToTable("sovereignty_dispute_claims", t =>
                t.HasCheckConstraint("ck_sovereignty_dispute_claims_position_object", "jsonb_typeof(position) = 'object'"));
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Position).HasColumnType("jsonb");
            e.Property(x => x.CreatedAt).HasDefaultValueSql("now()");
            e.HasOne<SovereigntyDispute>().WithMany().HasForeignKey(x => x.DisputeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.ClaimantRegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<SovereigntyRecord>().WithMany().HasForeignKey(x => x.RecordId).OnDelete(DeleteBehavior.Restrict);
            // 同一方可以有多筆（前後相接的幾筆主權紀錄各一列）；同一筆主權紀錄在一筆爭議裡只能出現一次
            e.HasIndex(x => new { x.DisputeId, x.RecordId }).IsUnique().HasFilter("record_id IS NOT NULL").HasDatabaseName("ux_sovereignty_dispute_claims_record");
        });

        // 事件引文的等級（docs/source-rules.md §2）。guard trigger 在 migration 以 SQL 建立。
        b.Entity<EventCitationGrade>(e =>
        {
            e.ToTable("event_citation_grades", t =>
            {
                t.HasCheckConstraint("ck_event_citation_grades_grade", "grade IN ('A', 'B', 'C')");
                t.HasCheckConstraint("ck_event_citation_grades_basis", "btrim(grade_basis) <> ''");
                t.HasCheckConstraint("ck_event_citation_grades_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Grade).HasMaxLength(1);
            e.Property(x => x.CreatedAt).HasDefaultValueSql("now()");
            e.HasOne<EventCitation>().WithMany().HasForeignKey(x => new { x.EventId, x.SourceId, x.Locator }).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => new { x.EventId, x.SourceId, x.Locator }).IsUnique().HasFilter("retracted_at IS NULL")
                .HasDatabaseName("ux_event_citation_grades_live");
        });

        // 涵蓋備註（PRD §6.3 control_coverage_notes、§6.4 選項 C）
        b.Entity<ControlCoverageNote>(e =>
        {
            e.ToTable("control_coverage_notes", t =>
            {
                t.HasCheckConstraint("ck_control_coverage_notes_reason", InList("reason", CoverageReasons.All));
                t.HasCheckConstraint("ck_control_coverage_notes_period_bounded", "NOT lower_inf(valid_period) AND NOT upper_inf(valid_period) AND NOT isempty(valid_period)");
                t.HasCheckConstraint("ck_control_coverage_notes_note_object", "note IS NULL OR jsonb_typeof(note) = 'object'");
                t.HasCheckConstraint("ck_control_coverage_notes_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Geom).HasColumnType("geometry(MultiPolygon,4326)");
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.Reason).HasMaxLength(24);
            e.Property(x => x.Note).HasColumnType("jsonb");
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Theater>().WithMany().HasForeignKey(x => x.TheaterId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.Geom).HasMethod("gist");
            e.HasIndex(x => x.ValidPeriod).HasMethod("gist");
            Timestamps(e, updated: false);
        });
        // 主權圖層（法理國界；2026-10-31 試驗，AI 提案・待拍板）。EXCLUDE 與 I5 trigger 在 migration 以 SQL 建立。
        b.Entity<SovereigntyRecord>(e =>
        {
            e.ToTable("sovereignty_records", t =>
            {
                t.HasCheckConstraint("ck_sovereignty_records_layer_status", InList("layer_status", SovereigntyLayerStatuses.All));
                t.HasCheckConstraint("ck_sovereignty_records_geometry_license", InList("geometry_license", CitationPolicy.PrimaryLicenseAllowlist.Order()));
                t.HasCheckConstraint("ck_sovereignty_records_attribution", "geometry_license NOT IN ('cc_by', 'cc_by_sa') OR attribution IS NOT NULL");
                t.HasCheckConstraint("ck_sovereignty_records_start_bounded", "NOT lower_inf(valid_period) AND NOT isempty(valid_period)");
                t.HasCheckConstraint("ck_sovereignty_records_provenance_object", "provenance IS NULL OR jsonb_typeof(provenance) = 'object'");
                t.HasCheckConstraint("ck_sovereignty_records_note_object", "note IS NULL OR jsonb_typeof(note) = 'object'");
                t.HasCheckConstraint("ck_sovereignty_records_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
                t.HasCheckConstraint("ck_sovereignty_records_ohm_pinned", "ohm_relation_id IS NULL OR (ohm_version IS NOT NULL AND ohm_fetched_at IS NOT NULL)");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Geom).HasColumnType("geometry(MultiPolygon,4326)");
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.LayerStatus).HasMaxLength(16);
            e.Property(x => x.GeometryLicense).HasMaxLength(16);
            e.Property(x => x.Provenance).HasColumnType("jsonb");
            e.Property(x => x.Note).HasColumnType("jsonb");
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.StartEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.EndEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.GeometrySourceId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.Geom).HasMethod("gist");
            e.HasIndex(x => x.ValidPeriod).HasMethod("gist");
            Timestamps(e, updated: false);
        });
        // 衝突圖示（交叉雙劍；2026-10-31 試驗，AI 提案・待拍板）。I5 trigger 在 migration 以 SQL 建立。
        b.Entity<ConflictRecord>(e =>
        {
            e.ToTable("conflict_records", t =>
            {
                t.HasCheckConstraint("ck_conflict_records_distinct_regimes", "regime_a_id <> regime_b_id");
                t.HasCheckConstraint("ck_conflict_records_start_bounded", "NOT lower_inf(valid_period) AND NOT isempty(valid_period)");
                t.HasCheckConstraint("ck_conflict_records_location_method_not_blank", "btrim(location_method) <> ''");
                t.HasCheckConstraint("ck_conflict_records_note_object", "note IS NULL OR jsonb_typeof(note) = 'object'");
                t.HasCheckConstraint("ck_conflict_records_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Location).HasColumnType("geometry(Point,4326)");
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.Note).HasColumnType("jsonb");
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeAId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeBId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.StartEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.EndEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.ValidPeriod).HasMethod("gist");
            Timestamps(e, updated: false);
        });
        // 首都紀錄（capital_records；2026-11-02 試驗，AI 提案・待拍板）。EXCLUDE 與 I5 trigger 在 migration 以 SQL 建立。
        b.Entity<CapitalRecord>(e =>
        {
            e.ToTable("capital_records", t =>
            {
                t.HasCheckConstraint("ck_capital_records_city_name_object", "jsonb_typeof(city_name) = 'object'");
                t.HasCheckConstraint("ck_capital_records_start_bounded", "NOT lower_inf(valid_period) AND NOT isempty(valid_period)");
                t.HasCheckConstraint("ck_capital_records_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.CityName).HasColumnType("jsonb");
            e.Property(x => x.Location).HasColumnType("geometry(Point,4326)");
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.ValidPeriod).HasMethod("gist");
            Timestamps(e, updated: false);
        });
        // 領導人生平（leader_bios；2026-11-03 試驗，AI 提案・待拍板）。I5 trigger 在 migration 以 SQL 建立。
        b.Entity<LeaderBio>(e =>
        {
            e.ToTable("leader_bios", t =>
            {
                t.HasCheckConstraint("ck_leader_bios_name_not_blank", "btrim(name) <> ''");
                t.HasCheckConstraint("ck_leader_bios_birth_date_precision",
                    "birth_date_precision IS NULL OR birth_date_precision IN ('day', 'month', 'year')");
                t.HasCheckConstraint("ck_leader_bios_birth_place_object", "birth_place IS NULL OR jsonb_typeof(birth_place) = 'object'");
                t.HasCheckConstraint("ck_leader_bios_death_place_object", "death_place IS NULL OR jsonb_typeof(death_place) = 'object'");
                t.HasCheckConstraint("ck_leader_bios_party_object", "party IS NULL OR jsonb_typeof(party) = 'object'");
                t.HasCheckConstraint("ck_leader_bios_summary_object", "summary IS NULL OR jsonb_typeof(summary) = 'object'");
                t.HasCheckConstraint("ck_leader_bios_field_sources_object", "field_sources IS NULL OR jsonb_typeof(field_sources) = 'object'");
                t.HasCheckConstraint("ck_leader_bios_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
                t.HasCheckConstraint("ck_leader_bios_death_date_precision",
                    "death_date_precision IS NULL OR death_date_precision IN ('day', 'month', 'year')");
                t.HasCheckConstraint("ck_leader_bios_wikidata_qid", "wikidata_qid IS NULL OR wikidata_qid ~ '^Q[1-9][0-9]*$'");
                // 照片：要有出處頁、授權（允許清單）、署名、查證日期才可寫入 URL。
                t.HasCheckConstraint("ck_leader_bios_portrait_complete",
                    "portrait_url IS NULL OR (portrait_source_url IS NOT NULL AND portrait_license_code IS NOT NULL " +
                    "AND portrait_attribution IS NOT NULL AND portrait_retrieved_on IS NOT NULL)");
                t.HasCheckConstraint("ck_leader_bios_portrait_license",
                    "portrait_license_code IS NULL OR " + InList("portrait_license_code", CitationPolicy.PortraitLicenseAllowlist.Order()));
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.BirthDatePrecision).HasMaxLength(8);
            e.Property(x => x.DeathDatePrecision).HasMaxLength(8);
            e.Property(x => x.WikidataQid).HasMaxLength(16);
            e.Property(x => x.PortraitLicenseCode).HasMaxLength(32);
            e.HasOne<LeaderBio>().WithMany().HasForeignKey(x => x.SupersededBy).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.WikidataQid).HasFilter("wikidata_qid IS NOT NULL AND retracted_at IS NULL");
            e.Property(x => x.BirthPlace).HasColumnType("jsonb");
            e.Property(x => x.DeathPlace).HasColumnType("jsonb");
            e.Property(x => x.Party).HasColumnType("jsonb");
            e.Property(x => x.Summary).HasColumnType("jsonb");
            e.Property(x => x.FieldSources).HasColumnType("jsonb");
            e.Property(x => x.IsTest).HasDefaultValue(false);
            e.Property(x => x.Version).HasDefaultValue(0);
            Timestamps(e, updated: false);
        });
        // 生平欄位引用（2026-11-07）。I5 trigger 在 migration 以 SQL 建立。
        b.Entity<LeaderBioFieldCitation>(e =>
        {
            e.ToTable("leader_bio_field_citations", t =>
            {
                t.HasCheckConstraint("ck_leader_bio_field_citations_field", InList("field", LeaderBioFields.All));
                t.HasCheckConstraint("ck_leader_bio_field_citations_locator_not_blank", "btrim(locator) <> ''");
                t.HasCheckConstraint("ck_leader_bio_field_citations_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
                // §16.4.1 補欄（2026-11-10）：quote 可空（舊列），給了不可空白；80 字上限（Tai 2026-11-10 21:52）只在 BioSourcePolicy 檢查。
                t.HasCheckConstraint("ck_leader_bio_field_citations_quote_not_blank", "quote IS NULL OR btrim(quote) <> ''");
                t.HasCheckConstraint("ck_leader_bio_field_citations_grade", "grade IS NULL OR " + InList("grade", BioSourcePolicy.BioAllowedGrades.Order()));
                t.HasCheckConstraint("ck_leader_bio_field_citations_date_precision",
                    "date_precision IS NULL OR " + InList("date_precision", DatePrecisions.All));
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Field).HasMaxLength(16);
            e.Property(x => x.QuoteLang).HasMaxLength(35);
            e.Property(x => x.Grade).HasMaxLength(1);
            e.Property(x => x.DatePrecision).HasMaxLength(8);
            e.Property(x => x.PolicyVersion).HasMaxLength(32);
            e.HasOne<LeaderBio>().WithMany().HasForeignKey(x => x.BioId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.BioId);
            Timestamps(e, updated: false);
        });
        // 任期引用（ARCHITECTURE §16.3-2、§16.4.1，B1）。I5 trigger 在 migration 以 SQL 建立。
        // grade CHECK 只收 A／B（Tai 2026-11-10 16:20 核准，migration BioCitationFieldsAndGaps）；policy_version 不檢查（T2 未決）。
        b.Entity<LeaderRecordCitation>(e =>
        {
            e.ToTable("leader_record_citations", t =>
            {
                t.HasCheckConstraint("ck_leader_record_citations_locator_not_blank", "btrim(locator) <> ''");
                t.HasCheckConstraint("ck_leader_record_citations_quote_not_blank", "btrim(quote) <> ''");
                t.HasCheckConstraint("ck_leader_record_citations_date_precision",
                    "date_precision IS NULL OR " + InList("date_precision", DatePrecisions.All));
                t.HasCheckConstraint("ck_leader_record_citations_claim_span",
                    "claim_span IS NULL OR (NOT isempty(claim_span) AND lower(claim_span) >= 0)");
                t.HasCheckConstraint("ck_leader_record_citations_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
                t.HasCheckConstraint("ck_leader_record_citations_grade", "grade IS NULL OR " + InList("grade", BioSourcePolicy.AllowedGrades.Order()));
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.QuoteLang).HasMaxLength(35);
            e.Property(x => x.Grade).HasMaxLength(1);
            e.Property(x => x.DatePrecision).HasMaxLength(8);
            e.Property(x => x.ClaimSpan).HasColumnType("int4range");
            e.Property(x => x.PolicyVersion).HasMaxLength(32);
            e.HasOne<LeaderRecord>().WithMany().HasForeignKey(x => x.RecordId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Source>().WithMany().HasForeignKey(x => x.SourceId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.RecordId);
            Timestamps(e, updated: false);
        });
        // 生平缺口（ARCHITECTURE §16.4.2，B1）。I5 trigger 在 migration 以 SQL 建立。
        b.Entity<LeaderBioGap>(e =>
        {
            e.ToTable("leader_bio_gaps", t =>
            {
                t.HasCheckConstraint("ck_leader_bio_gaps_gap_kind", InList("gap_kind", LeaderBioGapKinds.All));
                t.HasCheckConstraint("ck_leader_bio_gaps_target", $"target ~ '{LeaderBioGapKinds.TargetPattern}'");
                t.HasCheckConstraint("ck_leader_bio_gaps_field_target",
                    "target NOT LIKE 'field:%' OR " + InList("substr(target, 7)", LeaderBioFields.All));
                t.HasCheckConstraint("ck_leader_bio_gaps_candidate_citations_array",
                    "candidate_citations IS NULL OR jsonb_typeof(candidate_citations) = 'array'");
                t.HasCheckConstraint("ck_leader_bio_gaps_resolved_by", "resolved_by_citation_id IS NULL OR resolved_at IS NOT NULL");
                t.HasCheckConstraint("ck_leader_bio_gaps_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Target).HasMaxLength(64);
            e.Property(x => x.GapKind).HasMaxLength(24);
            e.Property(x => x.CandidateCitations).HasColumnType("jsonb");
            e.HasOne<LeaderBio>().WithMany().HasForeignKey(x => x.BioId).OnDelete(DeleteBehavior.Restrict);
            // 同人同目標同種類，未解決且未撤回者只能一筆（回填可重跑、不重複）。
            e.HasIndex(x => new { x.BioId, x.Target, x.GapKind }).IsUnique()
                .HasFilter("resolved_at IS NULL AND retracted_at IS NULL");
            Timestamps(e, updated: false);
        });
        // 生平 C 級補充區（§2「C 級補充區」）：只收 Wikipedia 網址、引文 ≤80 字、日期附精度。I5 trigger 在 migration 以 SQL 建立。
        b.Entity<LeaderBioSupplementC>(e =>
        {
            e.ToTable("leader_bio_supplement_c", t =>
            {
                t.HasCheckConstraint("ck_leader_bio_supplement_c_kind", "kind IN ('clause', 'date')");
                t.HasCheckConstraint("ck_leader_bio_supplement_c_shape",
                    "(kind = 'clause' AND text IS NOT NULL AND value IS NULL) OR (kind = 'date' AND value IS NOT NULL AND value_precision IN ('day', 'month', 'year'))");
                t.HasCheckConstraint("ck_leader_bio_supplement_c_target",
                    "target = 'paragraph:length' OR target ~ '^(position|role):[^:]+\\.(start|end)$'");
                t.HasCheckConstraint("ck_leader_bio_supplement_c_url", "url ~ '^https://[a-z-]+\\.wikipedia\\.org/'");
                t.HasCheckConstraint("ck_leader_bio_supplement_c_quote", "btrim(quote) <> '' AND char_length(quote) <= 80");
                t.HasCheckConstraint("ck_leader_bio_supplement_c_text_object", "text IS NULL OR jsonb_typeof(text) = 'object'");
                t.HasCheckConstraint("ck_leader_bio_supplement_c_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Kind).HasMaxLength(8);
            e.Property(x => x.Target).HasMaxLength(128);
            e.Property(x => x.Text).HasColumnType("jsonb");
            e.Property(x => x.ValuePrecision).HasMaxLength(8);
            e.Property(x => x.Url).HasMaxLength(1000);
            e.Property(x => x.WikiLang).HasMaxLength(16);
            e.Property(x => x.QuoteLang).HasMaxLength(16);
            e.Property(x => x.SeedKey).HasMaxLength(64);
            e.HasOne<LeaderBio>().WithMany().HasForeignKey(x => x.BioId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => new { x.BioId, x.SeedKey }).IsUnique().HasFilter("retracted_at IS NULL");
            Timestamps(e, updated: false);
        });
        // 領導人紀錄（leader_records；2026-11-03 試驗，AI 提案・待拍板）。I5 trigger 在 migration 以 SQL 建立。
        b.Entity<LeaderRecord>(e =>
        {
            e.ToTable("leader_records", t =>
            {
                t.HasCheckConstraint("ck_leader_records_role", InList("role", LeaderRoles.All));
                t.HasCheckConstraint("ck_leader_records_name_not_blank", "btrim(name) <> ''");
                t.HasCheckConstraint("ck_leader_records_source_not_blank", "btrim(source) <> ''");
                t.HasCheckConstraint("ck_leader_records_start_bounded", "NOT lower_inf(valid_period) AND NOT isempty(valid_period)");
                t.HasCheckConstraint("ck_leader_records_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.Role).HasMaxLength(32);
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.Verified).HasDefaultValue(false);
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.RegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<LeaderBio>().WithMany().HasForeignKey(x => x.PersonId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.RegimeId);
            e.HasIndex(x => x.PersonId).HasFilter("person_id IS NOT NULL");
            e.HasIndex(x => x.ValidPeriod).HasMethod("gist");
            Timestamps(e, updated: false);
        });
        // 佔領歸屬（主權圖層依佔領國上色；2026-10-31 試驗，AI 提案・待拍板）。EXCLUDE 與 I5 trigger 在 migration 以 SQL 建立。
        b.Entity<OccupationAttribution>(e =>
        {
            e.ToTable("occupation_attributions", t =>
            {
                t.HasCheckConstraint("ck_occupation_attributions_distinct_regimes", "occupied_regime_id <> occupier_regime_id");
                t.HasCheckConstraint("ck_occupation_attributions_control_kind", InList("control_kind", OccupationControlKinds.All));
                t.HasCheckConstraint("ck_occupation_attributions_start_bounded", "NOT lower_inf(valid_period) AND NOT isempty(valid_period)");
                t.HasCheckConstraint("ck_occupation_attributions_note_object", "note IS NULL OR jsonb_typeof(note) = 'object'");
                t.HasCheckConstraint("ck_occupation_attributions_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
            });
            e.Property(x => x.Id).HasDefaultValueSql("gen_random_uuid()");
            e.Property(x => x.ValidPeriod).HasColumnType("daterange");
            e.Property(x => x.ControlKind).HasMaxLength(24);
            e.Property(x => x.Note).HasColumnType("jsonb");
            e.Property(x => x.Version).HasDefaultValue(0);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.OccupiedRegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<Regime>().WithMany().HasForeignKey(x => x.OccupierRegimeId).OnDelete(DeleteBehavior.Restrict);
            e.HasOne<HistoricalEvent>().WithMany().HasForeignKey(x => x.BasisEventId).OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.ValidPeriod).HasMethod("gist");
            Timestamps(e, updated: false);
        });
        BattleModel.Configure(b);
        BioDetailModel.Configure(b);
    }
}
