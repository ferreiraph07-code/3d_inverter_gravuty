#!/usr/bin/env python3
"""
Generate 4-Page Illustrated Technical PDF Manual for WEG SIW200H M050 W00 (Modo Backup).
Follows ReportLab Platypus & WinAnsi encoding best practices (no Unicode subscripts/superscripts/emojis;
uses <super>2</super> XML tags and Latin-1/ASCII-safe symbols).
"""
import shutil
from pathlib import Path
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bbb6279d-622a-48e6-bcbb-99de1ba91707")
SCRATCH = ART_DIR / "scratch"
PROJ_DIR = Path("/home/antigravity/siw200h_m050_3d")

OUT_PDF_PROJ = PROJ_DIR / "Guia_Instalacao_WEG_SIW200H_M050_Modo_Backup.pdf"
OUT_PDF_ART = ART_DIR / "Guia_Instalacao_WEG_SIW200H_M050_Modo_Backup.pdf"

WEG_BLUE = colors.HexColor("#00579d")
WEG_DARK = colors.HexColor("#0f172a")
SLATE_TEXT = colors.HexColor("#1e293b")
MUTED = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#f1f5f9")
BLUE_TINT = colors.HexColor("#e6f0f8")
BORDER = colors.HexColor("#cbd5e1")
ORANGE = colors.HexColor("#c2410c")
ORANGE_BG = colors.HexColor("#fff7ed")
GREEN = colors.HexColor("#15803d")
GREEN_BG = colors.HexColor("#f0fdf4")

PAGE_W, PAGE_H = A4
MARGIN = 15 * mm
CONTENT_W = PAGE_W - 2 * MARGIN


def scaled_image(path: Path, max_w: float, max_h: float) -> Image:
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    return Image(str(path), width=iw * ratio, height=ih * ratio)


def draw_page_chrome(canvas, doc):
    canvas.saveState()
    page_num = canvas.getPageNumber()

    # Header bar on pages 2-4
    if page_num > 1:
        canvas.setFillColor(WEG_BLUE)
        canvas.rect(0, PAGE_H - 12 * mm, PAGE_W, 12 * mm, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 8.5)
        canvas.drawString(MARGIN, PAGE_H - 7.8 * mm, "WEG  |  SIW200H M050 W00 — Guia Técnico Ilustrado 3D (Modo Backup)")
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 7.8 * mm, "1 Bateria HV · EPS 220 V · Sem Trafo / Sem Smart Meter")

    # Footer on all pages
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 11.5 * mm, PAGE_W - MARGIN, 11.5 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(MARGIN, 7.2 * mm, "Referências: Manual Oficial SIW200H (M030–M060) W00 R1 · Guia Híbrido R1 · Projeto Limpo Modo Backup")
    canvas.drawRightString(PAGE_W - MARGIN, 7.2 * mm, f"Página {page_num} de 4")
    canvas.restoreState()


