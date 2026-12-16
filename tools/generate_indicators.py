# -*- coding: utf-8 -*-
"""Génère data/indicator_data.xml à partir du cahier des besoins SAF.

Les libellés d'origine (colonne label_original) sont recopiés TELS QUELS
du document « QUESTIONNAIRE DE FIN DE MOIS – SAF », fautes comprises.
Le libellé de travail (label) utilise {period} et {end} pour devenir dynamique.
"""
import os
from xml.sax.saxutils import escape

# (seq, numéro, catégorie, unité, libellé_origine, libellé_travail, part1, part2,
#  auto_key, dérivé, obligatoire, anomalie)
I = []
def add(seq, num, cat, unit, orig, label, p1="", p2="", auto="", derived=False,
        req=True, anomaly=""):
    I.append((seq, num, cat, unit, orig, label, p1, p2, auto, derived, req, anomaly))

D = "du 1er au 30 novembre"
add(1, 1, "transport", "count", f"Nombre de camion SAF chargé à Abidjan {D}",
    "Nombre de camions SAF chargés à Abidjan {period}", auto="trucks_loaded_abj")
add(2, 2, "transport", "count", "Nombre de camion chargé au compte de SOCODIFA du 1er au 30 novembre",
    "Nombre de camions chargés au compte de SOCODIFA {period}", auto="trucks_loaded_socodifa")
add(3, 3, "fuel", "amount", "Frais de carburant utilisé au compte de SAF à Abidjan du 1er au 30 novembre",
    "Frais de carburant utilisé au compte de SAF à Abidjan {period}", auto="fuel_amount_abj")
add(4, 4, "maintenance", "amount", "Le montant total de décaissement de l’entretient à Abidjan sur les camions SAF du 1er au 30 novembre",
    "Montant total décaissé pour l’entretien à Abidjan sur les camions SAF {period}", auto="maint_abj",
    anomaly="Faute d'orthographe dans l'original : « entretient ».")
add(5, 5, "transport", "count", "Le nombre de camion SAF ayant franchi la frontière de Niangoloko du 1er au 30 novembre",
    "Nombre de camions SAF ayant franchi la frontière de Niangoloko {period}", auto="crossed_border")
add(6, 6, "transport", "count", "Le nombre de camion SAF chargé n’ayant pas franchi la frontière de Niangoloko du 1er au 30 novembre",
    "Nombre de camions SAF chargés n’ayant pas franchi la frontière de Niangoloko {period}", auto="not_crossed")
add(7, 7, "fuel", "count", "Le carburant total consommé par SAF du 1er au 30 novembre.",
    "Carburant total consommé par SAF {period} (en litres)", auto="fuel_liters_total",
    anomaly="Unité non précisée dans l'original (litres supposés). À confirmer avec la direction.")
add(8, 8, "voucher", "count", "Le nombre de bon de sortie émis à Ouaga et à Bobo aux camions de SAF du 1er au 30 novembre.",
    "Nombre de bons de sortie émis à Ouaga et à Bobo aux camions SAF {period}", auto="vouchers_count")
add(9, 9, "voucher", "count", "Le nombre de bon émis aux camions de SAF du 1er au 30 novembre n’ayant pas fait l’objet de chargement.",
    "Nombre de bons émis aux camions SAF n’ayant pas fait l’objet de chargement {period}", auto="vouchers_unloaded_count")
add(10, 10, "voucher", "amount", "La valeur totale des bons de sortie émis du 01 au 30 novembre",
    "Valeur totale des bons de sortie émis {period}", auto="vouchers_value")
add(11, 11, "voucher", "amount", "La valeur totale des bons de sortie émis du 01 au 30 novembre qui n’ont pas subi l’objet de chargement",
    "Valeur totale des bons de sortie émis n’ayant pas fait l’objet de chargement {period}", auto="vouchers_unloaded_value")
