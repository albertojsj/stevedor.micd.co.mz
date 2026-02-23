from io import BytesIO
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

PAGE_W, PAGE_H = A4
LEFT_MARGIN   = 2 * cm
RIGHT_MARGIN  = 2 * cm
TOP_MARGIN    = 2.2 * cm
BOTTOM_MARGIN = 2.5 * cm

BLUE_DARK  = colors.HexColor('#1a365d')
BLUE_MID   = colors.HexColor('#2c5282')
GREY_LIGHT = colors.lightgrey


# ─── Page header callback (MICD centrado + linha) ─────────────────────────────

def _make_page_callback(footer_text, doc_title=''):
    """Draw the MICD header and footer on every page."""
    def on_page(canvas, doc):
        canvas.saveState()

        # ── Cabeçalho: banda fixa no topo da folha ────────────────────────
        # A banda ocupa de PAGE_H até PAGE_H - HEADER_BAND_H
        HEADER_BAND_H = _header_height()   # altura total reservada ao cabeçalho

        micd_font_size = 30
        sub_font_size  = 8
        title_font_size = 9
        gap_micd_sub   = 4    # espaço (pt) entre MICD e subtítulo
        gap_sub_title  = 4    # espaço (pt) entre subtítulo e doc_title
        gap_title_line = 6    # espaço (pt) entre último texto e linha separadora
        line_thickness = 1.5

        # Calcular altura total do bloco de texto
        if doc_title:
            block_h = (micd_font_size + gap_micd_sub +
                       sub_font_size  + gap_sub_title +
                       title_font_size + gap_title_line)
        else:
            block_h = micd_font_size + gap_micd_sub + sub_font_size + gap_title_line

        # Centro vertical da banda (em coordenadas ReportLab: origem no fundo)
        band_center_y = PAGE_H - HEADER_BAND_H / 2

        # Topo do bloco de texto centrado na banda
        block_top_y = band_center_y + block_h / 2

        # ── "MICD" ────────────────────────────────────────────────────────
        # drawCentredString usa a baseline; ascender ≈ 0.72 × font_size
        micd_y = block_top_y - micd_font_size * 0.72
        canvas.setFont('Helvetica-Bold', micd_font_size)
        canvas.setFillColor(colors.HexColor('#0d0d0d'))
        canvas.drawCentredString(PAGE_W / 2, micd_y, 'MICD')

        # ── Subtítulo ─────────────────────────────────────────────────────
        sub_y = micd_y - (micd_font_size * 0.28) - gap_micd_sub - sub_font_size * 0.72
        canvas.setFont('Helvetica-Bold', sub_font_size)
        canvas.setFillColor(BLUE_DARK)
        canvas.drawCentredString(PAGE_W / 2, sub_y, 'Maputo Intermodal Container Depot')

        # ── Título do documento ───────────────────────────────────────────
        if doc_title:
            title_y = sub_y - (sub_font_size * 0.28) - gap_sub_title - title_font_size * 0.72
            canvas.setFont('Helvetica', title_font_size)
            canvas.setFillColor(BLUE_MID)
            canvas.drawCentredString(PAGE_W / 2, title_y, doc_title)
            last_y = title_y
        else:
            last_y = sub_y

        # ── Linha separadora no fundo da banda ───────────────────────────
        line_y = PAGE_H - HEADER_BAND_H + 2 * mm
        canvas.setStrokeColor(BLUE_DARK)
        canvas.setLineWidth(line_thickness)
        canvas.line(LEFT_MARGIN, line_y, PAGE_W - RIGHT_MARGIN, line_y)

        # ── Rodapé ────────────────────────────────────────────────────────
        y_line = BOTTOM_MARGIN - 4 * mm
        canvas.setStrokeColor(GREY_LIGHT)
        canvas.setLineWidth(0.5)
        canvas.line(LEFT_MARGIN, y_line, PAGE_W - RIGHT_MARGIN, y_line)
        canvas.setFont('Helvetica', 7.5)
        canvas.setFillColor(colors.grey)
        canvas.drawCentredString(PAGE_W / 2, BOTTOM_MARGIN - 10 * mm, footer_text)

        canvas.restoreState()
    return on_page


