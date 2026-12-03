using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace WorldLine.Api.Infrastructure.Migrations
{
    /// <summary>事後追加事件引用（Tai 2026-11-25，比照 EventParticipantAppend）：event_citations 加 added_at、addition_note（追加理由）。原有 I5 trigger（不可改、不可刪）不變；新增可為 NULL 的欄位不改寫既有列，不觸發 UPDATE trigger。</summary>
    public partial class EventCitationAppend : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<DateTimeOffset>(
                name: "added_at",
                table: "event_citations",
                type: "timestamp with time zone",
                nullable: true);

            migrationBuilder.AddColumn<string>(
                name: "addition_note",
                table: "event_citations",
                type: "jsonb",
                nullable: true);

            migrationBuilder.AddCheckConstraint(
                name: "ck_event_citations_addition",
                table: "event_citations",
                sql: "(added_at IS NULL) = (addition_note IS NULL) AND (addition_note IS NULL OR jsonb_typeof(addition_note) = 'object')");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            throw new NotSupportedException("EventCitationAppend 不支援 Down（會刪除追加理由）；請改開新資料庫。");
        }
    }
}
