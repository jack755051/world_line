using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace WorldLine.Api.Infrastructure.Migrations
{
    /// <summary>生平 C 級補充區（docs/source-rules.md §2；Tai 2026-12-03「做 C 級補充入庫跟前端顯示」）：新表＋I5 trigger。</summary>
    public partial class BioSupplementC : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "leader_bio_supplement_c",
                columns: table => new
                {
                    id = table.Column<Guid>(type: "uuid", nullable: false, defaultValueSql: "gen_random_uuid()"),
                    bio_id = table.Column<Guid>(type: "uuid", nullable: false),
                    kind = table.Column<string>(type: "character varying(8)", maxLength: 8, nullable: false),
                    target = table.Column<string>(type: "character varying(128)", maxLength: 128, nullable: false),
                    text = table.Column<string>(type: "jsonb", nullable: true),
                    value = table.Column<DateOnly>(type: "date", nullable: true),
                    value_precision = table.Column<string>(type: "character varying(8)", maxLength: 8, nullable: true),
                    url = table.Column<string>(type: "character varying(1000)", maxLength: 1000, nullable: false),
                    wiki_lang = table.Column<string>(type: "character varying(16)", maxLength: 16, nullable: false),
                    quote = table.Column<string>(type: "text", nullable: false),
                    quote_lang = table.Column<string>(type: "character varying(16)", maxLength: 16, nullable: true),
                    locator = table.Column<string>(type: "text", nullable: false),
                    accessed_on = table.Column<DateOnly>(type: "date", nullable: false),
                    seed_key = table.Column<string>(type: "character varying(64)", maxLength: 64, nullable: false),
                    retracted_at = table.Column<DateTimeOffset>(type: "timestamp with time zone", nullable: true),
                    retraction_reason = table.Column<string>(type: "text", nullable: true),
                    created_at = table.Column<DateTimeOffset>(type: "timestamp with time zone", nullable: false, defaultValueSql: "now()")
                },
                constraints: table =>
                {
                    table.PrimaryKey("pk_leader_bio_supplement_c", x => x.id);
                    table.CheckConstraint("ck_leader_bio_supplement_c_kind", "kind IN ('clause', 'date')");
                    table.CheckConstraint("ck_leader_bio_supplement_c_quote", "btrim(quote) <> '' AND char_length(quote) <= 80");
                    table.CheckConstraint("ck_leader_bio_supplement_c_retraction_reason", "retracted_at IS NULL OR retraction_reason IS NOT NULL");
                    table.CheckConstraint("ck_leader_bio_supplement_c_shape", "(kind = 'clause' AND text IS NOT NULL AND value IS NULL) OR (kind = 'date' AND value IS NOT NULL AND value_precision IN ('day', 'month', 'year'))");
                    table.CheckConstraint("ck_leader_bio_supplement_c_target", "target = 'paragraph:length' OR target ~ '^(position|role):[^:]+\\.(start|end)$'");
                    table.CheckConstraint("ck_leader_bio_supplement_c_text_object", "text IS NULL OR jsonb_typeof(text) = 'object'");
                    table.CheckConstraint("ck_leader_bio_supplement_c_url", "url ~ '^https://[a-z-]+\\.wikipedia\\.org/'");
                    table.ForeignKey(
                        name: "fk_leader_bio_supplement_c_leader_bios_bio_id",
                        column: x => x.bio_id,
                        principalTable: "leader_bios",
                        principalColumn: "id",
                        onDelete: ReferentialAction.Restrict);
                });

            migrationBuilder.CreateIndex(
                name: "ix_leader_bio_supplement_c_bio_id_seed_key",
                table: "leader_bio_supplement_c",
                columns: new[] { "bio_id", "seed_key" },
                unique: true,
                filter: "retracted_at IS NULL");

            // I5：補充條目只能撤回，不能 DELETE；撤回不可撤銷。
            migrationBuilder.Sql("""
                CREATE OR REPLACE FUNCTION fn_leader_bio_supplement_c_guard()
                RETURNS trigger LANGUAGE plpgsql AS $$
                BEGIN
                    IF TG_OP = 'DELETE' THEN
                        RAISE EXCEPTION 'leader_bio_supplement_c I5: 不可刪除，請改用撤回（id: %）', OLD.id;
                    END IF;
                    IF OLD.retracted_at IS NOT NULL AND NEW.retracted_at IS NULL THEN
                        RAISE EXCEPTION 'leader_bio_supplement_c I5: retracted_at 不可撤銷（id: %）', OLD.id;
                    END IF;
                    RETURN NEW;
                END;
                $$;
                CREATE TRIGGER trg_leader_bio_supplement_c_guard
                BEFORE UPDATE OR DELETE ON leader_bio_supplement_c
                FOR EACH ROW EXECUTE FUNCTION fn_leader_bio_supplement_c_guard();
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("DROP TRIGGER IF EXISTS trg_leader_bio_supplement_c_guard ON leader_bio_supplement_c; DROP FUNCTION IF EXISTS fn_leader_bio_supplement_c_guard();");
            migrationBuilder.DropTable(
                name: "leader_bio_supplement_c");
        }
    }
}
