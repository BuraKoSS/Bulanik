"""
Builds minimalist 16:9 PowerPoint (.pptx) with embedded speaker notes and
print-ready 16:9 PDF (via headless Google Chrome) for:
Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi.
"""
import os
import subprocess
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Palette (Editorial Minimalist Wine)
BG_PAPER   = RGBColor(0xFA, 0xF9, 0xF7)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
INK        = RGBColor(0x1C, 0x19, 0x17)
MUTED      = RGBColor(0x57, 0x53, 0x4E)
BORDER     = RGBColor(0xE2, 0xDF, 0xD9)
WINE       = RGBColor(0x7A, 0x1C, 0x35)
WINE_SOFT  = RGBColor(0xF6, 0xEC, 0xEF)
SAGE       = RGBColor(0x2D, 0x6A, 0x4F)
AMBER      = RGBColor(0xB7, 0x79, 0x1F)
NAVY       = RGBColor(0x1D, 0x4E, 0x89)
RED_WARN   = RGBColor(0x9E, 0x2A, 0x2B)

FONT_MAIN = "Calibri"
FIG_DIR = "/home/antigravity/wine-fuzzy-mamdani/results/figures"
OUT_DIR = "/home/antigravity/wine-fuzzy-mamdani/presentation"


def set_slide_bg(slide, color=BG_PAPER):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color=WHITE, border_color=BORDER, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(1)
    else:
        shp.line.fill.background()
    if radius and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    return shp


def add_text(slide, left, top, width, height, text, size=14, bold=False, italic=False,
             color=INK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.25):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, ln in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = ln
        r.font.name = FONT_MAIN
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_header(slide, section_tag, title, slide_num, total=11):
    # Top thin burgundy bar
    add_rect(slide, 0, 0, 13.333, 0.07, fill_color=WINE, border_color=None)
    # Section label
    add_text(slide, 0.75, 0.42, 8.0, 0.3, section_tag.upper(), size=11, bold=True, color=WINE)
    # Main slide title
    add_text(slide, 0.75, 0.72, 11.2, 0.65, title, size=26, bold=True, color=INK)
    # Subtle rule
    add_rect(slide, 0.75, 1.42, 11.83, 0.015, fill_color=BORDER, border_color=None)
    # Footer
    add_text(slide, 0.75, 7.02, 8.5, 0.3,
             "Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi · UCI Wine Quality",
             size=9.5, color=MUTED)
    add_text(slide, 11.4, 7.02, 1.18, 0.3, f"{slide_num:02d} / {total:02d}",
             size=10, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)


