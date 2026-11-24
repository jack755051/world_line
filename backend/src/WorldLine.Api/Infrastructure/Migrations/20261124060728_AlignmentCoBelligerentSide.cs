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

            // 既有的共同交戰切片在這之前只有維琪法國（1940-07-11 起，與軸心合作），補成 axis 一方，
            // 否則新的檢查約束會擋。撤回的切片一樣要補（約束不分有效與否）。
            migrationBuilder.Sql("UPDATE regime_alignments SET side = 'axis' WHERE camp = 'co_belligerent' AND system = 'ww2';");

            migrationBuilder.AddCheckConstraint(
                name: "ck_regime_alignments_side",
                table: "regime_alignments",
                sql: "(camp <> 'co_belligerent' AND side IS NULL) OR (camp = 'co_belligerent' AND system = 'ww1' AND side IN ('entente', 'central')) OR (camp = 'co_belligerent' AND system = 'ww2' AND side IN ('axis', 'allies'))");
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
