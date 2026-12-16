/** @odoo-module **/
import { Component, onWillStart, onWillUnmount, useEffect, useRef, useState } from "@odoo/owl";
import { loadBundle } from "@web/core/assets";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

// Palette officielle « Dark Premium Corporate »
const C = {
    navy: "#17243A",
    navy2: "#24364F",
    orange: "#D97706",
    white: "#FFFFFF",
    grey: "#F1F3F7",
    text: "#64748B",
    green: "#16A34A",
    red: "#DC2626",
    blue: "#2563EB",
    violet: "#7C3AED",
    yellow: "#EAB308",
};

const MONTHS = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août",
    "Septembre", "Octobre", "Novembre", "Décembre"];
const STATE_LABEL = { draft: "Brouillon", submitted: "Soumis", validated: "Validé", refused: "Refusé" };

export class SafDashboard extends Component {
    static template = "saf_management.Dashboard";
    static props = { "*": true };

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        const now = new Date();
        this.state = useState({
            loading: true,
            data: null,
            month: now.getMonth() + 1,
            year: now.getFullYear(),
            site: "",
            anim: {},
        });
        this.months = MONTHS;
        this.years = [now.getFullYear() - 3, now.getFullYear() - 2, now.getFullYear() - 1,
            now.getFullYear(), now.getFullYear() + 1];
        this.refs = {
            trend: useRef("trend"),
            sites: useRef("sites"),
            finance: useRef("finance"),
            fleet: useRef("fleet"),
            unpaid: useRef("unpaid"),
        };
        this.charts = [];
        this._raf = null;
        this._loaded = false;

