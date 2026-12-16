/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, onWillStart, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

class SafDashboard extends Component {
    static template = "saf_management.SafDashboard";
    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({ loading: true, vehicles: 0, activeVehicles: 0, stopped: 0, trips: 0, loads: 0, fuel: 0, maintenance: 0, sites: [] });
        onWillStart(async () => {
            const [vehicles, trips, loads, fuel, maintenance, sites] = await Promise.all([
                this.orm.searchRead("saf.vehicle", [], ["state", "site_id"]),
                this.orm.searchCount("saf.trip", [["state", "=", "done"]]),
                this.orm.searchCount("saf.loading", [["is_loaded", "=", true]]),
                this.orm.searchRead("saf.fuel", [], ["liters"]),
                this.orm.searchRead("saf.maintenance", [], ["amount"]),
                this.orm.searchRead("saf.site", [["active", "=", true]], ["name"])
            ]);
            this.state.vehicles = vehicles.length;
            this.state.activeVehicles = vehicles.filter(v => v.state !== "stopped" && v.state !== "maintenance").length;
            this.state.stopped = vehicles.filter(v => v.state === "stopped" || v.state === "maintenance").length;
            this.state.trips = trips;
            this.state.loads = loads;
            this.state.fuel = fuel.reduce((a, b) => a + (b.liters || 0), 0);
            this.state.maintenance = maintenance.reduce((a, b) => a + (b.amount || 0), 0);
            this.state.sites = sites;
            this.state.loading = false;
        });
    }
    open(model) {
        this.action.doAction({ type: "ir.actions.act_window", res_model: model, views: [[false, "list"], [false, "form"]], name: "Gestion SAF" });
    }
}
registry.category("actions").add("saf_management.dashboard", SafDashboard);
