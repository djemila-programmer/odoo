/** @odoo-module **/
import { Component, onMounted, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useBus, useService } from "@web/core/utils/hooks";

const SAF_ROOT_XMLID = "saf_management.menu_saf_root";

// Icônes cohérentes avec le transport et la logistique (FontAwesome fourni par Odoo)
const ICONS = {
    "saf_management.menu_saf_dashboard": "fa-th-large",
    "saf_management.menu_saf_fleet": "fa-truck",
    "saf_management.menu_saf_transport": "fa-road",
    "saf_management.menu_saf_fuel_root": "fa-tint",
    "saf_management.menu_saf_maint": "fa-wrench",
    "saf_management.menu_saf_purchase": "fa-handshake-o",
    "saf_management.menu_saf_finance": "fa-money",
    "saf_management.menu_saf_reports": "fa-file-text-o",
    "saf_management.menu_saf_config": "fa-cog",
};

/**
 * Barre latérale bleu nuit de SAF Management.
 * Composant principal (main_components) : aucune modification du code source d'Odoo.
 * Elle n'est visible que lorsque l'application SAF Management est ouverte ; le thème
 * (classe `o_saf_theme` sur <body>) est activé/désactivé en même temps.
 */
export class SafSidebar extends Component {
    static template = "saf_management.Sidebar";
    static props = {};

    setup() {
        this.menu = useService("menu");
        this.action = useService("action");
        this.state = useState({ visible: false, items: [], open: null, activeId: null });
        useBus(this.env.bus, "MENUS:APP-CHANGED", () => this.sync());
        useBus(this.env.bus, "ACTION_MANAGER:UI-UPDATED", () => this.syncActive());
        onMounted(() => this.sync());
    }

    sync() {
        const app = this.menu.getCurrentApp();
        const isSaf = !!app && (app.xmlid === SAF_ROOT_XMLID || app.name === "SAF Management");
        document.body.classList.toggle("o_saf_theme", isSaf);
        this.state.visible = isSaf;
        if (isSaf) {
            const tree = this.menu.getMenuAsTree(app.id);
            this.state.items = tree.childrenTree || [];
            this.syncActive();
        } else {
            this.state.items = [];
        }
    }

    syncActive() {
        if (!this.state.visible) {
            return;
        }
        const ctrl = this.action.currentController;
        const actionId = ctrl && ctrl.action && ctrl.action.id;
        let found = null;
        const walk = (items) => {
            for (const it of items) {
                if (actionId && it.actionID === actionId) {
                    found = it;
                }
                if (it.childrenTree && it.childrenTree.length) {
                    walk(it.childrenTree);
                }
            }
        };
        walk(this.state.items);
        if (found) {
            this.state.activeId = found.id;
            const parent = this.state.items.find((i) => (i.childrenTree || []).some((c) => c.id === found.id));
            if (parent) {
                this.state.open = parent.id;
            }
        }
    }

    icon(item) {
        return ICONS[item.xmlid] || "fa-circle-o";
    }

    isActive(item) {
        if (this.state.activeId === item.id) {
            return true;
        }
        return (item.childrenTree || []).some((c) => c.id === this.state.activeId);
    }

    onItem(item) {
        if (item.childrenTree && item.childrenTree.length) {
            this.state.open = this.state.open === item.id ? null : item.id;
            return;
        }
        this.state.activeId = item.id;
        this.menu.selectMenu(item);
    }

    onSubItem(child) {
        this.state.activeId = child.id;
        this.menu.selectMenu(child);
    }
}

registry.category("main_components").add("saf_management.Sidebar", { Component: SafSidebar });