add(12, 12, "maintenance", "amount", "La somme totale de l’entretien à Bobo du 1er au 30 novembre.",
    "Somme totale de l’entretien à Bobo {period}", auto="maint_bobo")
add(13, 13, "maintenance", "amount", "La somme totale de l’entretien à Ouaga du 1er au 30 novembre.",
    "Somme totale de l’entretien à Ouaga {period}", auto="maint_ouaga")
add(14, 14, "tire", "count", "Le nombre de pneus utilisé à Ouaga du 1er au 30 novembre.",
    "Nombre de pneus utilisés à Ouaga {period}", auto="tires_ouaga")
add(15, 15, "tire", "count", "Le nombre de pneus utilisé à Bobo du 1er au 30 novembre.",
    "Nombre de pneus utilisés à Bobo {period}", auto="tires_bobo")
add(16, 16, "tire", "count", "Le nombre de pneus utilisé à Abidjan du 1er au 30 novembre",
    "Nombre de pneus utilisés à Abidjan {period}", auto="tires_abj")
add(17, 17, "tire", "count", "Le nombre total de pneus utilisé du 1er au 30 novembre",
    "Nombre total de pneus utilisés {period}", auto="tires_total", derived=True,
    anomaly="Calculé automatiquement : n° 14 + n° 15 + n° 16.")
add(18, 18, "tire", "count", "Le stock de pneus au 30 novembre à ouaga et à bobo",
    "Stock de pneus au {end}", "Ouaga", "Bobo", auto="stock_tires",
    anomaly="Deux valeurs attendues (Ouaga et Bobo) sur une seule ligne dans l'original.")
add(19, 19, "tire", "count", "Le nombre filtre à l’entrepôt à Bobo et à Ouaga au 30novembre",
    "Nombre de filtres en entrepôt au {end}", "Bobo", "Ouaga", auto="stock_filters",
    anomaly="Deux valeurs attendues (Bobo et Ouaga). Date « 30novembre » mal saisie (espace manquant).")
add(20, 20, "maintenance", "count", "Le nombre de vidange sur camion Mercedes et sur sinotroc du 1er au 30 novembre",
    "Nombre de vidanges sur camions Mercedes et Sinotruk {period}", "Mercedes", "Sinotruk", auto="oil_changes",
    anomaly="Deux valeurs attendues (Mercedes et Sinotruk). « sinotroc » écrit ainsi dans l'original.")
add(21, 21, "transport", "count", "Le nombre de voyage fait localement sur les camions SAF du 1er au 30 novembre",
    "Nombre de voyages faits localement sur les camions SAF {period}", auto="local_trips")
add(22, 22, "transport", "count", "Le nombre de voyage fait localement sur les camions SAF du 1er au 30 novembre dans les entrepôts de socodifa",
    "Nombre de voyages faits localement sur les camions SAF dans les entrepôts de SOCODIFA {period}", auto="local_trips_socodifa")
add(23, 23, "treasury", "amount", "Le solde de caisse de SAF et le solde du compte en banque à la date 30 novembre à 19h",
    "Solde de caisse de SAF et solde du compte en banque au {end} à 19h", "Caisse", "Banque", auto="cash_bank",
    anomaly="Deux valeurs attendues (caisse et banque), à une heure précise (19h).")
add(24, 24, "supplier", "amount", "Le montant des factures impayés de SOFAO GROUPE au 30 novembre",
    "Montant des factures impayées de SOFAO GROUPE au {end}", auto="unpaid_sofao")
add(25, 25, "supplier", "amount", "Le montant des factures impayés de SOCODIFA au 31 novembre",
    "Montant des factures impayées de SOCODIFA au {end}", auto="unpaid_socodifa",
    anomaly="DATE IMPOSSIBLE dans l'original : « 31 novembre » n'existe pas (novembre a 30 jours). Interprété comme la fin de la période.")
