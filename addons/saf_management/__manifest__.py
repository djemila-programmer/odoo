{
    "name": "Gestion SAF",
    "version": "19.0.1.0.0",
    "category": "Opérations/Transport",
    "summary": "Gestion intégrée du parc automobile, transport, stocks, RH et finances SAF",
    "description": "ERP métier SAF avec tableau de bord et rapport mensuel basé sur les 50 indicateurs SAF.",
    "author": "SAF",
    "license": "LGPL-3",
    "depends": ["base", "web", "mail", "sale_management", "purchase", "stock", "account"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/sites.xml",
        "views/saf_views.xml",
        "views/menu.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "saf_management/static/src/js/dashboard.js",
            "saf_management/static/src/xml/dashboard.xml",
            "saf_management/static/src/scss/saf.scss",
        ],
    },
    "application": True,
    "installable": True,
}