        onWillStart(async () => {
            await loadBundle("web.chartjs_lib");
            await this.load();
        });
        useEffect(
            () => {
                this.renderCharts();
                return () => this.destroyCharts();
            },
            () => [this.state.data]
        );
        onWillUnmount(() => {
            if (this._raf) {
                cancelAnimationFrame(this._raf);
            }
        });
    }

    // ------------------------------------------------------------------ données
    async load() {
        this.state.loading = true;
        const first = !this._loaded;
        const data = await this.orm.call("saf.dashboard", "get_data",
            first ? [false, false, this.state.site || false] : [this.state.month, this.state.year, this.state.site || false]);
        this._loaded = true;
        this.state.month = data.period.month;
        this.state.year = data.period.year;
        if (!this.years.includes(data.period.year)) {
            this.years = [...this.years, data.period.year].sort();
        }
        this.state.data = data;
        this.state.loading = false;
        this.animateNumbers();
    }

    onPeriodChange(ev, field) {
        this.state[field] = field === "site" ? ev.target.value : parseInt(ev.target.value, 10);
        this.load();
    }

    // -------------------------------------------------------------- animations
    animateNumbers() {
        const k = this.state.data.kpi;
        const keys = ["vehicles_total", "vehicles_active", "vehicles_immobilised", "trips", "fuel_liters",
            "expenses"];
        const target = {};
        for (const key of keys) {
            target[key] = k[key] || 0;
        }
        const start = performance.now();
        const duration = 800;
        if (this._raf) {
            cancelAnimationFrame(this._raf);
        }
        const step = (now) => {
            const t = Math.min(1, (now - start) / duration);
            const ease = 1 - Math.pow(1 - t, 3);
            for (const key of keys) {
                this.state.anim[key] = target[key] * ease;
            }
            if (t < 1) {
                this._raf = requestAnimationFrame(step);
            }
        };
        this._raf = requestAnimationFrame(step);
    }

    // ------------------------------------------------------------- formatage
    int(n) {
        return new Intl.NumberFormat("fr-FR").format(Math.round(n || 0));
    }

    short(n) {
        n = n || 0;
        const abs = Math.abs(n);
        const f = (v, s) => new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 2 }).format(v) + " " + s;
        if (abs >= 1e9) {
            return f(n / 1e9, "Md");
        }
        if (abs >= 1e6) {
            return f(n / 1e6, "M");
        }
        if (abs >= 1e4) {
            return f(n / 1e3, "k");
        }
        return this.int(n);
    }

    delta(cur, prev, goodWhenUp = true) {
        if (!prev) {
            return null;
        }
        const pct = ((cur - prev) / Math.abs(prev)) * 100;
        const up = pct >= 0;
        return {
            arrow: up ? "fa-arrow-up" : "fa-arrow-down",
            text: (up ? "+" : "−") + Math.abs(pct).toFixed(0) + "%",
            cls: up === goodWhenUp ? "is-good" : "is-bad",
        };
    }

    stateLabel(s) {
        return STATE_LABEL[s] || s;
    }

    ago(iso) {
        const diff = (Date.now() - new Date(iso).getTime()) / 60000;
        if (diff < 1) {
            return "À l'instant";
        }
        if (diff < 60) {
            return `Il y a ${Math.round(diff)} min`;
        }
        if (diff < 1440) {
            return `Il y a ${Math.round(diff / 60)} h`;
        }
        return `Il y a ${Math.round(diff / 1440)} j`;
    }

    get siteLabel() {
        const d = this.state.data;
        const s = d && d.sites.find((x) => x.key === d.site);
        return s ? s.name : "Tous les sites";
    }

    get sitesTotal() {
        const b = this.state.data.by_site;
        return (b.abidjan || 0) + (b.bobo || 0) + (b.ouaga || 0);
    }

    // -------------------------------------------------------------- navigation
    openList(name, model, domain = []) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name,
            res_model: model,
            views: [[false, "list"], [false, "form"]],
            domain,
            target: "current",
        });
    }

    openForm(name, model) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name,
            res_model: model,
            views: [[false, "form"]],
            target: "current",
        });
    }

    newReport() {
        this.action.doAction("saf_management.action_saf_report_create_wizard");
    }

    openReport(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Rapport mensuel",
            res_model: "saf.report",
            res_id: id,
            views: [[false, "form"]],
            target: "current",
        });
    }

    onAlert(key) {
        const map = {
            immobilised: () => this.openList("Camions immobilisés", "saf.vehicle", [["state", "=", "immobilised"]]),
            stock: () => this.openList("Stocks sous le seuil", "saf.stock.item", [["below_min", "=", true]]),
            pending: () => this.openList("Rapports à valider", "saf.report", [["state", "=", "submitted"]]),
            unpaid: () => this.openList("Factures impayées", "saf.invoice", [["state", "!=", "paid"]]),
            late: () => this.openList("Rapports en retard", "saf.report", [["is_late", "=", true]]),
            fuel: () => this.openList("Carburant", "saf.fuel"),
        };
        (map[key] || (() => {}))();
    }

    // ----------------------------------------------------------------- graphiques
    destroyCharts() {
        for (const c of this.charts) {
            c.destroy();
        }
        this.charts = [];
    }

    renderCharts() {
        const d = this.state.data;
        if (!d || !window.Chart) {
            return;
        }
        this.destroyCharts();
        const Chart = window.Chart;
        const css = getComputedStyle(document.body);
        Chart.defaults.color = C.text;
        Chart.defaults.font.family = css.fontFamily;
        Chart.defaults.font.size = 12;
        const grid = "rgba(100, 116, 139, 0.16)";
        const fcfa = (v) => this.short(v);
        const add = (ref, config) => {
            if (ref.el) {
                this.charts.push(new Chart(ref.el, config));
            }
        };
        const common = { responsive: true, maintainAspectRatio: false };
        const legend = { position: "top", align: "end", labels: { usePointStyle: true, boxWidth: 8, padding: 14 } };

        // 1. Activité mensuelle : chargements (barres) + carburant (courbe orange)
        add(this.refs.trend, {
            type: "bar",
            data: {
                labels: d.trend.labels,
                datasets: [
                    { type: "line", label: "Carburant (F CFA)", data: d.trend.fuel, yAxisID: "y1",
                      borderColor: C.orange, backgroundColor: C.orange, tension: 0.35,
                      pointRadius: 4, pointHoverRadius: 6, borderWidth: 3 },
                    { type: "bar", label: "Chargements", data: d.trend.trips, yAxisID: "y",
                      backgroundColor: C.blue, borderRadius: 6, maxBarThickness: 40 },
                ],
            },
            options: {
                ...common,
                interaction: { mode: "index", intersect: false },
                plugins: { legend },
                scales: {
                    x: { grid: { display: false } },
                    y: { beginAtZero: true, grid: { color: grid }, ticks: { precision: 0 } },
                    y1: { position: "right", beginAtZero: true, grid: { display: false }, ticks: { callback: fcfa } },
                },
            },
        });

        // 2. Répartition par site (anneau)
        add(this.refs.sites, {
            type: "doughnut",
            data: {
                labels: ["Ouagadougou", "Bobo-Dioulasso", "Abidjan"],
                datasets: [{
                    data: [d.by_site.ouaga, d.by_site.bobo, d.by_site.abidjan],
                    backgroundColor: [C.blue, C.orange, C.green], borderWidth: 0, hoverOffset: 6,
                }],
            },
            options: { ...common, cutout: "70%", plugins: { legend: { display: false } } },
        });

        // 3. Situation financière : recettes vs dépenses (données saisies)
        add(this.refs.finance, {
            type: "line",
            data: {
                labels: d.trend.labels,
                datasets: [
                    { label: "Recettes", data: d.trend.revenue, borderColor: C.green, backgroundColor: "rgba(22,163,74,.10)",
                      fill: true, tension: 0.35, pointRadius: 4, borderWidth: 3 },
                    { label: "Dépenses", data: d.trend.expenses, borderColor: C.orange, backgroundColor: "rgba(217,119,6,.08)",
                      fill: true, tension: 0.35, pointRadius: 4, borderWidth: 3 },
                ],
            },
            options: {
                ...common,
                interaction: { mode: "index", intersect: false },
                plugins: { legend: { position: "top", align: "end", labels: { usePointStyle: true, boxWidth: 8 } },
                    tooltip: { callbacks: { label: (c) => ` ${c.dataset.label} : ${this.int(c.parsed.y)} F CFA` } } },
                scales: { x: { grid: { display: false } }, y: { beginAtZero: true, grid: { color: grid }, ticks: { callback: fcfa } } },
            },
        });

        // 4. État du parc
        add(this.refs.fleet, {
            type: "doughnut",
            data: {
                labels: ["Actifs", "Immobilisés", "Hors service"],
                datasets: [{
                    data: [d.fleet.active, d.fleet.immobilised, d.fleet.out],
                    backgroundColor: [C.green, C.red, "#94A3B8"], borderWidth: 0, hoverOffset: 6,
                }],
            },
            options: { ...common, cutout: "68%", plugins: { legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 8, padding: 12 } } } },
        });

        // 5. Impayés par fournisseur
        add(this.refs.unpaid, {
            type: "bar",
            data: {
                labels: d.unpaid_chart.labels,
                datasets: [{
                    label: "Reste à payer", data: d.unpaid_chart.values,
                    backgroundColor: [C.red, C.orange, C.blue, C.green, C.navy2, "#94A3B8"],
                    borderRadius: 6, maxBarThickness: 24,
                }],
            },
            options: {
                ...common,
                indexAxis: "y",
                plugins: { legend: { display: false },
                    tooltip: { callbacks: { label: (c) => ` ${this.int(c.parsed.x)} F CFA` } } },
                scales: { x: { grid: { color: grid }, ticks: { callback: fcfa } }, y: { grid: { display: false } } },
            },
        });
    }
}

registry.category("actions").add("saf_management.dashboard", SafDashboard);
