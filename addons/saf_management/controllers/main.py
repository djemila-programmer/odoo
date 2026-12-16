# -*- coding: utf-8 -*-
import io

import xlsxwriter

from odoo import http
from odoo.http import request, content_disposition


class SafReportController(http.Controller):

    @http.route('/saf/report/<int:report_id>/xlsx', type='http', auth='user')
    def report_xlsx(self, report_id, **kwargs):
        report = request.env['saf.report'].browse(report_id)
        report.check_access('read')  # lève AccessError si l'utilisateur n'a pas le droit
        if not report.exists():
            return request.not_found()

        buf = io.BytesIO()
        wb = xlsxwriter.Workbook(buf, {'in_memory': True})
        f_title = wb.add_format({'bold': True, 'font_size': 16, 'font_color': '#1F3A5F'})
        f_head = wb.add_format({'bold': True, 'bg_color': '#1F3A5F', 'font_color': 'white',
                                'border': 1, 'align': 'center', 'valign': 'vcenter', 'text_wrap': True})
        f_cat = wb.add_format({'bold': True, 'bg_color': '#E8EEF5', 'border': 1})
        f_txt = wb.add_format({'border': 1, 'text_wrap': True, 'valign': 'top'})
        f_num = wb.add_format({'border': 1, 'num_format': '#,##0', 'valign': 'top'})
        f_info = wb.add_format({'bold': True})

        ws = wb.add_worksheet('Rapport mensuel')
        ws.set_column('A:A', 6)
        ws.set_column('B:B', 70)
        ws.set_column('C:E', 20)
        ws.set_column('F:F', 16)
        ws.write('A1', 'SAF — Questionnaire de fin de mois', f_title)
        ws.write('A2', 'Période', f_info)
        ws.write('B2', report.period_label or '')
        ws.write('A3', 'Responsable', f_info)
        ws.write('B3', report.responsible_name or '')
        ws.write('A4', 'Statut', f_info)
        ws.write('B4', dict(report._fields['state'].selection)[report.state])
        ws.write('A5', 'Date de remplissage', f_info)
        ws.write('B5', str(report.fill_date or ''))
        row = 6
        for col, head in enumerate(['N°', 'Indicateur', 'Réponse', 'Réponse 2', 'Détail 2', 'Unité']):
            ws.write(row, col, head, f_head)
        row += 1
        unit_names = {'count': 'Nombre', 'amount': 'F CFA', 'text': 'Texte'}
        for cat, lines in report.lines_by_category():
            ws.merge_range(row, 0, row, 5, cat, f_cat)
            row += 1
            for line in lines:
                ws.write(row, 0, line.number, f_txt)
                ws.write(row, 1, line.name, f_txt)
                if line.unit == 'text':
                    ws.write(row, 2, line.value_text or '', f_txt)
                    ws.write(row, 3, '', f_txt)
                elif not line.answered:
                    ws.write(row, 2, '', f_txt)
                    ws.write(row, 3, '', f_txt)
                else:
                    ws.write_number(row, 2, line.value, f_num)
                    if line.is_dual:
                        ws.write_number(row, 3, line.value_2, f_num)
                    else:
                        ws.write(row, 3, '', f_txt)
                ws.write(row, 4, ('%s / %s' % (line.part1_label, line.part2_label)) if line.is_dual else '', f_txt)
                ws.write(row, 5, unit_names.get(line.unit, ''), f_txt)
                row += 1

        ws2 = wb.add_worksheet('Anomalies du document')
        ws2.set_column('A:A', 6)
        ws2.set_column('B:B', 70)
        ws2.set_column('C:C', 80)
        for col, head in enumerate(['N°', "Libellé d'origine (non modifié)", 'Anomalie signalée']):
            ws2.write(0, col, head, f_head)
        r = 1
        for line in report.line_ids.sorted('sequence').filtered('anomaly_note'):
            ws2.write(r, 0, line.number, f_txt)
            ws2.write(r, 1, line.label_original, f_txt)
            ws2.write(r, 2, line.anomaly_note, f_txt)
            r += 1
        wb.close()

        filename = 'SAF_rapport_%s_%02d.xlsx' % (report.year, int(report.month))
        return request.make_response(buf.getvalue(), headers=[
            ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
            ('Content-Disposition', content_disposition(filename)),
        ])