def add_notes(slide, note_text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = note_text


def style_cell(cell, text, size=11, bold=False, color=INK, fill=None, align=PP_ALIGN.CENTER):
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    tf = cell.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = str(text)
    r.font.name = FONT_MAIN
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color


def build_pptx(output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: KAPAK
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG_PAPER)
    add_rect(s1, 0, 0, 13.333, 0.12, fill_color=WINE, border_color=None)
    add_text(s1, 0.9, 0.65, 6.0, 0.35, "GAZİ ÜNİVERSİTESİ · PROJE SUNUMU", size=11, bold=True, color=MUTED)
    add_text(s1, 9.8, 0.65, 2.6, 0.35, "ARALIK 2026", size=11, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)
    add_rect(s1, 0.9, 2.05, 1.0, 0.08, fill_color=WINE, border_color=None)
    add_text(s1, 0.9, 2.30, 11.2, 1.85,
             "Mamdani Bulanık Mantık Sistemi ile\nŞarap Kalitesi Değerlendirmesi",
             size=40, bold=True, color=INK, line_spacing=1.15)
    add_text(s1, 0.9, 4.30, 9.6, 0.9,
             "Fizikokimyasal laboratuvar ölçümlerinden açıklanabilir EĞER–İSE kuralları\nve ağırlık merkezi durulaştırmasıyla sayısal kalite tahmini.",
             size=18, color=MUTED, line_spacing=1.35)
    add_rect(s1, 0.9, 6.15, 11.53, 0.015, fill_color=BORDER, border_color=None)
    add_text(s1, 0.9, 6.32, 6.8, 0.35, "Veri Seti: UCI Machine Learning Repository — Wine Quality (n = 6.497)", size=11.5, color=MUTED)
    add_text(s1, 7.8, 6.32, 4.63, 0.35, "Yöntem: Mamdani MIN–MAX · 30 Kural · Centroid", size=11.5, bold=True, color=WINE, align=PP_ALIGN.RIGHT)
    add_notes(s1, "Merhaba hocalarım ve arkadaşlar. Bugün Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi projemizi sunacağım.")

    # ------------------------------------------------------------------
    # SLIDE 2: PROBLEM VE MOTİVASYON
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2)
    add_header(s2, "01 · Problem Tanımı", "Neden Bulanık Mantık ile Kalite Değerlendirmesi?", 2)

    cards = [
        ("Geleneksel Yöntem", "Duyusal Tadım Analizi",
         "Uzman tadımcılara (sommelier) dayanır. Öznel, zaman alıcı ve yüksek maliyetlidir; değerlendiriciler arasında tutarsızlık oluşabilir.",
         WHITE, BORDER, MUTED),
        ("Klasik Yazılım / ML", "Keskin Eşikler & Kara Kutu",
         "Klasik if-else eşikleri sınırda yapay sıçrama üretir. Karmaşık ML modelleri yüksek doğruluk sunsa da üreticiye kararın nedenini açıklayamaz.",
         WHITE, BORDER, MUTED),
        ("Önerilen Çözüm", "Mamdani Bulanık Sistemi",
         "Nesnel kimyasal ölçümleri insan dilindeki kavramlara (Düşük, Orta, Yüksek) dönüştürerek şeffaf, yumuşak geçişli ve açıklanabilir kalite puanı üretir.",
         WINE_SOFT, WINE, WINE),
    ]
    for i, (tag, head, body, fill, brd, tcol) in enumerate(cards):
        x = 0.75 + i * 4.08
        add_rect(s2, x, 1.85, 3.72, 3.45, fill_color=fill, border_color=brd, radius=True)
        add_text(s2, x + 0.25, 2.10, 3.2, 0.3, tag.upper(), size=10, bold=True, color=tcol)
        add_text(s2, x + 0.25, 2.48, 3.2, 0.45, head, size=18, bold=True, color=INK)
        add_text(s2, x + 0.25, 3.05, 3.2, 2.0, body, size=13.5, color=MUTED if i < 2 else INK, line_spacing=1.35)

    add_rect(s2, 0.75, 5.75, 0.08, 0.75, fill_color=WINE, border_color=None)
    add_text(s2, 1.0, 5.82, 11.5, 0.65,
             "Amaç: Alkol, uçucu asitlik, pH ve yoğunluk değerlerinden hem 0–10 arası sayısal puan hem de okunabilir dilsel sınıf üretmek.",
             size=14, bold=True, color=INK)
    add_notes(s2, "Şarap kalitesi geleneksel olarak uzman tadımcılarla belirlenir ama öznel ve maliyetlidir. Bulanık mantık hem keskin eşik sorununu çözer hem de kara kutu olmayan açıklanabilir bir karar destek sistemi sunar.")

    # ------------------------------------------------------------------
    # SLIDE 3: VERİ SETİ ANALİZİ
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3)
    add_header(s3, "02 · Veri Seti", "UCI Wine Quality Dataset (Cortez vd., 2009)", 3)

    # Left metric boxes
    add_rect(s3, 0.75, 1.85, 2.3, 1.25, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s3, 0.95, 2.02, 1.9, 0.55, "6.497", size=28, bold=True, color=WINE)
    add_text(s3, 0.95, 2.62, 1.9, 0.3, "Toplam Örnek", size=11.5, color=MUTED)

    add_rect(s3, 3.25, 1.85, 2.45, 1.25, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s3, 3.45, 2.02, 2.1, 0.55, "1.599 / 4.898", size=22, bold=True, color=INK)
    add_text(s3, 3.45, 2.62, 2.1, 0.3, "Kırmızı / Beyaz Şarap", size=11.5, color=MUTED)

    add_text(s3, 0.75, 3.38, 4.95, 1.65,
             "Portekiz'in kuzeyindeki Vinho Verde şaraplarına ait 11 fizikokimyasal test ölçümü ve en az 3 uzmanın medyan duyusal kalite puanı yer alır.\n\nGözlenen kalite aralığı: 3–9 (Ortalama: 5,82 · Eksik veri yok).",
             size=13.5, color=MUTED, line_spacing=1.35)

    add_rect(s3, 0.75, 5.25, 4.95, 1.25, fill_color=WINE_SOFT, border_color=BORDER, radius=True)
    add_text(s3, 0.95, 5.40, 4.55, 0.95,
             "Seçilen 4 Temel Girdi:\nAlkol Oranı · Uçucu Asitlik · pH Değeri · Yoğunluk",
             size=13.5, bold=True, color=INK, line_spacing=1.4)

    # Right correlation panel
    add_rect(s3, 6.1, 1.85, 6.48, 4.65, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s3, 6.4, 2.08, 5.8, 0.35, "Kalite ile Korelasyon ve Önolojik Rol", size=15, bold=True, color=INK)

    bars = [
        ("Alkol Oranı (%8,0 – 14,9)", "r = +0,444", 0.88, SAGE),
        ("Yoğunluk (0,987 – 1,039 g/cm³)", "r = −0,306", 0.64, WINE),
        ("Uçucu Asitlik (0,08 – 1,58 g/dm³)", "r = −0,266 (Kırmızı: −0,391)", 0.78, RED_WARN),
        ("pH Değeri (2,72 – 4,01 · İdeal 3,1–3,35)", "Doğrusal olmayan tat dengesi", 0.46, AMBER),
    ]
    for idx, (lbl, val, pct, col) in enumerate(bars):
        y = 2.72 + idx * 0.92
        add_text(s3, 6.4, y, 3.6, 0.3, lbl, size=12, bold=True, color=INK)
        add_text(s3, 9.6, y, 2.7, 0.3, val, size=11.5, bold=True, color=col, align=PP_ALIGN.RIGHT)
        add_rect(s3, 6.4, y + 0.38, 5.9, 0.16, fill_color=BORDER, border_color=None, radius=True)
        add_rect(s3, 6.4, y + 0.38, 5.9 * pct, 0.16, fill_color=col, border_color=None, radius=True)

    add_notes(s3, "UCI veri setinde 1.599 kırmızı ve 4.898 beyaz olmak üzere 6.497 örnek var. Kaliteyi en çok artıran alkol, en çok düşürenler yoğunluk ve sirkeleşmeye neden olan uçucu asitlik; pH ise mikrobiyolojik dengeyi belirliyor.")

    # ------------------------------------------------------------------
    # SLIDE 4: MAMDANİ MİMARİ AKIŞI
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4)
    add_header(s4, "03 · Sistem Mimarisi", "Mamdani Bulanık Çıkarım Süreci", 4)

    steps = [
        ("ADIM 1", "Bulanıklaştırma", "4 keskin kimyasal ölçüm yamuk ve üçgen üyelik fonksiyonlarıyla μ ∈ [0, 1] derecelerine çevrilir.", WHITE),
        ("ADIM 2", "Kural Değerlendirme", "30 EĞER–İSE kuralında VE bağlacı MIN operatörüyle hesaplanarak tetiklenme gücü α bulunur.", WHITE),
        ("ADIM 3", "Çıkarım & Birleştirme", "Her çıktı kümesi α seviyesinden kesilir (MIN) ve aktif kurallar MAX ile tek alanda birleştirilir.", WHITE),
        ("ADIM 4", "Durulaştırma (COG)", "Birleşik bulanık alanın ağırlık merkezi alınarak 0–10 arası keskin kalite puanı (y*) üretilir.", WINE_SOFT),
    ]
    for i, (st, hd, desc, fill) in enumerate(steps):
        x = 0.75 + i * 3.04
        add_rect(s4, x, 2.0, 2.74, 3.0, fill_color=fill, border_color=WINE if i == 3 else BORDER, radius=True)
        add_text(s4, x + 0.2, 2.22, 2.3, 0.3, st, size=10.5, bold=True, color=WINE)
        add_text(s4, x + 0.2, 2.58, 2.34, 0.45, hd, size=16, bold=True, color=INK)
        add_text(s4, x + 0.2, 3.12, 2.34, 1.7, desc, size=12.5, color=MUTED if i < 3 else INK, line_spacing=1.35)
        if i < 3:
            add_text(s4, x + 2.74, 3.25, 0.3, 0.4, "→", size=18, bold=True, color=WINE, align=PP_ALIGN.CENTER)

    add_rect(s4, 0.75, 5.45, 11.83, 1.0, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s4, 1.05, 5.75, 3.6, 0.4, "Ağırlık Merkezi (Centroid) Formülü:", size=13, color=MUTED)
    add_text(s4, 4.5, 5.72, 5.6, 0.45, "y* = [ ∫ y · μ_birleşik(y) dy ] / [ ∫ μ_birleşik(y) dy ]", size=15.5, bold=True, color=INK, align=PP_ALIGN.CENTER)
    add_text(s4, 10.1, 5.75, 2.2, 0.4, "401 nokta · Δy = 0,025", size=12, color=MUTED, align=PP_ALIGN.RIGHT)
    add_notes(s4, "Sistem 4 aşamalı klasik Mamdani akışını izler: bulanıklaştırma, MIN ile kural değerlendirme, MIN-MAX birleştirme ve 401 noktalı Ağırlık Merkezi durulaştırması.")

    # ------------------------------------------------------------------
    # SLIDE 5: GİRDİ ÜYELİK FONKSİYONLARI (Embedded 300 DPI Figure 1!)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5)
    add_header(s5, "04 · Bulanıklaştırma", "Girdi Değişkenleri ve Üyelik Fonksiyonları", 5)
    s5.shapes.add_picture(os.path.join(FIG_DIR, "fig1_girdi_uyelik_fonksiyonlari.png"),
                          Inches(1.15), Inches(1.60), width=Inches(8.35))
    add_rect(s5, 9.75, 1.75, 2.83, 4.75, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s5, 9.95, 1.98, 2.45, 0.35, "Tasarım İlkeleri", size=14.5, bold=True, color=WINE)
    add_text(s5, 9.95, 2.45, 2.45, 3.9,
             "• Uç kümeler (Düşük / Yüksek) için yamuk (trapmf) fonksiyonlar.\n\n"
             "• Orta kümeler için üçgen (trimf) fonksiyonlar.\n\n"
             "• Sınırlar UCI çeyreklik (Q25, Medyan, Q75) ve önoloji eşiklerine göre kalibre edildi.\n\n"
             "• %25–%40 örtüşme ile yumuşak geçiş sağlandı.",
             size=12, color=MUTED, line_spacing=1.32)
    add_notes(s5, "Girdi üyelik fonksiyonlarını UCI veri setinin çeyreklik dağılımına göre tasarladık. Yamuk ve üçgen fonksiyonların %25-40 örtüşmesi sayesinde sınır değerlerde ani sıçrama olmuyor.")

    # ------------------------------------------------------------------
    # SLIDE 6: ÇIKTI KÜMELERİ VE 30 KURAL
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6)
    add_header(s6, "05 · Çıktı ve Kural Tabanı", "4 Kalite Sınıfı ve 30 Uzman Kuralı", 6)

    s6.shapes.add_picture(os.path.join(FIG_DIR, "fig2_cikti_uyelik_fonksiyonlari.png"),
                          Inches(0.75), Inches(1.65), width=Inches(5.6))
    add_rect(s6, 0.75, 4.35, 5.6, 2.25, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s6, 0.98, 4.52, 5.15, 0.35, "Kural Tabanı Yapısı (Toplam 30 Kural)", size=14, bold=True, color=WINE)
    add_text(s6, 0.98, 4.95, 5.15, 1.5,
             "• 27 Temel Kural (3³): Alkol × Uçucu Asitlik × Yoğunluk kombinasyonlarının tamamı → %100 veri kapsaması.\n\n"
             "• 3 Uzman pH Kuralı (K28–K30): İdeal pH dengesini ve yüksek pH bozulma riskini yansıtır.",
             size=12.5, color=MUTED, line_spacing=1.35)

    # Selected core rules table on right
    tbl_shape = s6.shapes.add_table(8, 3, Inches(6.6), Inches(1.70), Inches(5.98), Inches(4.9))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(0.85)
    tbl.columns[1].width = Inches(3.88)
    tbl.columns[2].width = Inches(1.25)
    headers = ["No", "EĞER (Öncül Koşul)", "İSE (Kalite)"]
    for j, h in enumerate(headers):
        style_cell(tbl.cell(0, j), h, size=11, bold=True, color=WHITE, fill=WINE, align=PP_ALIGN.LEFT if j == 1 else PP_ALIGN.CENTER)

    rule_rows = [
        ("K01", "Alkol=Yüksek VE UA=Düşük VE Yoğ.=Düşük", "Çok İyi", NAVY),
        ("K04", "Alkol=Yüksek VE UA=Orta VE Yoğ.=Düşük", "İyi", SAGE),
        ("K10", "Alkol=Orta VE UA=Düşük VE Yoğ.=Düşük", "İyi", SAGE),
        ("K14", "Alkol=Orta VE UA=Orta VE Yoğ.=Orta", "Orta", AMBER),
        ("K27", "Alkol=Düşük VE UA=Yüksek VE Yoğ.=Yüksek", "Düşük", RED_WARN),
        ("K28", "Alkol=Yüksek VE UA=Düşük VE pH=Orta", "Çok İyi", NAVY),
        ("K30", "Alkol=Düşük VE UA=Yüksek VE pH=Yüksek", "Düşük", RED_WARN),
    ]
    for i, (rid, cond, cons, ccol) in enumerate(rule_rows, start=1):
        bg_c = WHITE if i % 2 == 1 else BG_PAPER
        style_cell(tbl.cell(i, 0), rid, size=11, bold=True, color=INK, fill=bg_c, align=PP_ALIGN.CENTER)
        style_cell(tbl.cell(i, 1), cond, size=10.5, color=INK, fill=bg_c, align=PP_ALIGN.LEFT)
        style_cell(tbl.cell(i, 2), cons, size=11, bold=True, color=ccol, fill=bg_c, align=PP_ALIGN.CENTER)
    add_notes(s6, "Çıktı 0-10 aralığında Düşük, Orta, İyi ve Çok İyi kümelerine ayrıldı. 27 temel kombinasyon hiçbir örneğin kuralsız kalmamasını garanti ederken, 3 pH kuralı dengeyi pekiştiriyor.")

    # ------------------------------------------------------------------
    # SLIDE 7: ADIM ADIM ÖRNEK ÇIKARIM & DURULAŞTIRMA (Figure 3!)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7)
    add_header(s7, "06 · Çalışma Örneği", "Mamdani Çıkarımı ve Durulaştırma Örneği", 7)
    s7.shapes.add_picture(os.path.join(FIG_DIR, "fig3_mamdani_durulastirma_ornegi.png"),
                          Inches(0.75), Inches(1.65), width=Inches(7.7))

    add_rect(s7, 8.70, 1.70, 3.88, 4.95, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s7, 8.95, 1.92, 3.4, 0.35, "Dengeli Beyaz Şarap Örneği", size=14.5, bold=True, color=WINE)
    add_text(s7, 8.95, 2.38, 3.4, 1.15,
             "Alkol: %10,9  →  μ_Orta = 0,73\n"
             "Uçucu Asitlik: 0,25  →  μ_Düşük = 1,00\n"
             "pH: 3,18  →  μ_Orta = 0,76\n"
             "Yoğunluk: 0,9924  →  μ_Düşük = 0,69",
             size=11.5, color=INK, line_spacing=1.38)
    add_rect(s7, 8.95, 3.72, 3.4, 0.015, fill_color=BORDER, border_color=None)
    add_text(s7, 8.95, 3.88, 3.4, 1.1,
             "Tetiklenen Kurallar:\n• K29 → İyi (α = 0,73)\n• K10 → İyi (α = 0,69)",
             size=12, color=MUTED, line_spacing=1.35)
    add_rect(s7, 8.95, 5.15, 3.4, 1.2, fill_color=WINE_SOFT, border_color=WINE, radius=True)
    add_text(s7, 9.15, 5.28, 3.0, 0.55, "6,80 / 10", size=26, bold=True, color=SAGE)
    add_text(s7, 9.15, 5.88, 3.0, 0.32, "Durulaştırılmış Sınıf: İYİ", size=12.5, bold=True, color=INK)
    add_notes(s7, "Örnek bir dengeli beyaz şarapta K29 ve K10 kuralları tetikleniyor, birleşik bulanık alanın ağırlık merkezi 6,80 (İyi) olarak hesaplanıyor.")

    # ------------------------------------------------------------------
    # SLIDE 8: DENEYSEL BULGULAR (6.497 Örnek)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8)
    add_header(s8, "07 · Deneysel Değerlendirme", "6.497 Gerçek Örnek Üzerinde Performans", 8)

    kpis = [
        ("%100", "Kural Kapsaması", WINE),
        ("0,711", "Kırmızı Şarap MAE", INK),
        ("%78,3", "Kırmızı T ≤ 1,0 Doğr.", SAGE),
        ("0,484", "Kırmızı Pearson r", NAVY),
    ]
    for i, (num, cap, col) in enumerate(kpis):
        x = 0.75 + i * 3.02
        add_rect(s8, x, 1.75, 2.76, 1.35, fill_color=WHITE, border_color=BORDER, radius=True)
        add_text(s8, x + 0.2, 1.92, 2.36, 0.6, num, size=28, bold=True, color=col)
        add_text(s8, x + 0.2, 2.60, 2.36, 0.32, cap, size=12, color=MUTED)

    tbl_s = s8.shapes.add_table(4, 8, Inches(0.75), Inches(3.45), Inches(11.83), Inches(2.25))
    t8 = tbl_s.table
    widths = [2.43, 1.2, 1.25, 1.25, 1.4, 1.4, 1.4, 1.5]
    for j, w in enumerate(widths):
        t8.columns[j].width = Inches(w)
    h8 = ["Alt Küme", "n", "MAE", "RMSE", "Pearson r", "T ≤ 0,5", "T ≤ 1,0", "4-Sınıf Doğr."]
    for j, h in enumerate(h8):
        style_cell(t8.cell(0, j), h, size=11.5, bold=True, color=WHITE, fill=WINE, align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)

    rows8 = [
        ("Kırmızı Şarap", "1.599", "0,711", "0,873", "0,484", "%36,84", "%78,30", "%68,86"),
        ("Beyaz Şarap", "4.898", "0,978", "1,252", "0,415", "%31,42", "%63,03", "%55,06"),
        ("Birleşik Veri Seti", "6.497", "0,912", "1,170", "0,441", "%32,75", "%66,78", "%58,46"),
    ]
    for i, r in enumerate(rows8, start=1):
        bg_c = WINE_SOFT if i == 3 else WHITE
        for j, v in enumerate(r):
            style_cell(t8.cell(i, j), v, size=12, bold=(i == 3 or j in (0, 2, 6)), color=INK, fill=bg_c, align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)

    add_text(s8, 0.75, 5.95, 11.83, 0.7,
             "Not: Hiçbir denetimli eğitim yapılmadan yalnızca 4 girdi ve 30 uzman kuralıyla kırmızı şarapta ulaşılan r = 0,484 korelasyonu,\ntekil en güçlü özellik olan alkolün korelasyonunu (r = 0,476) geride bırakmaktadır.",
             size=12, italic=True, color=MUTED, line_spacing=1.35)
    add_notes(s8, "Sıfır makine öğrenmesi eğitimiyle tüm 6.497 örnekte %100 kapsama sağlandı. Kırmızı şarapta 0,711 MAE ve ±1 toleransında %78,3 doğruluk elde edildi.")

    # ------------------------------------------------------------------
    # SLIDE 9: PERFORMANS GRAFİĞİ & 4 SENARYO (Figure 5!)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9)
    add_header(s9, "08 · Doğrulama", "Monotonluk Analizi ve Dört Örnek Senaryo", 9)

    s9.shapes.add_picture(os.path.join(FIG_DIR, "fig5_performans_degerlendirme.png"),
                          Inches(0.75), Inches(1.62), width=Inches(11.83))

    scens = [
        ("Kusurlu Kırmızı", "3,90 · Düşük", RED_WARN),
        ("Standart Sofra", "5,56 · Orta", AMBER),
        ("Dengeli Beyaz", "6,80 · İyi", SAGE),
        ("Rezerv Şarap", "8,56 · Çok İyi", NAVY),
    ]
    for i, (nm, sc, col) in enumerate(scens):
        x = 0.75 + i * 3.02
        add_rect(s9, x, 5.65, 2.76, 1.0, fill_color=WHITE, border_color=BORDER, radius=True)
        add_text(s9, x + 0.18, 5.76, 2.4, 0.32, nm, size=11.5, color=MUTED)
        add_text(s9, x + 0.18, 6.10, 2.4, 0.4, sc, size=16, bold=True, color=col)
    add_notes(s9, "Gerçek kalite puanı arttıkça Mamdani tahmin ortalaması da monoton biçimde artıyor. Alttaki 4 senaryoda her kalite sınıfı net biçimde ayrışıyor.")

    # ------------------------------------------------------------------
    # SLIDE 10: KARAR YÜZEYİ & CANLI DEMO (Figure 4!)
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10)
    add_header(s10, "09 · Karar Yüzeyi & Uygulama", "Doğrusal Olmayan Karar Yüzeyi ve Canlı Demo", 10)

    s10.shapes.add_picture(os.path.join(FIG_DIR, "fig4_karar_yuzeyi.png"),
                           Inches(0.75), Inches(1.68), width=Inches(7.35))

    add_rect(s10, 8.35, 1.72, 4.23, 4.9, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s10, 8.60, 1.98, 3.7, 0.38, "Etkileşimli Web Demosu", size=16, bold=True, color=WINE)
    add_text(s10, 8.60, 2.50, 3.75, 3.9,
             "1. Anlık Kaydırıcı Kontrolü\nAlkol, uçucu asitlik, pH ve yoğunluk değiştirildikçe μ değerleri canlı güncellenir.\n\n"
             "2. Şeffaf Kural İzleyici\nTetiklenen tüm IF–THEN kuralları α gücü ve önolojik gerekçesiyle listelenir.\n\n"
             "3. Gerçek UCI Karşılaştırması\nTek tıkla gerçek UCI şarap örnekleri yüklenip uzman puanıyla karşılaştırılır.",
             size=12.5, color=MUTED, line_spacing=1.35)
    add_notes(s10, "Karar yüzeyi alkol yükselip uçucu asitlik düştüğünde kalitenin pürüzsüz biçimde arttığını gösteriyor. Şimdi etkileşimli web demomuza geçip canlı test yapalım.")

    # ------------------------------------------------------------------
    # SLIDE 11: SONUÇ VE ÖNERİLER
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11)
    add_header(s11, "10 · Sonuç", "Temel Çıkarımlar ve Gelecek Çalışmalar", 11)

    add_rect(s11, 0.75, 1.85, 5.72, 3.75, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s11, 1.0, 2.10, 5.2, 0.4, "Elde Edilen Kazanımlar", size=16, bold=True, color=WINE)
    add_text(s11, 1.0, 2.62, 5.2, 2.8,
             "• Yalnızca 4 fizikokimyasal özellik ve 30 okunabilir uzman kuralıyla sıfır eğitim maliyetinde şeffaf kalite tahmini sağlandı.\n\n"
             "• Kırmızı şarapta %78,3 (T ≤ 1,0) doğruluk ve r = 0,484 korelasyon elde edildi.\n\n"
             "• Üreticiye puanın yanında kararın kimyasal gerekçesini sunan canlı web demosu ve Gazi tez formatında rapor üretildi.",
             size=13, color=INK, line_spacing=1.38)

    add_rect(s11, 6.86, 1.85, 5.72, 3.75, fill_color=WHITE, border_color=BORDER, radius=True)
    add_text(s11, 7.11, 2.10, 5.2, 0.4, "Gelecek Çalışma Önerileri", size=16, bold=True, color=NAVY)
    add_text(s11, 7.11, 2.62, 5.2, 2.8,
             "• Kırmızı ve beyaz şaraplar için ayrı kalibre edilmiş üyelik fonksiyonu setleri tanımlanması.\n\n"
             "• Sülfatlar ve serbest SO₂ parametrelerinin hiyerarşik bulanık sistemle (H-FIS) modele eklenmesi.\n\n"
             "• Genetik Algoritma (GA) veya ANFIS ile açıklanabilirliği koruyan hibrit parametre optimizasyonu.",
             size=13, color=INK, line_spacing=1.38)

    add_rect(s11, 0.75, 5.95, 11.83, 0.72, fill_color=WINE_SOFT, border_color=WINE, radius=True)
    add_text(s11, 1.0, 6.13, 6.8, 0.38, "Dinlediğiniz için teşekkürler. Sorularınızı alabilirim.", size=15, bold=True, color=WINE)
    add_text(s11, 7.8, 6.16, 4.5, 0.35, "archive.ics.uci.edu/dataset/186/wine+quality", size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    add_notes(s11, "Özetle 4 kimyasal girdi ve 30 şeffaf kural ile açıklanabilir bir kalite değerlendirme sistemi kurduk. Dinlediğiniz için teşekkürler, sorularınızı alabilirim.")

    prs.save(output_path)
    print(f"Saved PPTX: {output_path}")


def build_print_pdf(pdf_output_path):
    """Build a self-contained offline 16:9 multi-page HTML deck and print via headless Chrome."""
    import base64

    def img_b64(fname):
        with open(os.path.join(FIG_DIR, fname), "rb") as f:
            return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")

    f1 = img_b64("fig1_girdi_uyelik_fonksiyonlari.png")
    f2 = img_b64("fig2_cikti_uyelik_fonksiyonlari.png")
    f3 = img_b64("fig3_mamdani_durulastirma_ornegi.png")
    f4 = img_b64("fig4_karar_yuzeyi.png")
    f5 = img_b64("fig5_performans_degerlendirme.png")

    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8" />
<title>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</title>
<style>
  @page {{
    size: 13.333in 7.5in;
    margin: 0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
    color: #1C1917;
    background: #FAF9F7;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .slide {{
    width: 13.333in;
    height: 7.5in;
    padding: 0.55in 0.75in 0.45in 0.75in;
    background: #FAF9F7;
    position: relative;
    page-break-after: always;
    break-after: page;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }}
  .slide:last-child {{ page-break-after: auto; break-after: auto; }}
  .topbar {{
    position: absolute; top: 0; left: 0; right: 0; height: 7px; background: #7A1C35;
  }}
  .tag {{ font-size: 11px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: #7A1C35; }}
  h2 {{ font-size: 27px; font-weight: 700; margin-top: 6px; padding-bottom: 12px; border-bottom: 1.5px solid #E2DFD9; letter-spacing: -0.01em; }}
  .content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 18px; padding-top: 16px; }}
  .footer {{
    display: flex; justify-content: space-between; align-items: center;
    font-size: 10.5px; color: #57534E; padding-top: 8px;
  }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }}
  .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 22px; }}
  .card {{
    background: #FFFFFF; border: 1px solid #E2DFD9; border-radius: 12px; padding: 20px;
  }}
  .card-wine {{
    background: #F6ECEF; border: 1.2px solid #7A1C35; border-radius: 12px; padding: 20px;
  }}
  .muted {{ color: #57534E; }}
  .wine {{ color: #7A1C35; }}
  .sage {{ color: #2D6A4F; }}
  .amber {{ color: #B7791F; }}
  .navy {{ color: #1D4E89; }}
  .red {{ color: #9E2A2B; }}
  .mono {{ font-family: "DejaVu Sans Mono", monospace; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; background: #FFF; border-radius: 10px; overflow: hidden; border: 1px solid #E2DFD9; }}
  th {{ background: #7A1C35; color: #FFF; padding: 10px 12px; text-align: center; font-weight: 700; }}
  th:first-child {{ text-align: left; }}
  td {{ padding: 9px 12px; border-bottom: 1px solid #E2DFD9; text-align: center; }}
  td:first-child {{ text-align: left; }}
  tr.hl td {{ background: #F6ECEF; font-weight: 700; }}
  .bar-bg {{ height: 10px; background: #E2DFD9; border-radius: 999px; overflow: hidden; margin-top: 6px; }}
  .bar-fill {{ height: 100%; border-radius: 999px; }}
  img.fig {{ max-width: 100%; max-height: 100%; object-fit: contain; border-radius: 8px; background: #FFF; border: 1px solid #E2DFD9; padding: 6px; }}
</style>
</head>
<body>

<!-- SLIDE 1 -->
<section class="slide" style="justify-content:space-between;">
  <div class="topbar" style="height:10px;"></div>
  <div style="display:flex; justify-content:space-between; font-size:12px; font-weight:700; letter-spacing:0.12em; color:#57534E; margin-top:8px;">
    <span>GAZİ ÜNİVERSİTESİ · PROJE SUNUMU</span>
    <span>ARALIK 2026</span>
  </div>
  <div style="max-width:10.5in;">
    <div style="width:76px; height:6px; background:#7A1C35; border-radius:4px; margin-bottom:22px;"></div>
    <h1 style="font-size:46px; line-height:1.15; font-weight:700; letter-spacing:-0.02em;">
      Mamdani Bulanık Mantık Sistemi ile<br>Şarap Kalitesi Değerlendirmesi
    </h1>
    <p style="font-size:19px; color:#57534E; line-height:1.45; margin-top:20px; max-width:8.6in;">
      Fizikokimyasal laboratuvar ölçümlerinden açıklanabilir EĞER–İSE kuralları ve ağırlık merkezi durulaştırmasıyla sayısal kalite tahmini.
    </p>
  </div>
  <div style="border-top:1.5px solid #E2DFD9; padding-top:16px; display:flex; justify-content:space-between; font-size:13px; color:#57534E;">
    <span><strong style="color:#1C1917;">Veri Seti:</strong> UCI Machine Learning Repository — Wine Quality (n = 6.497)</span>
    <span class="wine" style="font-weight:700;">Yöntem: Mamdani MIN–MAX · 30 Kural · Centroid (COG)</span>
  </div>
</section>

<!-- SLIDE 2 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">01 · Problem Tanımı</div>
  <h2>Neden Bulanık Mantık ile Kalite Değerlendirmesi?</h2>
  <div class="content">
    <div class="grid-3">
      <div class="card">
        <div class="mono muted" style="font-size:11px; font-weight:700;">GELENEKSEL YÖNTEM</div>
        <h3 style="font-size:19px; margin:10px 0;">Duyusal Tadım Analizi</h3>
        <p class="muted" style="font-size:14px; line-height:1.55;">Uzman tadımcılara (sommelier) dayanır. Öznel, zaman alıcı ve yüksek maliyetlidir; değerlendiriciler arasında tutarsızlık oluşabilir.</p>
      </div>
      <div class="card">
        <div class="mono muted" style="font-size:11px; font-weight:700;">KLASİK YAZILIM / ML</div>
        <h3 style="font-size:19px; margin:10px 0;">Keskin Eşikler &amp; Kara Kutu</h3>
        <p class="muted" style="font-size:14px; line-height:1.55;">Klasik if-else eşikleri sınırda yapay sıçrama üretir. Karmaşık ML modelleri yüksek doğruluk sunsa da üreticiye kararın nedenini açıklayamaz.</p>
      </div>
      <div class="card-wine">
        <div class="mono wine" style="font-size:11px; font-weight:700;">ÖNERİLEN ÇÖZÜM</div>
        <h3 style="font-size:19px; margin:10px 0;">Mamdani Bulanık Sistemi</h3>
        <p style="font-size:14px; line-height:1.55;">Nesnel kimyasal ölçümleri insan dilindeki kavramlara (Düşük, Orta, Yüksek) dönüştürerek şeffaf, yumuşak geçişli ve açıklanabilir kalite puanı üretir.</p>
      </div>
    </div>
    <div style="border-left:5px solid #7A1C35; padding:10px 18px; font-size:15px; font-weight:600;">
      Amaç: Alkol, uçucu asitlik, pH ve yoğunluk değerlerinden hem 0–10 arası sayısal puan hem de okunabilir dilsel sınıf üretmek.
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">02 / 11</span></div>
</section>

<!-- SLIDE 3 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">02 · Veri Seti</div>
  <h2>UCI Wine Quality Dataset (Cortez vd., 2009)</h2>
  <div class="content">
    <div style="display:grid; grid-template-columns: 5fr 7fr; gap:24px; align-items:stretch;">
      <div style="display:flex; flex-direction:column; gap:16px;">
        <div class="grid-2" style="gap:14px;">
          <div class="card"><div class="mono wine" style="font-size:30px; font-weight:700;">6.497</div><div class="muted" style="font-size:12px; margin-top:4px;">Toplam Örnek</div></div>
          <div class="card"><div class="mono" style="font-size:22px; font-weight:700;">1.599 / 4.898</div><div class="muted" style="font-size:12px; margin-top:8px;">Kırmızı / Beyaz</div></div>
        </div>
        <p class="muted" style="font-size:14px; line-height:1.55;">
          Portekiz’in kuzeyindeki <em>Vinho Verde</em> şaraplarına ait 11 fizikokimyasal test ölçümü ve en az 3 uzmanın medyan duyusal kalite puanı (gözlenen aralık 3–9, ort. 5,82, eksik veri yok).
        </p>
        <div class="card-wine" style="font-size:14px; line-height:1.6;">
          <strong>Seçilen 4 Temel Girdi:</strong><br>Alkol Oranı · Uçucu Asitlik · pH Değeri · Yoğunluk
        </div>
      </div>
      <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
        <div style="font-size:16px; font-weight:700; margin-bottom:10px;">Kalite ile Korelasyon ve Önolojik Rol</div>
        <div>
          <div style="display:flex; justify-content:space-between; font-size:13px;"><strong>Alkol Oranı (%8,0–14,9)</strong><strong class="mono sage">r = +0,444</strong></div>
          <div class="bar-bg"><div class="bar-fill" style="width:88%; background:#2D6A4F;"></div></div>
        </div>
        <div>
          <div style="display:flex; justify-content:space-between; font-size:13px;"><strong>Yoğunluk (0,987–1,039 g/cm³)</strong><strong class="mono wine">r = −0,306</strong></div>
          <div class="bar-bg"><div class="bar-fill" style="width:64%; background:#7A1C35;"></div></div>
        </div>
        <div>
          <div style="display:flex; justify-content:space-between; font-size:13px;"><strong>Uçucu Asitlik (0,08–1,58 g/dm³)</strong><strong class="mono red">r = −0,266 (Kırmızı: −0,391)</strong></div>
          <div class="bar-bg"><div class="bar-fill" style="width:78%; background:#9E2A2B;"></div></div>
        </div>
        <div>
          <div style="display:flex; justify-content:space-between; font-size:13px;"><strong>pH Değeri (2,72–4,01 · İdeal 3,1–3,35)</strong><strong class="amber">Doğrusal olmayan denge</strong></div>
          <div class="bar-bg"><div class="bar-fill" style="width:46%; background:#B7791F;"></div></div>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">03 / 11</span></div>
</section>

<!-- SLIDE 4 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">03 · Sistem Mimarisi</div>
  <h2>Mamdani Bulanık Çıkarım Süreci</h2>
  <div class="content">
    <div class="grid-4">
      <div class="card"><div class="mono wine" style="font-size:11px; font-weight:700;">ADIM 1</div><h3 style="font-size:17px; margin:10px 0;">Bulanıklaştırma</h3><p class="muted" style="font-size:13.5px; line-height:1.5;">4 keskin kimyasal ölçüm yamuk ve üçgen üyelik fonksiyonlarıyla μ ∈ [0, 1] derecelerine çevrilir.</p></div>
      <div class="card"><div class="mono wine" style="font-size:11px; font-weight:700;">ADIM 2</div><h3 style="font-size:17px; margin:10px 0;">Kural Değerlendirme</h3><p class="muted" style="font-size:13.5px; line-height:1.5;">30 EĞER–İSE kuralında VE bağlacı <strong>MIN</strong> operatörüyle hesaplanarak tetiklenme gücü α bulunur.</p></div>
      <div class="card"><div class="mono wine" style="font-size:11px; font-weight:700;">ADIM 3</div><h3 style="font-size:17px; margin:10px 0;">Çıkarım &amp; Birleştirme</h3><p class="muted" style="font-size:13.5px; line-height:1.5;">Her çıktı kümesi α seviyesinden kesilir (<strong>MIN</strong>) ve aktif kurallar <strong>MAX</strong> ile birleştirilir.</p></div>
      <div class="card-wine"><div class="mono wine" style="font-size:11px; font-weight:700;">ADIM 4</div><h3 style="font-size:17px; margin:10px 0;">Durulaştırma (COG)</h3><p style="font-size:13.5px; line-height:1.5;">Birleşik bulanık alanın ağırlık merkezi alınarak 0–10 arası keskin kalite puanı (y*) üretilir.</p></div>
    </div>
    <div class="card" style="display:flex; justify-content:space-between; align-items:center; padding:18px 24px;">
      <span class="muted" style="font-size:14px;">Ağırlık Merkezi (Centroid) Formülü:</span>
      <span class="mono" style="font-size:16px; font-weight:700;">y* = [ ∫ y · μ_birleşik(y) dy ] / [ ∫ μ_birleşik(y) dy ]</span>
      <span class="muted mono" style="font-size:12.5px;">401 nokta · Δy = 0,025</span>
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">04 / 11</span></div>
</section>

<!-- SLIDE 5 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">04 · Bulanıklaştırma</div>
  <h2>Girdi Değişkenleri ve Üyelik Fonksiyonları</h2>
  <div class="content">
    <div style="display:grid; grid-template-columns: 8.5fr 3.5fr; gap:20px; align-items:center;">
      <img class="fig" src="{f1}" style="max-height:4.9in;" />
      <div class="card" style="font-size:13.5px; line-height:1.6;">
        <div class="wine" style="font-size:15px; font-weight:700; margin-bottom:12px;">Tasarım İlkeleri</div>
        <p class="muted" style="margin-bottom:12px;">• Uç kümeler (Düşük / Yüksek) için yamuk (<span class="mono">trapmf</span>) fonksiyonlar.</p>
        <p class="muted" style="margin-bottom:12px;">• Orta kümeler için üçgen (<span class="mono">trimf</span>) fonksiyonlar.</p>
        <p class="muted" style="margin-bottom:12px;">• Sınırlar UCI çeyreklik (Q25, Medyan, Q75) ve önoloji eşiklerine göre kalibre edildi.</p>
        <p class="muted">• %25–%40 örtüşme ile karar yüzeyinde yumuşak geçiş sağlandı.</p>
      </div>
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">05 / 11</span></div>
</section>

<!-- SLIDE 6 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">05 · Çıktı ve Kural Tabanı</div>
  <h2>4 Kalite Sınıfı ve 30 Uzman Kuralı</h2>
  <div class="content">
    <div style="display:grid; grid-template-columns: 5.5fr 6.5fr; gap:20px; align-items:start;">
      <div style="display:flex; flex-direction:column; gap:14px;">
        <img class="fig" src="{f2}" style="max-height:2.45in;" />
        <div class="card" style="font-size:13px; line-height:1.55;">
          <div class="wine" style="font-weight:700; font-size:14.5px; margin-bottom:8px;">Kural Tabanı Yapısı (30 Kural)</div>
          <p class="muted" style="margin-bottom:8px;">• <strong>27 Temel Kural (3³):</strong> Alkol × Uçucu Asitlik × Yoğunluk kombinasyonlarının tamamı → <strong>%100 kapsama</strong>.</p>
          <p class="muted">• <strong>3 Uzman pH Kuralı (K28–K30):</strong> İdeal pH dengesini ve yüksek pH bozulma riskini yansıtır.</p>
        </div>
      </div>
      <table>
        <thead><tr><th style="text-align:center;">No</th><th style="text-align:left;">EĞER (Öncül Koşul)</th><th>İSE (Kalite)</th></tr></thead>
        <tbody>
          <tr><td class="mono" style="text-align:center; font-weight:700;">K01</td><td style="text-align:left;">Alkol=Yüksek VE UA=Düşük VE Yoğ.=Düşük</td><td class="navy" style="font-weight:700;">Çok İyi</td></tr>
          <tr><td class="mono" style="text-align:center; font-weight:700;">K04</td><td style="text-align:left;">Alkol=Yüksek VE UA=Orta VE Yoğ.=Düşük</td><td class="sage" style="font-weight:700;">İyi</td></tr>
          <tr><td class="mono" style="text-align:center; font-weight:700;">K10</td><td style="text-align:left;">Alkol=Orta VE UA=Düşük VE Yoğ.=Düşük</td><td class="sage" style="font-weight:700;">İyi</td></tr>
          <tr><td class="mono" style="text-align:center; font-weight:700;">K14</td><td style="text-align:left;">Alkol=Orta VE UA=Orta VE Yoğ.=Orta</td><td class="amber" style="font-weight:700;">Orta</td></tr>
          <tr><td class="mono" style="text-align:center; font-weight:700;">K27</td><td style="text-align:left;">Alkol=Düşük VE UA=Yüksek VE Yoğ.=Yüksek</td><td class="red" style="font-weight:700;">Düşük</td></tr>
          <tr><td class="mono" style="text-align:center; font-weight:700;">K28</td><td style="text-align:left;">Alkol=Yüksek VE UA=Düşük VE pH=Orta</td><td class="navy" style="font-weight:700;">Çok İyi</td></tr>
          <tr><td class="mono" style="text-align:center; font-weight:700;">K30</td><td style="text-align:left;">Alkol=Düşük VE UA=Yüksek VE pH=Yüksek</td><td class="red" style="font-weight:700;">Düşük</td></tr>
        </tbody>
      </table>
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">06 / 11</span></div>
</section>

<!-- SLIDE 7 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">06 · Çalışma Örneği</div>
  <h2>Mamdani Çıkarımı ve Durulaştırma Örneği</h2>
  <div class="content">
    <div style="display:grid; grid-template-columns: 7.8fr 4.2fr; gap:20px; align-items:center;">
      <img class="fig" src="{f3}" style="max-height:4.6in;" />
      <div class="card" style="display:flex; flex-direction:column; gap:14px;">
        <div class="wine" style="font-size:15.5px; font-weight:700;">Dengeli Beyaz Şarap Örneği</div>
        <div class="mono" style="font-size:12.5px; line-height:1.7;">
          Alkol: %10,9 → μ_Orta = 0,73<br>
          UA: 0,25 → μ_Düşük = 1,00<br>
          pH: 3,18 → μ_Orta = 0,76<br>
          Yoğunluk: 0,9924 → μ_Düşük = 0,69
        </div>
        <div style="border-top:1px solid #E2DFD9; padding-top:10px; font-size:13px; color:#57534E; line-height:1.6;">
          <strong style="color:#1C1917;">Tetiklenen Kurallar:</strong><br>
          • <strong>K29</strong> → İyi (α = 0,73)<br>
          • <strong>K10</strong> → İyi (α = 0,69)
        </div>
        <div class="card-wine" style="padding:14px;">
          <div class="mono sage" style="font-size:28px; font-weight:700;">6,80 / 10</div>
          <div style="font-size:13px; font-weight:700; margin-top:4px;">Durulaştırılmış Sınıf: İYİ</div>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">07 / 11</span></div>
</section>

<!-- SLIDE 8 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">07 · Deneysel Değerlendirme</div>
  <h2>6.497 Gerçek Örnek Üzerinde Performans</h2>
  <div class="content">
    <div class="grid-4">
      <div class="card"><div class="mono wine" style="font-size:30px; font-weight:700;">%100</div><div class="muted" style="font-size:12.5px; margin-top:4px;">Kural Kapsaması</div></div>
      <div class="card"><div class="mono" style="font-size:30px; font-weight:700;">0,711</div><div class="muted" style="font-size:12.5px; margin-top:4px;">Kırmızı Şarap MAE</div></div>
      <div class="card"><div class="mono sage" style="font-size:30px; font-weight:700;">%78,3</div><div class="muted" style="font-size:12.5px; margin-top:4px;">Kırmızı T ≤ 1,0 Doğr.</div></div>
      <div class="card"><div class="mono navy" style="font-size:30px; font-weight:700;">0,484</div><div class="muted" style="font-size:12.5px; margin-top:4px;">Kırmızı Pearson r</div></div>
    </div>
    <table>
      <thead><tr><th>Alt Küme</th><th>n</th><th>MAE</th><th>RMSE</th><th>Pearson r</th><th>T ≤ 0,5</th><th>T ≤ 1,0</th><th>4-Sınıf Doğr.</th></tr></thead>
      <tbody class="mono">
        <tr><td style="font-family:inherit; font-weight:600;">Kırmızı Şarap</td><td>1.599</td><td style="font-weight:700;">0,711</td><td>0,873</td><td style="font-weight:700;">0,484</td><td>%36,84</td><td style="font-weight:700;">%78,30</td><td style="font-weight:700;">%68,86</td></tr>
        <tr><td style="font-family:inherit; font-weight:600;">Beyaz Şarap</td><td>4.898</td><td>0,978</td><td>1,252</td><td>0,415</td><td>%31,42</td><td>%63,03</td><td>%55,06</td></tr>
        <tr class="hl"><td style="font-family:inherit;">Birleşik Veri Seti</td><td>6.497</td><td>0,912</td><td>1,170</td><td>0,441</td><td>%32,75</td><td>%66,78</td><td>%58,46</td></tr>
      </tbody>
    </table>
    <p class="muted" style="font-size:13px; font-style:italic;">
      Not: Hiçbir denetimli eğitim yapılmadan yalnızca 4 girdi ve 30 uzman kuralıyla kırmızı şarapta ulaşılan r = 0,484 korelasyonu, tekil en güçlü özellik olan alkolün korelasyonunu (r = 0,476) geride bırakmaktadır.
    </p>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">08 / 11</span></div>
</section>

<!-- SLIDE 9 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">08 · Doğrulama</div>
  <h2>Monotonluk Analizi ve Dört Örnek Senaryo</h2>
  <div class="content">
    <img class="fig" src="{f5}" style="max-height:3.75in; width:100%;" />
    <div class="grid-4">
      <div class="card" style="padding:14px 16px;"><div class="muted" style="font-size:12px;">Kusurlu Kırmızı</div><div class="mono red" style="font-size:18px; font-weight:700; margin-top:4px;">3,90 · Düşük</div></div>
      <div class="card" style="padding:14px 16px;"><div class="muted" style="font-size:12px;">Standart Sofra</div><div class="mono amber" style="font-size:18px; font-weight:700; margin-top:4px;">5,56 · Orta</div></div>
      <div class="card" style="padding:14px 16px;"><div class="muted" style="font-size:12px;">Dengeli Beyaz</div><div class="mono sage" style="font-size:18px; font-weight:700; margin-top:4px;">6,80 · İyi</div></div>
      <div class="card" style="padding:14px 16px;"><div class="muted" style="font-size:12px;">Rezerv Şarap</div><div class="mono navy" style="font-size:18px; font-weight:700; margin-top:4px;">8,56 · Çok İyi</div></div>
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">09 / 11</span></div>
</section>

<!-- SLIDE 10 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">09 · Karar Yüzeyi &amp; Uygulama</div>
  <h2>Doğrusal Olmayan Karar Yüzeyi ve Canlı Demo</h2>
  <div class="content">
    <div style="display:grid; grid-template-columns: 7.4fr 4.6fr; gap:20px; align-items:center;">
      <img class="fig" src="{f4}" style="max-height:4.7in;" />
      <div class="card" style="font-size:13.5px; line-height:1.6;">
        <div class="wine" style="font-size:16px; font-weight:700; margin-bottom:14px;">Etkileşimli Web Demosu</div>
        <p style="margin-bottom:12px;"><strong>1. Anlık Kaydırıcı Kontrolü</strong><br><span class="muted">Alkol, uçucu asitlik, pH ve yoğunluk değiştirildikçe μ değerleri canlı güncellenir.</span></p>
        <p style="margin-bottom:12px;"><strong>2. Şeffaf Kural İzleyici</strong><br><span class="muted">Tetiklenen tüm IF–THEN kuralları α gücü ve önolojik gerekçesiyle listelenir.</span></p>
        <p><strong>3. Gerçek UCI Karşılaştırması</strong><br><span class="muted">Tek tıkla gerçek UCI şarap örnekleri yüklenip uzman puanıyla karşılaştırılır.</span></p>
      </div>
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">10 / 11</span></div>
</section>

<!-- SLIDE 11 -->
<section class="slide">
  <div class="topbar"></div>
  <div class="tag">10 · Sonuç</div>
  <h2>Temel Çıkarımlar ve Gelecek Çalışmalar</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card" style="font-size:14px; line-height:1.65;">
        <div class="wine" style="font-size:16.5px; font-weight:700; margin-bottom:12px;">Elde Edilen Kazanımlar</div>
        <p style="margin-bottom:10px;">• Yalnızca 4 fizikokimyasal özellik ve 30 okunabilir uzman kuralıyla sıfır eğitim maliyetinde şeffaf kalite tahmini sağlandı.</p>
        <p style="margin-bottom:10px;">• Kırmızı şarapta <strong>%78,3 (T ≤ 1,0)</strong> doğruluk ve <strong>r = 0,484</strong> korelasyon elde edildi.</p>
        <p>• Üreticiye puanın yanında kararın kimyasal gerekçesini sunan canlı web demosu ve Gazi tez formatında rapor üretildi.</p>
      </div>
      <div class="card" style="font-size:14px; line-height:1.65;">
        <div class="navy" style="font-size:16.5px; font-weight:700; margin-bottom:12px;">Gelecek Çalışma Önerileri</div>
        <p style="margin-bottom:10px;">• Kırmızı ve beyaz şaraplar için ayrı kalibre edilmiş üyelik fonksiyonu setleri tanımlanması.</p>
        <p style="margin-bottom:10px;">• Sülfatlar ve serbest SO₂ parametrelerinin hiyerarşik bulanık sistemle (H-FIS) modele eklenmesi.</p>
        <p>• Genetik Algoritma (GA) veya ANFIS ile açıklanabilirliği koruyan hibrit parametre optimizasyonu.</p>
      </div>
    </div>
    <div class="card-wine" style="display:flex; justify-content:space-between; align-items:center; padding:16px 24px;">
      <span class="wine" style="font-size:16px; font-weight:700;">Dinlediğiniz için teşekkürler. Sorularınızı alabilirim.</span>
      <span class="muted mono" style="font-size:12px;">archive.ics.uci.edu/dataset/186/wine+quality</span>
    </div>
  </div>
  <div class="footer"><span>Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi</span><span class="mono" style="font-weight:700;">11 / 11</span></div>
</section>

</body>
</html>"""

    print_html = os.path.join(OUT_DIR, "_sunum_print.html")
    with open(print_html, "w", encoding="utf-8") as f:
        f.write(html)

    cmd = [
        "/usr/bin/google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_output_path}",
        f"file://{print_html}",
    ]
    subprocess.run(cmd, check=True)
    os.remove(print_html)
    print(f"Saved PDF: {pdf_output_path}")


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    build_pptx(os.path.join(OUT_DIR, "Sunum_Mamdani_Sarap_Kalitesi.pptx"))
    build_print_pdf(os.path.join(OUT_DIR, "Sunum_Mamdani_Sarap_Kalitesi.pdf"))
