using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace WorldLine.Api.Infrastructure.Migrations
{
    /// <inheritdoc />
    public partial class AlignmentSystems : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropCheckConstraint(
                name: "ck_regime_alignments_camp",
                table: "regime_alignments");

            migrationBuilder.AddColumn<string>(
                name: "system",
                table: "regime_alignments",
                type: "character varying(8)",
                maxLength: 8,
                nullable: false,
                defaultValue: "ww2");

            migrationBuilder.AddCheckConstraint(
                name: "ck_regime_alignments_camp",
                table: "regime_alignments",
                sql: "(system = 'ww1' AND camp IN ('entente', 'central', 'co_belligerent', 'neutral')) OR (system = 'ww2' AND camp IN ('axis', 'allies', 'co_belligerent', 'neutral'))");

            migrationBuilder.AddCheckConstraint(
                name: "ck_regime_alignments_system",
                table: "regime_alignments",
                sql: "system IN ('ww1', 'ww2')");

            // 憲法 §6「陣營」（2026-11-24）：同一政權在「同一體系」的有效切片不可重疊，不同體系互不影響。
            // 既有列由 AddColumn 的 default 補為 ww2（ADD COLUMN … DEFAULT 不觸發 I5 的 UPDATE trigger）。btree_gist 已於 M0Schema 啟用。
            migrationBuilder.Sql("""
                ALTER TABLE regime_alignments DROP CONSTRAINT ex_regime_alignments_no_overlap;
                ALTER TABLE regime_alignments
                  ADD CONSTRAINT ex_regime_alignments_no_overlap
                  EXCLUDE USING gist (regime_id WITH =, system WITH =, valid_period WITH &&) WHERE (retracted_at IS NULL);
                """);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            // 若同一政權已有跨體系重疊的切片，還原舊的（不分體系）EXCLUDE 會失敗；屆時須先處理資料。
            migrationBuilder.Sql("""
                ALTER TABLE regime_alignments DROP CONSTRAINT ex_regime_alignments_no_overlap;
                ALTER TABLE regime_alignments
                  ADD CONSTRAINT ex_regime_alignments_no_overlap
                  EXCLUDE USING gist (regime_id WITH =, valid_period WITH &&) WHERE (retracted_at IS NULL);
                """);

            migrationBuilder.DropCheckConstraint(
                name: "ck_regime_alignments_camp",
                table: "regime_alignments");

            migrationBuilder.DropCheckConstraint(
                name: "ck_regime_alignments_system",
                table: "regime_alignments");

            migrationBuilder.DropColumn(
                name: "system",
                table: "regime_alignments");

            migrationBuilder.AddCheckConstraint(
                name: "ck_regime_alignments_camp",
                table: "regime_alignments",
                sql: "camp IN ('axis', 'allies', 'co_belligerent', 'neutral')");
        }
    }
}
