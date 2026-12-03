using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace WorldLine.Api.Infrastructure.Migrations
{
    /// <inheritdoc />
    public partial class PortraitLicensePdOther : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropCheckConstraint(
                name: "ck_leader_bios_portrait_license",
                table: "leader_bios");

            migrationBuilder.AddCheckConstraint(
                name: "ck_leader_bios_portrait_license",
                table: "leader_bios",
                sql: "portrait_license_code IS NULL OR portrait_license_code IN ('cc_by', 'cc_by_sa', 'cc0', 'pd_expired', 'pd_other', 'us_federal_pd')");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropCheckConstraint(
                name: "ck_leader_bios_portrait_license",
                table: "leader_bios");

            migrationBuilder.AddCheckConstraint(
                name: "ck_leader_bios_portrait_license",
                table: "leader_bios",
                sql: "portrait_license_code IS NULL OR portrait_license_code IN ('cc_by', 'cc_by_sa', 'cc0', 'pd_expired', 'us_federal_pd')");
        }
    }
}
