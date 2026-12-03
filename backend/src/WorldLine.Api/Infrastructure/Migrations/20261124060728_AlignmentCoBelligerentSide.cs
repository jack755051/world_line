using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace WorldLine.Api.Infrastructure.Migrations
{
    /// <inheritdoc />
    public partial class AlignmentCoBelligerentSide : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<string>(
                name: "side",
                table: "regime_alignments",
                type: "character varying(16)",
                maxLength: 16,
                nullable: true);

            // 共同交戰必填站哪一邊；撤回的切片不受限（I5：切片寫入後不可改，舊的共同交戰切片沒有 side，只能撤回後重寫）。
            // 以 NOT VALID 加上：不改、不檢查既有資料。既有未撤回的共同交戰切片（開發庫只有維琪法國）要用 API 撤回後帶 side 重寫，
            // 之後再執行 ALTER TABLE regime_alignments VALIDATE CONSTRAINT ck_regime_alignments_side;
            migrationBuilder.Sql(
                "ALTER TABLE regime_alignments ADD CONSTRAINT ck_regime_alignments_side CHECK (retracted_at IS NOT NULL OR " +
                "(camp <> 'co_belligerent' AND side IS NULL) OR " +
                "(camp = 'co_belligerent' AND system = 'ww1' AND side IN ('entente', 'central')) OR " +
                "(camp = 'co_belligerent' AND system = 'ww2' AND side IN ('axis', 'allies'))) NOT VALID;");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropCheckConstraint(
                name: "ck_regime_alignments_side",
                table: "regime_alignments");

            migrationBuilder.DropColumn(
                name: "side",
                table: "regime_alignments");
        }
    }
}