def build_styles():
    base = getSampleStyleSheet()
    return {
        "banner_kicker": ParagraphStyle("bk", fontName="Helvetica-Bold", fontSize=8.5, leading=10, textColor=colors.HexColor("#bae6fd")),
        "banner_title": ParagraphStyle("bt", fontName="Helvetica-Bold", fontSize=17.5, leading=21, textColor=colors.white),
        "banner_sub": ParagraphStyle("bs", fontName="Helvetica", fontSize=9.5, leading=13, textColor=colors.HexColor("#e2e8f0")),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11, leading=13.5, textColor=WEG_BLUE, spaceBefore=5, spaceAfter=3),
        "step_title": ParagraphStyle("st", fontName="Helvetica-Bold", fontSize=9.2, leading=11.5, textColor=WEG_DARK, spaceBefore=3, spaceAfter=1),
        "body": ParagraphStyle("bd", fontName="Helvetica", fontSize=8.0, leading=10.6, textColor=SLATE_TEXT, alignment=TA_LEFT),
        "body_sm": ParagraphStyle("bsm", fontName="Helvetica", fontSize=7.4, leading=9.6, textColor=SLATE_TEXT),
        "th": ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=7.3, leading=9.2, textColor=colors.white),
        "td": ParagraphStyle("td", fontName="Helvetica", fontSize=7.1, leading=9.0, textColor=SLATE_TEXT),
        "td_b": ParagraphStyle("tdb", fontName="Helvetica-Bold", fontSize=7.1, leading=9.0, textColor=WEG_DARK),
        "kpi_lbl": ParagraphStyle("kl", fontName="Helvetica-Bold", fontSize=7.0, leading=8.5, textColor=WEG_BLUE, alignment=TA_CENTER),
        "kpi_val": ParagraphStyle("kv", fontName="Helvetica-Bold", fontSize=9.0, leading=11, textColor=WEG_DARK, alignment=TA_CENTER),
        "kpi_sub": ParagraphStyle("ks", fontName="Helvetica", fontSize=6.8, leading=8.5, textColor=MUTED, alignment=TA_CENTER),
        "cap": ParagraphStyle("cap", fontName="Helvetica-Oblique", fontSize=7.0, leading=8.8, textColor=MUTED, alignment=TA_CENTER),
        "callout": ParagraphStyle("co", fontName="Helvetica", fontSize=7.8, leading=10.4, textColor=SLATE_TEXT),
        "check": ParagraphStyle("chk", fontName="Helvetica", fontSize=7.6, leading=10.2, textColor=SLATE_TEXT),
    }


def make_callout(text: str, bg, border_col, style):
    tbl = Table([[Paragraph(text, style)]], colWidths=[CONTENT_W])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.7, border_col),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, border_col),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return tbl


def step_block(num: str, title: str, bullets: list, st):
    lines = [f"<b>Passo {num} — {title}</b>"]
    for b in bullets:
        lines.append(f"&bull; {b}")
    p = Paragraph("<br/>".join(lines), st["body"])
    tbl = Table([[p]], colWidths=[CONTENT_W])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, WEG_BLUE),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    return tbl