def _header_height():
    """Altura da banda de cabeçalho reservada no topo da folha."""
    # MICD (30pt) + gaps + subtítulo (8pt) + doc_title (9pt) + margem
    return 3.2 * cm


# ─── Requisition PDF ──────────────────────────────────────────────────────────

def generate_requisition_pdf(requisition, company_filter=None):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=RIGHT_MARGIN,
        leftMargin=LEFT_MARGIN,
        topMargin=_header_height() + 0.3 * cm,
        bottomMargin=BOTTOM_MARGIN,
    )

    styles = getSampleStyleSheet()
    story  = []

    info_label_style = ParagraphStyle(
        'InfoLabel', parent=styles['Normal'],
        fontSize=9, fontName='Helvetica-Bold',
        textColor=BLUE_DARK
    )
    section_style = ParagraphStyle(
        'Section', parent=styles['Heading2'], fontSize=11,
        textColor=BLUE_DARK, spaceBefore=10, spaceAfter=4
    )
    div_title_style = ParagraphStyle(
        'DivTitle', parent=styles['Normal'], fontSize=10,
        fontName='Helvetica-Bold', textColor=BLUE_MID,
        spaceBefore=6, spaceAfter=3
    )

    # Aviso quando filtrado por empresa
    if company_filter:
        notice_style = ParagraphStyle(
            'Notice', parent=styles['Normal'], fontSize=9,
            textColor=colors.HexColor('#1a365d'),
            backColor=colors.HexColor('#EBF4FF'),
            borderPadding=6, spaceAfter=8, alignment=TA_CENTER
        )
        story.append(Paragraph(
            f'<b>Documento destinado a: {company_filter.name}</b> — '
            f'Contém apenas as alocações desta empresa.',
            notice_style
        ))
        story.append(Spacer(1, 0.2 * cm))

    # Tabela de info da requisição
    shift_name = requisition.shift.name if requisition.shift else '-'
    if company_filter:
        filtered_total = sum(
            a.quantity
            for item in requisition.items
            for sl   in item.staff_lines
            for a    in sl.allocations
            if a.esteva_company_id == company_filter.id
        )
        total_workers_str = str(filtered_total)
    else:
        total_workers_str = str(requisition.total_workers)

    info_data = [
        ['Referência:',    requisition.ref_number,
         'Estado:',        requisition.status_label],
        ['Criado por:',    requisition.creator.name,
         'Data Requisição:', requisition.requisition_date.strftime('%d/%m/%Y')],
        ['Shift:',         shift_name,
         'Total Workers:', total_workers_str],
    ]
    if company_filter:
        info_data.append(['Empresa de Estiva:', company_filter.name, '', ''])

    info_table = Table(info_data, colWidths=[3.5*cm, 7*cm, 4*cm, 5*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME',   (0, 0), (-1, -1), 'Helvetica'),
        ('FONTNAME',   (0, 0), (0, -1),  'Helvetica-Bold'),
        ('FONTNAME',   (2, 0), (2, -1),  'Helvetica-Bold'),
        ('FONTSIZE',   (0, 0), (-1, -1), 9),
        ('BACKGROUND', (0, 0), (0, -1),  colors.HexColor('#EBF4FF')),
        ('BACKGROUND', (2, 0), (2, -1),  colors.HexColor('#EBF4FF')),
        ('GRID',       (0, 0), (-1, -1), 0.5, GREY_LIGHT),
        ('VALIGN',     (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING',    (0, 0), (-1, -1), 4),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.5*cm))

    # Detalhes por divisão
    story.append(Paragraph('Detalhes por Divisão', section_style))

    for item in requisition.items:
        dept_label = f' — {item.division.department.name}' if item.division.department else ''
        story.append(Paragraph(
            f'Divisão: {item.division.name} ({item.division.code}){dept_label}',
            div_title_style
        ))

        bookings = item.get_bookings()
        if bookings:
            story.append(Paragraph(f'Bookings: {", ".join(bookings)}', styles['Normal']))

        if company_filter:
            staff_data = [['Tipo de Staff', 'Solicitado', f'Alocado ({company_filter.name})']]
        else:
            staff_data = [['Tipo de Staff', 'Solicitado', 'Alocado por Empresa']]

        for sl in item.staff_lines:
            if sl.requested_qty > 0:
                if company_filter:
                    co_allocs = [a for a in sl.allocations if a.esteva_company_id == company_filter.id]
                    if not co_allocs:
                        continue
                    alloc_str = str(sum(a.quantity for a in co_allocs))
                else:
                    alloc_str = ', '.join(
                        f'{a.company.name}: {a.quantity}' for a in sl.allocations
                    ) if sl.allocations else '-'
                staff_data.append([sl.operator_type.name, str(sl.requested_qty), alloc_str])

        if len(staff_data) > 1:
            staff_table = Table(staff_data, colWidths=[5.5*cm, 2.5*cm, 10.5*cm])
            staff_table.setStyle(TableStyle([
                ('FONTNAME',      (0, 0), (-1, 0),  'Helvetica-Bold'),
                ('FONTSIZE',      (0, 0), (-1, -1), 8),
                ('BACKGROUND',    (0, 0), (-1, 0),  colors.HexColor('#1a365d')),
                ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
                ('GRID',          (0, 0), (-1, -1), 0.5, GREY_LIGHT),
                ('ROWBACKGROUNDS',(0, 1), (-1, -1), [colors.white, colors.HexColor('#F7FAFC')]),
                ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
                ('PADDING',       (0, 0), (-1, -1), 4),
                ('ALIGN',         (1, 0), (1, -1),  'CENTER'),
            ]))
            story.append(staff_table)

        if item.notes:
            story.append(Paragraph(f'Notas: {item.notes}', styles['Normal']))
        story.append(Spacer(1, 0.3*cm))

    # Histórico do workflow
    story.append(HRFlowable(width='100%', thickness=1, color=GREY_LIGHT))
    story.append(Paragraph('Histórico do Workflow', section_style))

    workflow_data = [['Etapa', 'Utilizador', 'Data/Hora', 'Notas']]
    workflow_data.append([
        'Submissão', requisition.creator.name,
        requisition.created_at.strftime('%d/%m/%Y %H:%M'), '-'
    ])
    if requisition.approver_internal:
        workflow_data.append([
            'Aprovação + Alocação',
            requisition.approver_internal.name,
            requisition.approved_internal_at.strftime('%d/%m/%Y %H:%M') if requisition.approved_internal_at else '-',
            requisition.internal_notes or '-'
        ])
    if requisition.validator:
        workflow_data.append([
            'Validação',
            requisition.validator.name,
            requisition.validated_at.strftime('%d/%m/%Y %H:%M') if requisition.validated_at else '-',
            requisition.validation_notes or '-'
        ])
    if requisition.hse_uploader:
        workflow_data.append([
            'Upload HSE (Entrada MICD)',
            requisition.hse_uploader.name,
            requisition.hse_uploaded_at.strftime('%d/%m/%Y %H:%M') if requisition.hse_uploaded_at else '-',
            requisition.hse_notes or '-'
        ])
    if requisition.reconciled_by:
        workflow_data.append([
            'Reconciliação',
            requisition.reconciled_by.name,
            requisition.reconciled_at.strftime('%d/%m/%Y %H:%M') if requisition.reconciled_at else '-',
            requisition.reconciliation_notes or '-'
        ])

    wf_table = Table(workflow_data, colWidths=[4*cm, 4*cm, 4*cm, 6.5*cm])
    wf_table.setStyle(TableStyle([
        ('FONTNAME',      (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0, 0), (-1, -1), 8),
        ('BACKGROUND',    (0, 0), (-1, 0),  colors.HexColor('#2c5282')),
        ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
        ('GRID',          (0, 0), (-1, -1), 0.5, GREY_LIGHT),
        ('ROWBACKGROUNDS',(0, 1), (-1, -1), [colors.white, colors.HexColor('#F7FAFC')]),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING',       (0, 0), (-1, -1), 4),
    ]))
    story.append(wf_table)

    footer_text = (
        f'Documento gerado em {datetime.now().strftime("%d/%m/%Y às %H:%M")} '
        f'| MICD - Maputo Intermodal Container Depot, SA'
    )
    on_page = _make_page_callback(footer_text, doc_title='Requisição de Pessoal de Estiva')
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    buffer.seek(0)
    return buffer


# ─── Report PDF ───────────────────────────────────────────────────────────────

def generate_report_pdf(requisitions, filters=None):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=RIGHT_MARGIN,
        leftMargin=LEFT_MARGIN,
        topMargin=_header_height() + 0.3 * cm,
        bottomMargin=BOTTOM_MARGIN,
    )

    styles  = getSampleStyleSheet()
    story   = []

    section_style = ParagraphStyle(
        'Section', parent=styles['Heading2'], fontSize=11,
        textColor=BLUE_DARK, spaceBefore=8, spaceAfter=4
    )

    total         = len(requisitions)
    by_status     = {}
    total_workers = 0
    for r in requisitions:
        by_status[r.status] = by_status.get(r.status, 0) + 1
        total_workers += r.total_workers

    # Resumo
    story.append(Paragraph('Resumo', section_style))
    summary_data = [['Total Requisições', 'Total Trabalhadores', 'Reconciliadas', 'Pendentes']]
    summary_data.append([
        str(total), str(total_workers),
        str(by_status.get('reconciled', 0)),
        str(by_status.get('submitted', 0) + by_status.get('approved_internal', 0))
    ])
    summary_table = Table(summary_data, colWidths=[4.5*cm, 4.5*cm, 4.5*cm, 4.5*cm])
    summary_table.setStyle(TableStyle([
        ('FONTNAME',  (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',  (0, 0), (-1, -1), 9),
        ('BACKGROUND',(0, 0), (-1, 0),  colors.HexColor('#1a365d')),
        ('TEXTCOLOR', (0, 0), (-1, 0),  colors.white),
        ('GRID',      (0, 0), (-1, -1), 0.5, GREY_LIGHT),
        ('ALIGN',     (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN',    (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING',   (0, 0), (-1, -1), 6),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 0.5*cm))

    # Lista
    story.append(Paragraph('Lista de Requisições', section_style))
    req_data = [['Referência', 'Criado por', 'Data', 'Shift', 'Estado', 'Workers']]
    for r in requisitions:
        req_data.append([
            r.ref_number,
            r.creator.name,
            r.requisition_date.strftime('%d/%m/%Y'),
            r.shift.name if r.shift else '-',
            r.status_label,
            str(r.total_workers)
        ])
    req_table = Table(req_data, colWidths=[3.5*cm, 3.5*cm, 2.5*cm, 3*cm, 4*cm, 2*cm])
    req_table.setStyle(TableStyle([
        ('FONTNAME',      (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0, 0), (-1, -1), 8),
        ('BACKGROUND',    (0, 0), (-1, 0),  colors.HexColor('#2c5282')),
        ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
        ('GRID',          (0, 0), (-1, -1), 0.5, GREY_LIGHT),
        ('ROWBACKGROUNDS',(0, 1), (-1, -1), [colors.white, colors.HexColor('#F7FAFC')]),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING',       (0, 0), (-1, -1), 4),
        ('ALIGN',         (5, 0), (5, -1),  'CENTER'),
    ]))
    story.append(req_table)

    footer_text = (
        f'Relatório gerado em {datetime.now().strftime("%d/%m/%Y às %H:%M")} '
        f'| MICD - Maputo Intermodal Container Depot, SA'
    )
    on_page = _make_page_callback(footer_text, doc_title='Relatório de Requisições de Estiva')
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    buffer.seek(0)
    return buffer