add(26, 26, "treasury", "amount", "LE montant du préfinancement de SAF par SOCODIFA à Ouaga et à Abidjan au 30 novembre",
    "Montant du préfinancement de SAF par SOCODIFA à Ouaga et à Abidjan au {end}", "Ouaga", "Abidjan", auto="prefinancing",
    anomaly="Deux valeurs attendues (Ouaga et Abidjan).")
add(27, 27, "supplier", "amount", "Le montant de la facture du transport local de SOCODIFA au 30 novembre",
    "Montant de la facture du transport local de SOCODIFA au {end}", auto="invoice_local_transport")
add(28, 28, "supplier", "amount", "Le montant des factures impayés de la SITARAIL au 30 novembre",
    "Montant des factures impayées de la SITARAIL au {end}", auto="unpaid_sitarail")
add(29, 29, "supplier", "amount", "Le montant des factures impayés de la SONABHY au 30 novembre",
    "Montant des factures impayées de la SONABHY au {end}", auto="unpaid_sonabhy")
add(30, 30, "supplier", "amount", "La facture de auto master du mois de novembre",
    "Facture d’Auto Master du mois {month_label}", auto="invoice_automaster")
add(31, 31, "supplier", "amount", "La facture cumulée des autres fournisseurs du mois novembre",
    "Facture cumulée des autres fournisseurs du mois {month_label}", auto="invoice_others")
add(32, 32, "fuel", "count", "Le nombre de bon pris à la SONABHY du 1er au 30 novembre",
    "Nombre de bons pris à la SONABHY {period}", auto="sonabhy_vouchers")
add(33, 33, "transport", "count", "Le nombre de camion dépoté du 1er au 31 novembre",
    "Nombre de camions dépotés {period}", auto="trucks_unloaded",
    anomaly="DATE IMPOSSIBLE dans l'original : « 31 novembre » n'existe pas. Interprété comme le 30 novembre.")
add(34, 34, "transport", "count", "Le nombre de camion non dépoté du 1er au 30 novembre",
    "Nombre de camions non dépotés {period}", auto="trucks_not_unloaded")
add(35, 35, "tire", "text", "La liste des restes des pièces de rechange à l’entrepôt à Bobo et à Ouaga au 30 novembre",
    "Liste des restes des pièces de rechange en entrepôt à Bobo et à Ouaga au {end}", auto="spare_parts_list", req=False,
    anomaly="NUMÉRO EN DOUBLE : le n° 35 apparaît deux fois dans l'original (voir ligne suivante). Numéro conservé tel quel.")
add(36, 35, "fleet", "count", "Le nombre d’accident des camions SAF du 1er au 30 novembre",
    "Nombre d’accidents des camions SAF {period}", auto="accidents",
    anomaly="NUMÉRO EN DOUBLE : second « n° 35 » de l'original. Numéro d'origine conservé ; un rang technique distinct (36) est utilisé en interne.")
add(37, 36, "fleet", "count", "Le nombre des camions SAF immobilisé au 30 novembre",
    "Nombre de camions SAF immobilisés au {end}", auto="immobilised")
add(38, 37, "driver", "count", "Le nombre des chauffeurs SAF au 30 novembre",
    "Nombre de chauffeurs SAF au {end}", auto="drivers_count")
add(39, 38, "driver", "count", "Le nombre d’absence des chauffeurs SAF du 1er au 30 novembre",
    "Nombre d’absences des chauffeurs SAF {period}", auto="absences")
add(40, 39, "driver", "count", "Le nombre de lettre d’explication émise aux chauffeurs du 1er au 30 novembre",
    "Nombre de lettres d’explication émises aux chauffeurs {period}", auto="letters")
add(41, 40, "driver", "count", "Le nombre de chauffeurs démissionné du 01 au 30 novembre.",
    "Nombre de chauffeurs démissionnaires {period}", auto="resignations")
