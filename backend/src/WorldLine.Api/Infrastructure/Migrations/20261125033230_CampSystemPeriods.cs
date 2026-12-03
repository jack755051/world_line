using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace WorldLine.Api.Infrastructure.Migrations
{
    /// <inheritdoc />
    public partial class CampSystemPeriods : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "camp_system_periods",
                columns: table => new
                {
                    system = table.Column<string>(type: "character varying(8)", maxLength: 8, nullable: false),
                    start_event_id = table.Column<Guid>(type: "uuid", nullable: false),
                    end_event_id = table.Column<Guid>(type: "uuid", nullable: false),
                    note = table.Column<string>(type: "text", nullable: true),
                    created_at = table.Column<DateTimeOffset>(type: "timestamp with time zone", nullable: false, defaultValueSql: "now()")
                },
                constraints: table =>
                {
                    table.PrimaryKey("pk_camp_system_periods", x => x.system);
                    table.CheckConstraint("ck_camp_system_periods_system", "system IN ('ww1', 'ww2')");
                    table.ForeignKey(
                        name: "fk_camp_system_periods_historical_events_end_event_id",
                        column: x => x.end_event_id,
                        principalTable: "historical_events",
                        principalColumn: "id",
                        onDelete: ReferentialAction.Restrict);
                    table.ForeignKey(
                        name: "fk_camp_system_periods_historical_events_start_event_id",
                        column: x => x.start_event_id,
                        principalTable: "historical_events",
                        principalColumn: "id",
                        onDelete: ReferentialAction.Restrict);
                });

            migrationBuilder.CreateIndex(
                name: "ix_camp_system_periods_end_event_id",
                table: "camp_system_periods",
                column: "end_event_id");

            migrationBuilder.CreateIndex(
                name: "ix_camp_system_periods_start_event_id",
                table: "camp_system_periods",
                column: "start_event_id");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "camp_system_periods");
        }
    }
}