def build_pdf():
    st = build_styles()
    doc = SimpleDocTemplate(
        str(OUT_PDF_PROJ),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=16 * mm,
        bottomMargin=15 * mm,
        title="Guia de Instalação WEG SIW200H M050 W00 — Modo Backup",
        author="Guia Técnico 3D",
        subject="Instalação e comissionamento em modo Backup sem trafo e sem smart meter",
    )

    story = []

    # =========================================================================
    # PAGE 1 — COVER / OVERVIEW & KEY SPECIFICATIONS
    # =========================================================================
    banner = Table([
        [Paragraph("MANUAL TÉCNICO ILUSTRADO 3D  ·  SÉRIE SIW200H", st["banner_kicker"])],
        [Paragraph("WEG SIW200H M050 W00 — Modo Backup", st["banner_title"])],
        [Paragraph("Instalação passo a passo e comissionamento com 1 Bateria HV e saída EPS 220 V", st["banner_sub"])],
    ], colWidths=[CONTENT_W])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), WEG_BLUE),
        ("TOPPADDING", (0, 0), (0, 0), 14),
        ("BOTTOMPADDING", (0, 0), (0, 0), 2),
        ("TOPPADDING", (0, 1), (0, 1), 2),
        ("BOTTOMPADDING", (0, 1), (0, 1), 3),
        ("TOPPADDING", (0, 2), (0, 2), 1),
        ("BOTTOMPADDING", (0, 2), (0, 2), 14),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
    ]))
    story.append(banner)
    story.append(Spacer(1, 3.5 * mm))

    story.append(make_callout(
        "<b>ESCOPO DO PROJETO (MONTAGEM LIMPA):</b> Sistema configurado exclusivamente em <b>Modo Backup</b> com "
        "<b>1 bateria WEG de alta tensão (HV)</b> e cargas essenciais em <b>220 V</b> pela saída <b>EPS</b>. "
        "Esta instalação <b>NÃO utiliza transformador (TRAFO 220V/127V)</b>, <b>NÃO utiliza Smart Meter (CHNT DDSU666)</b>, "
        "<b>TC</b> ou cabo <b>RS485</b>. A porta E (METER) permanece fechada e vedada.",
        BLUE_TINT, WEG_BLUE, st["callout"]
    ))
    story.append(Spacer(1, 3.5 * mm))

    # Overview 3D Render (clean 16:9)
    ov_img = scaled_image(SCRATCH / "render_overview.png", CONTENT_W, 84 * mm)
    img_card = Table([[ov_img], [Paragraph("Figura 1 — Visão geral 3D da montagem limpa: Inversor SIW200H M050 W00, 1 Bateria WEG HV (com 2x plugues H2) e Quadro CA Backup (apenas EPS 220 V e REDE 63 A).", st["cap"])]], colWidths=[CONTENT_W])
    img_card.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
        ("TOPPADDING", (0, 0), (-1, 0), 3),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 3),
        ("TOPPADDING", (0, 1), (-1, 1), 3.5),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 4),
        ("BACKGROUND", (0, 1), (-1, 1), LIGHT_BG),
    ]))
    story.append(img_card)
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("Resumo de Especificações Técnicas", st["h2"]))
    col_w3 = CONTENT_W / 3.0
    kpi_data = [
        [
            Paragraph("DIMENSÕES / PESO / GRAU", st["kpi_lbl"]),
            Paragraph("POTÊNCIA / REDE CA", st["kpi_lbl"]),
            Paragraph("ARRANJOS FV (MPPT)", st["kpi_lbl"]),
        ],
        [
            Paragraph("434 x 418 x 185 mm", st["kpi_val"]),
            Paragraph("5,0 kW · 220 V / 60 Hz", st["kpi_val"]),
            Paragraph("2 MPPT · 16 A / MPPT", st["kpi_val"]),
        ],
        [
            Paragraph("22 kg · Proteção IP65", st["kpi_sub"]),
            Paragraph("Folga mín. 300 mm · ±5°", st["kpi_sub"]),
            Paragraph("80–550 V · Voc máx. 600 V", st["kpi_sub"]),
        ],
        [
            Paragraph("BATERIA WEG HV", st["kpi_lbl"]),
            Paragraph("COMUTAÇÃO BACKUP", st["kpi_lbl"]),
            Paragraph("PROTEÇÃO E CABOS CA", st["kpi_lbl"]),
        ],
        [
            Paragraph("80–480 V LFP · 40 A", st["kpi_val"]),
            Paragraph("Modo UPS &lt; 20 ms", st["kpi_val"]),
            Paragraph("REDE 63 A · EPS 6,0 mm<super>2</super>", st["kpi_val"]),
        ],
        [
            Paragraph("2x Terminadores H2 obrigatórios", st["kpi_sub"]),
            Paragraph("Saída exclusiva EPS 220 V", st["kpi_sub"]),
            Paragraph("REDE 8,0–10,0 mm<super>2</super> (Tab. 6.2)", st["kpi_sub"]),
        ],
    ]
    kpi_tbl = Table(kpi_data, colWidths=[col_w3, col_w3, col_w3])
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 2), LIGHT_BG),
        ("BACKGROUND", (0, 3), (-1, 5), LIGHT_BG),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEABOVE", (0, 0), (-1, 0), 2.0, WEG_BLUE),
        ("LINEABOVE", (0, 3), (-1, 3), 1.5, WEG_BLUE),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 3), (-1, 3), 6),
        ("BOTTOMPADDING", (0, 2), (-1, 2), 6),
        ("BOTTOMPADDING", (0, 5), (-1, 5), 6),
        ("TOPPADDING", (0, 1), (-1, 1), 2),
        ("TOPPADDING", (0, 4), (-1, 4), 2),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 1),
        ("BOTTOMPADDING", (0, 4), (-1, 4), 1),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 5 * mm))

    story.append(make_callout(
        "<b>ATENÇÃO — CARGAS 127 V:</b> A saída <b>EPS</b> do inversor SIW200H M050 W00 fornece exclusivamente "
        "<b>220 V</b>. Nunca ligue cargas 127 V utilizando uma fase do EPS com o neutro da rede CA. "
        "Caso seja necessário alimentar cargas 127 V no futuro, adicione um transformador isolador 220V/127V dedicado na saída EPS.",
        ORANGE_BG, ORANGE, st["callout"]
    ))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("Roteiro do Manual", st["h2"]))
    toc_tbl = Table([
        [Paragraph("<b>Página 2:</b> Tabela de cabos, disjuntores e torques (Tab. 6.2) · Passos 1 a 4 (Suporte, Inversor, Terra PE e 2x H2)", st["body_sm"])],
        [Paragraph("<b>Página 3:</b> Passos 5 a 8 (Bateria 8 AWG + BMS, Strings FV 12 AWG, Quadro CA Limpo e Sequência Segura de Partida)", st["body_sm"])],
        [Paragraph("<b>Página 4:</b> Passos 9 e 10 (LCD, WEG PV Cloud, Teste &lt; 20 ms) · Checklist Final de Comissionamento", st["body_sm"])],
    ], colWidths=[CONTENT_W])
    toc_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(toc_tbl)

    story.append(PageBreak())

    # =========================================================================
    # PAGE 2 — CABOS/TORQUES TABLE + PASSOS 1 A 4
    # =========================================================================
    story.append(Paragraph("1. Tabela Consolidada de Cabos, Disjuntores e Torques", st["h2"]))
    story.append(Paragraph(
        "Valores extraídos do Manual Oficial SIW200H (M030–M060) W00 R1 (Seções 5.3 e 6.1–6.4, <b>Tabela 6.2 — com uso da função EPS</b>).",
        st["body_sm"]
    ))
    story.append(Spacer(1, 2 * mm))

    cw = [36 * mm, 29 * mm, 39 * mm, 34 * mm, CONTENT_W - 138 * mm]
    tdata = [
        [Paragraph("Circuito / Fixação", st["th"]), Paragraph("Bitola / Item", st["th"]), Paragraph("Corte / Decapagem", st["th"]), Paragraph("Disjuntor / Torque", st["th"]), Paragraph("Observação", st["th"])],
        [Paragraph("Suporte de parede", st["td_b"]), Paragraph("5x expansão M6", st["td"]), Paragraph("Broca 8 mm, prof. &gt;= 50 mm", st["td"]), Paragraph("9,0 N·m", st["td_b"]), Paragraph("3 sup., 2 inf. (±5°)", st["td"])],
        [Paragraph("Trava do inversor", st["td_b"]), Paragraph("Parafuso lateral M5", st["td"]), Paragraph("—", st["td"]), Paragraph("2,0 N·m", st["td_b"]), Paragraph("Travar após encaixe", st["td"])],
        [Paragraph("Terra PE (Inv. + Bat.)", st["td_b"]), Paragraph("Cabo PE + terminal", st["td"]), Paragraph("Olhal crimpado", st["td"]), Paragraph("M5 — 2,0 N·m", st["td_b"]), Paragraph("Terminal N + bat.", st["td"])],
        [Paragraph("Strings FV (PV1 / PV2)", st["td_b"]), Paragraph("Solar 12 AWG", st["td"]), Paragraph("6 mm descascados", st["td"]), Paragraph("Voc &lt; 600 V · 16 A", st["td"]), Paragraph("Não aterrar polos", st["td"])],
        [Paragraph("Bateria (BAT+ / BAT-)", st["td_b"]), Paragraph("Cabo 8 AWG", st["td"]), Paragraph("6 mm descascados", st["td"]), Paragraph("Máx. 40 A (LFP)", st["td"]), Paragraph("Bornes azuis D -> DC", st["td"])],
        [Paragraph("Comunicação BMS", st["td_b"]), Paragraph("Cabo BMS / CAN", st["td"]), Paragraph("RJ45 vedado", st["td"]), Paragraph("Clique de trava", st["td"]), Paragraph("Porta K -> PCS COM", st["td"])],
        [Paragraph("Entrada / Saída REDE", st["td_b"]), Paragraph("8,0–10,0 mm<super>2</super>", st["td_b"]), Paragraph("Corte 52,5 / PE 55 · dec. 12 mm", st["td"]), Paragraph("63 A · 2,0 ± 0,2 N·m", st["td_b"]), Paragraph("Sem Meter e sem TC", st["td"])],
        [Paragraph("Saída Backup EPS", st["td_b"]), Paragraph("6,0 mm<super>2</super>", st["td_b"]), Paragraph("Corte 52,5 / PE 55 · dec. 12 mm", st["td"]), Paragraph("0,8 ± 0,1 / 2,5 ± 0,5 N·m", st["td"]), Paragraph("Somente cargas 220 V", st["td"])],
    ]
    tbl = Table(tdata, colWidths=cw, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), WEG_BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph("2. Sequência de Montagem Mecânica e Preparação (Passos 1 a 4)", st["h2"]))
    story.append(step_block("1", "Local, Folgas de 300 mm e Suporte na Parede", [
        "Parede sólida (tijolo maciço ou concreto), inclinação máxima de <b>±5°</b>, protegida de sol direto, chuva e poeira excessiva (altitude &lt;= 2000 m, ambiente -25 °C a +60 °C).",
        "Manter <b>300 mm de folga mínima</b> em todos os lados (esquerda, direita, cima, baixo e frente) para ventilação do dissipador.",
        "Marcar os 5 furos do suporte, perfurar com <b>broca de 8 mm</b> (profundidade <b>&gt;= 50 mm</b>), inserir buchas e apertar os <b>5 parafusos M6 a 9,0 N·m</b>."
    ], st))
    story.append(Spacer(1, 2.5 * mm))

    story.append(step_block("2", "Encaixe e Travamento do Inversor SIW200H M050 W00", [
        "Erguer pelas alças laterais (peso <b>22 kg</b>; dimensões <b>434 x 418 x 185 mm</b>) e encaixar nas 2 ranhuras superiores do suporte.",
        "Instalar e apertar o parafuso de travamento lateral <b>M5 com torque de 2,0 N·m</b> para impedir remoção acidental."
    ], st))
    story.append(Spacer(1, 2.5 * mm))

    story.append(step_block("3", "Aterramento PE do Inversor e da Bateria HV", [
        "Posicionar a bateria WEG HV abaixo e à esquerda do inversor em piso nivelado e área ventilada.",
        "Conectar os cabos verde-amarelo PE com terminal olhal crimpado no <b>terminal N</b> (lateral direita do inversor) e no <b>terminal terra da bateria</b>, apertando ambos os parafusos <b>M5 a 2,0 N·m</b>."
    ], st))
    story.append(Spacer(1, 2.5 * mm))

    story.append(step_block("4", "Plugues Terminadores H2 na Bateria (Obrigatório para 1 Unidade)", [
        "Na <b>lateral esquerda</b> da bateria, confirmar que a <b>manopla CC está em OFF</b>.",
        "Encaixar e rosquear os <b>2 plugues terminadores H2</b> fornecidos nas portas <b>LINK IN</b> e <b>LINK OUT</b>. Sem eles, a bateria única não fecha o laço de comunicação BMS com o inversor."
    ], st))
    story.append(Spacer(1, 5 * mm))

    # Side-by-side 3D renders for Steps 1 and 4
    half_w = (CONTENT_W - 4 * mm) / 2.0
    r1 = scaled_image(SCRATCH / "render_step1_suporte.png", half_w - 2 * mm, 62 * mm)
    r4 = scaled_image(SCRATCH / "render_step4_h2.png", half_w - 2 * mm, 62 * mm)
    figs_p2 = Table([
        [r1, "", r4],
        [
            Paragraph("Figura 2 — Passo 1: Folga 300 mm e suporte (5x M6, 9,0 N·m).", st["cap"]),
            "",
            Paragraph("Figura 3 — Passo 4: 2x terminadores H2 (LINK IN / LINK OUT).", st["cap"]),
        ],
    ], colWidths=[half_w, 4 * mm, half_w])
    figs_p2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#0f172a")),
        ("BACKGROUND", (2, 0), (2, 0), colors.HexColor("#0f172a")),
        ("BACKGROUND", (0, 1), (0, 1), LIGHT_BG),
        ("BACKGROUND", (2, 1), (2, 1), LIGHT_BG),
        ("BOX", (0, 0), (0, 1), 0.6, BORDER),
        ("BOX", (2, 0), (2, 1), 0.6, BORDER),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), 2),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("TOPPADDING", (0, 1), (-1, 1), 3),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 4),
    ]))
    story.append(figs_p2)

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3 — PASSOS 5 A 8 (CABOS CC/FV, QDC LIMPO, PARTIDA)
    # =========================================================================
    story.append(Paragraph("3. Interligação Elétrica CC, FV, Quadro CA Limpo e Partida (Passos 5 a 8)", st["h2"]))
    story.append(Spacer(1, 1.5 * mm))

    story.append(step_block("5", "Cabos de Potência CC (8 AWG) e Comunicação BMS", [
        "Manter o interruptor CC do inversor em <b>OFF</b>. Decapar <b>6 mm</b> dos cabos <b>8 AWG</b>, crimpar os pinos e encaixar nos conectores azuis até ouvir o clique.",
        "Ligar <b>BAT+</b> (vermelho) e <b>BAT-</b> (preto) da <b>porta D</b> do inversor aos bornes azuis <b>DC+ / DC-</b> na lateral direita da bateria.",
        "Conectar o cabo <b>BMS</b> da <b>porta K</b> do inversor à porta <b>PCS COM</b> da bateria."
    ], st))
    story.append(Spacer(1, 2.5 * mm))

    story.append(step_block("6", "Arranjos Fotovoltaicos (PV1 e PV2)", [
        "Confirmar o interruptor CC (A) em <b>OFF</b>. Usar cabo solar <b>12 AWG</b> descascado em <b>6 mm</b> nos conectores MC4 azuis <b>B (PV1)</b> e <b>C (PV2)</b>.",
        "Antes de plugar, medir com multímetro: polaridade correta, <b>Voc &lt; 600 V</b> (faixa MPPT 80–550 V) e ausência de aterramento nos polos + ou - do FV."
    ], st))
    story.append(Spacer(1, 2.5 * mm))

    story.append(step_block("7", "Quadro CA Limpo: Saída EPS 220 V e REDE 63 A (Sem Trafo / Sem Smart Meter)", [
        "Montar o quadro CA contendo apenas o <b>Disjuntor EPS 220 V</b> e o <b>Disjuntor REDE 220 V — 63 A</b> (ambos em OFF durante a ligação).",
        "Preparar os condutores: cortar ativos (F/N) em <b>52,5 mm</b> e condutor <b>PE</b> em <b>55 mm</b>; decapar <b>12 mm</b> em todas as pontas.",
        "<b>Saída EPS (borne I):</b> cabo <b>6,0 mm<super>2</super></b>; aperto interno <b>0,8 ± 0,1 N·m</b> e luva rosqueada <b>2,5 ± 0,5 N·m</b> (somente cargas 220 V).",
        "<b>Conexão REDE (borne J):</b> cabo <b>8,0–10,0 mm<super>2</super></b> ao disjuntor bipolar <b>63 A</b>; aperto interno <b>2,0 ± 0,2 N·m</b>. Manter porta E (METER) vedada."
    ], st))
    story.append(Spacer(1, 2.5 * mm))

    story.append(step_block("8", "Sequência Segura de Energização", [
        "<b>1º</b> Na lateral esquerda da bateria, girar a <b>manopla CC para ON</b>.",
        "<b>2º</b> Na lateral direita da bateria, pressionar e segurar o <b>botão Power por 3 segundos</b> até o anel azul e os LEDs verdes S e SOC estabilizarem.",
        "<b>3º</b> No inversor, girar o <b>Interruptor CC (A) para ON</b> (disjuntores CA ainda em OFF até concluir a configuração no LCD).",
        "<b>4º</b> Aguardar a inicialização do display LCD e do stick Wi-Fi (porta F)."
    ], st))
    story.append(Spacer(1, 5 * mm))

    r5 = scaled_image(SCRATCH / "render_step5_bateria.png", half_w - 2 * mm, 64 * mm)
    r7 = scaled_image(SCRATCH / "render_step7_qdc.png", half_w - 2 * mm, 64 * mm)
    figs_p3 = Table([
        [r5, "", r7],
        [
            Paragraph("Figura 4 — Passo 5: Cabos BAT+/BAT- (8 AWG) e BMS (PCS COM).", st["cap"]),
            "",
            Paragraph("Figura 5 — Passo 7: Quadro CA limpo EPS 220 V + REDE 63 A.", st["cap"]),
        ],
    ], colWidths=[half_w, 4 * mm, half_w])
    figs_p3.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#0f172a")),
        ("BACKGROUND", (2, 0), (2, 0), colors.HexColor("#0f172a")),
        ("BACKGROUND", (0, 1), (0, 1), LIGHT_BG),
        ("BACKGROUND", (2, 1), (2, 1), LIGHT_BG),
        ("BOX", (0, 0), (0, 1), 0.6, BORDER),
        ("BOX", (2, 0), (2, 1), 0.6, BORDER),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), 2),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("TOPPADDING", (0, 1), (-1, 1), 3),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 4),
    ]))
    story.append(figs_p3)
    story.append(Spacer(1, 5 * mm))

    story.append(make_callout(
        "<b>CORTE DE CABO CA (DETALHE DE SEGURANÇA):</b> Deixar o condutor <b>PE (55 mm)</b> exatamente "
        "<b>2,5 mm mais comprido</b> que os condutores de fase e neutro (<b>52,5 mm</b>) garante que, em caso de tração mecânica acidental, "
        "o aterramento seja o último condutor a se desconectar.",
        GREEN_BG, GREEN, st["callout"]
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 4 — PASSOS 9 E 10 (LCD, PV CLOUD, TESTE <20ms) + CHECKLIST
    # =========================================================================
    story.append(Paragraph("4. Parametrização no LCD e Teste de Backup (Passos 9 e 10)", st["h2"]))

    story.append(step_block("9", "Fluxo de Configuração no Display Frontal LCD", [
        "Segurar <b>OK por 3 s</b> -&gt; Idioma: <b>PORTUGUÊS</b> -&gt; Ajustar <b>Data e Hora</b> -&gt; Norma de segurança: <b>NBR-220_BR2022</b>.",
        "Menu <b>CONFIG</b> (senha padrão <b>0000</b>) -&gt; Modo de Trabalho -&gt; Seleção Modo: <b>BACKUP</b> (requer firmware atualizado).",
        "Menu <b>FORA DA REDE</b> -&gt; Saída EPS: <b>MODO UPS (&lt; 20 ms)</b> · Tensão: <b>220 V</b> · Frequência: <b>60 Hz</b>.",
        "Menu <b>INICIAR/PARAR</b> -&gt; Selecionar <b>INICIAR</b>. Em seguida, ligar o disjuntor <b>REDE 63 A</b> e o disjuntor <b>EPS 220 V</b>."
    ], st))
    story.append(Spacer(1, 2.5 * mm))

    story.append(Paragraph("Parâmetros Equivalentes — Portal WEG PV Cloud (Opcional via Wi-Fi)", st["body_sm"]))
    story.append(Spacer(1, 1.2 * mm))
    pc_tbl = Table([
        [Paragraph("Grupo no Portal", st["th"]), Paragraph("Parâmetro", st["th"]), Paragraph("Valor Modo Backup", st["th"]), Paragraph("Finalidade", st["th"])],
        [Paragraph("WorkModeParameters", st["td"]), Paragraph("WorkMode", st["td_b"]), Paragraph("Backup", st["td_b"]), Paragraph("Prioriza reserva da bateria (ou SelfUse se s/ fw)", st["td"])],
        [Paragraph("BasicParameters2", st["td"]), Paragraph("MinimumSoC-OnGrid", st["td_b"]), Paragraph("100%", st["td_b"]), Paragraph("Mantém 100% da bateria para falta de rede", st["td"])],
        [Paragraph("BasicParameters2", st["td"]), Paragraph("EpsOutput / Freq / Volt", st["td_b"]), Paragraph("UpsMode / 60Hz / 220V", st["td_b"]), Paragraph("Comutação &lt; 20 ms exclusiva 220 V", st["td"])],
        [Paragraph("BasicParameters1", st["td"]), Paragraph("Meter1/CT1 e Meter2/CT2", st["td_b"]), Paragraph("Disable", st["td_b"]), Paragraph("Desabilita Smart Meter / TC ausentes", st["td"])],
    ], colWidths=[37 * mm, 39 * mm, 37 * mm, CONTENT_W - 113 * mm])
    pc_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), WEG_BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(pc_tbl)
    story.append(Spacer(1, 2.5 * mm))

    story.append(step_block("10", "Teste Prático de Queda da Rede (&lt; 20 ms)", [
        "Com a rede normal (220 V), confirmar LED verde aceso, bateria em 100% e cargas essenciais EPS alimentadas.",
        "<b>Desligar manualmente o disjuntor REDE 63 A</b> para simular falta da concessionária.",
        "Validar que a bateria assume em <b>&lt; 20 ms</b> mantendo as cargas 220 V ligadas sem desligamento. Religar o disjuntor 63 A e confirmar o retorno estável."
    ], st))
    story.append(Spacer(1, 3.5 * mm))

    r10 = scaled_image(SCRATCH / "render_step10_backup.png", CONTENT_W - 12 * mm, 66 * mm)
    fig10 = Table([
        [r10],
        [Paragraph("Figura 6 — Passo 10: Disjuntor REDE 63 A desligado -> modo BACKUP EPS ativo (&lt; 20 ms) alimentado pela bateria HV.", st["cap"])],
    ], colWidths=[CONTENT_W])
    fig10.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("BACKGROUND", (0, 1), (-1, 1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, 0), 2),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("TOPPADDING", (0, 1), (-1, 1), 3),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 4),
    ]))
    story.append(fig10)
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("5. Checklist Final de Comissionamento", st["h2"]))
    checklist_items = [
        "[  ]  Folga mínima de 300 mm nos 5 lados e parede sólida nivelada em até ±5°.",
        "[  ]  5x parafusos M6 no suporte (9,0 N·m) + trava lateral M5 do inversor (2,0 N·m).",
        "[  ]  Aterramento PE instalado no terminal N (inversor) e na bateria HV (M5, 2,0 N·m).",
        "[  ]  2x plugues terminadores H2 travados em LINK IN e LINK OUT na bateria única.",
        "[  ]  Cabos BAT+ / BAT- (8 AWG, decape 6 mm) com polaridade certa + BMS em PCS COM.",
        "[  ]  Strings PV1 / PV2 (12 AWG) com Voc &lt; 600 V e sem aterramento dos polos FV.",
        "[  ]  Quadro CA limpo: REDE 8–10 mm<super>2</super> (63 A) e EPS 6,0 mm<super>2</super> (somente 220 V; porta E vedada).",
        "[  ]  LCD: NBR-220_BR2022, BACKUP, MODO UPS (&lt; 20 ms), 220 V, 60 Hz e INICIAR confirmados.",
        "[  ]  Teste de queda no disjuntor REDE 63 A aprovado sem interrupção das cargas essenciais 220 V.",
    ]
    chk_tbl = Table([[Paragraph(it, st["check"])] for it in checklist_items], colWidths=[CONTENT_W])
    chk_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("LINEBELOW", (0, 0), (-1, -2), 0.25, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(chk_tbl)

    doc.build(story, onFirstPage=draw_page_chrome, onLaterPages=draw_page_chrome)
    shutil.copy2(OUT_PDF_PROJ, OUT_PDF_ART)
    print(f"PDF READY: {OUT_PDF_PROJ} ({OUT_PDF_PROJ.stat().st_size / 1024:.1f} KB)")
    print(f"COPY READY: {OUT_PDF_ART}")


if __name__ == "__main__":
    build_pdf()