add(42, 41, "driver", "count", "Le nombre de chauffeur sur banc de touche (secours) au 30 novembre",
    "Nombre de chauffeurs sur banc de touche (secours) au {end}", auto="bench")
add(43, 42, "driver", "count", "Nombre de chauffeur recruté du 1er au 30 novembre",
    "Nombre de chauffeurs recrutés {period}", auto="recruited")
add(44, 43, "driver", "count", "Le nombre de demande d’emploie des chauffeurs en attente de recrutement au 30 novembre",
    "Nombre de demandes d’emploi de chauffeurs en attente de recrutement au {end}", auto="applicants",
    anomaly="Faute d'orthographe dans l'original : « emploie ».")
add(45, 44, "fleet", "count", "L’effectif des camions de SAF actif au 30 novembre",
    "Effectif des camions SAF actifs au {end}", auto="active_trucks")
add(46, 45, "driver", "amount", "Le montant des manquants de carburant ou marchandises du 1er au 30 novembre",
    "Montant des manquants de carburant ou de marchandises {period}", auto="shortages")
add(47, 46, "driver", "amount", "Le créancier total des chauffeurs au 30 novembre",
    "Créance totale des chauffeurs au {end}", auto="drivers_debt",
    anomaly="« créancier » : probablement « créance » (somme due par les chauffeurs). À confirmer.")
add(48, 47, "driver", "amount", "Le salaire total payé du personnel au 30 novembre",
    "Salaire total payé du personnel {period}", auto="salaries",
    anomaly="Libellé « au 30 novembre » : interprété comme la masse salariale du mois. À confirmer.")
add(49, 48, "finance", "amount", "Le montant total des charges de SAF du 1er au 30 novembre",
    "Montant total des charges de SAF {period}", auto="charges")
add(50, 49, "finance", "amount", "Le chiffre d’affaires de SAF du 1er au 30 novembre",
    "Chiffre d’affaires de SAF {period}", auto="revenue")
add(51, 50, "finance", "amount", "Le résultat (CA-charge) de SAF au 30 novembre",
    "Résultat (CA − charges) de SAF {period}", auto="result", derived=True,
    anomaly="Calculé automatiquement : n° 49 − n° 48.")

MANUAL_KEYS = {"charges", "salaries"}  # pas de source de données fiable : saisie manuelle


def build():
    out = ['<?xml version="1.0" encoding="utf-8"?>', '<odoo noupdate="1">']
    for (seq, num, cat, unit, orig, label, p1, p2, auto, derived, req, anomaly) in I:
        rid = "indicator_%02d" % seq
        out.append(f'  <record id="{rid}" model="saf.indicator">')
        out.append(f'    <field name="sequence">{seq}</field>')
        out.append(f'    <field name="number">{num}</field>')
        out.append(f'    <field name="category">{cat}</field>')
        out.append(f'    <field name="unit">{unit}</field>')
        out.append(f'    <field name="label_original">{escape(orig)}</field>')
        out.append(f'    <field name="label">{escape(label)}</field>')
        if p1: out.append(f'    <field name="part1_label">{p1}</field>')
        if p2: out.append(f'    <field name="part2_label">{p2}</field>')
        out.append(f'    <field name="key">{auto}</field>')
        can_auto = bool(auto) and auto not in MANUAL_KEYS and not derived
        out.append(f'    <field name="can_auto" eval="{can_auto}"/>')
        out.append(f'    <field name="is_derived" eval="{derived}"/>')
        out.append(f'    <field name="required" eval="{req}"/>')
        if anomaly: out.append(f'    <field name="anomaly_note">{escape(anomaly)}</field>')
        out.append('  </record>')
    out.append('</odoo>')
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "..", "addons", "saf_management", "data", "indicator_data.xml")
    with open(path, "w", encoding="utf-8") as f:
        f.write(build())
    print("OK :", len(I), "indicateurs ->", os.path.normpath(path))
