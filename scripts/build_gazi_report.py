"""
Gazi Üniversitesi Fen Bilimleri Enstitüsü Tez Yazım Kılavuzu'na Uygun
DOCX Rapor Üretici: Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi
"""
import os
import json
import sys
sys.path.insert(0, "/home/antigravity/wine-fuzzy-mamdani/src")

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

from mamdani_fis import RULES, INPUT_SPECS, OUTPUT_SPEC


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table, color="444444", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="8" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="CCCCCC"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_page_number_field(paragraph, font_size=11):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(font_size)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    r = run._r
    r.append(fldChar1)
    r.append(instrText)
    r.append(fldChar2)
    r.append(fldChar3)


def set_section_page_num_fmt(section, fmt="decimal", start=None):
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))


def apply_gazi_margins(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(4.0)   # 2.5 cm + 1.5 cm cilt payı
    section.right_margin = Cm(2.5)
    section.top_margin = Cm(3.0)
    section.bottom_margin = Cm(2.5)
    section.footer_distance = Cm(1.25)


def add_styled_paragraph(doc, text, size=12, bold=False, italic=False,
                         align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.5,
                         space_before=0, space_after=6, first_line_indent=0):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if first_line_indent:
        pf.first_line_indent = Cm(first_line_indent)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    return p


def add_h1(doc, text, new_page=True, centered=False):
    if new_page:
        doc.add_page_break()
    p = add_styled_paragraph(
        doc, text.upper(), size=14, bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER if centered else WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.5, space_before=0, space_after=12
    )
    p.paragraph_format.keep_with_next = True
    return p


def add_h2(doc, text):
    p = add_styled_paragraph(
        doc, text.upper(), size=12, bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.5, space_before=12, space_after=6
    )
    p.paragraph_format.keep_with_next = True
    return p


def add_h3(doc, text):
    p = add_styled_paragraph(
        doc, text, size=12, bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.5, space_before=8, space_after=4
    )
    p.paragraph_format.keep_with_next = True
    return p


def add_table_caption(doc, label, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(10)
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    r1 = p.add_run(f"{label} ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.bold = True
    r2 = p.add_run(caption)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)
    return p


def add_figure(doc, img_path, label, caption, width_cm=14.0):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(10)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.line_spacing = 1.0
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(10)
    r1 = p_cap.add_run(f"{label} ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.bold = True
    r2 = p_cap.add_run(caption)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)


def add_academic_table(doc, headers, rows, font_size=10, col_widths=None, align_cols=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    # Header row
    hdr_cells = tbl.rows[0].cells
    for j, h in enumerate(headers):
        cell = hdr_cells[j]
        set_cell_shading(cell, "F2F2F2")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (not align_cols or align_cols[j] == "c") else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(str(h))
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = True
        if col_widths:
            cell.width = Cm(col_widths[j])

    # Data rows
    for i, row_data in enumerate(rows):
        row_cells = tbl.rows[i + 1].cells
        for j, val in enumerate(row_data):
            cell = row_cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            if align_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if align_cols[j] == "l" else WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            if col_widths:
                cell.width = Cm(col_widths[j])
    # Spacer after table
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)
    return tbl


def fmt_tr(val, decimals=2):
    """Turkish decimal formatting with comma."""
    return f"{val:.{decimals}f}".replace(".", ",")


def build_report(results_path, fig_dir, output_docx):
    with open(results_path, "r", encoding="utf-8") as f:
        res = json.load(f)

    red = res["red"]
    white = res["white"]
    comb = res["combined"]
    ds_stats = res["dataset_stats_combined"]
    scenarios = res["scenarios"]

    doc = Document()

    # Configure default Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    # =========================================================================
    # SECTION 1: COVER PAGES & ETHICS (No Page Numbers)
    # =========================================================================
    sec0 = doc.sections[0]
    apply_gazi_margins(sec0)
    sec0.different_first_page_header_footer = False

    # --- DIŞ KAPAK ---
    add_styled_paragraph(doc, "T.C.", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "GAZİ ÜNİVERSİTESİ", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "FEN BİLİMLERİ ENSTİTÜSÜ", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=60)

    add_styled_paragraph(
        doc,
        "MAMDANİ BULANIK MANTIK SİSTEMİ İLE\nŞARAP KALİTESİ DEĞERLENDİRMESİ",
        size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=60
    )

    add_styled_paragraph(doc, "[ÖĞRENCİ ADI SOYADI]", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=40)

    add_styled_paragraph(doc, "PROJE / DÖNEM TEZİ RAPORU", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=4)
    add_styled_paragraph(doc, "BİLGİSAYAR MÜHENDİSLİĞİ ANABİLİM DALI", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=90)

    add_styled_paragraph(doc, "GAZİ ÜNİVERSİTESİ", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "FEN BİLİMLERİ ENSTİTÜSÜ", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=18)
    add_styled_paragraph(doc, "ARALIK 2026", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "ANKARA", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=0)

    # --- İÇ KAPAK ---
    doc.add_page_break()
    add_styled_paragraph(doc, "T.C.", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "GAZİ ÜNİVERSİTESİ", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "FEN BİLİMLERİ ENSTİTÜSÜ", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=48)

    add_styled_paragraph(
        doc,
        "MAMDANİ BULANIK MANTIK SİSTEMİ İLE\nŞARAP KALİTESİ DEĞERLENDİRMESİ",
        size=15, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=48
    )

    add_styled_paragraph(doc, "Hazırlayan:", size=12, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "[ÖĞRENCİ ADI SOYADI]", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=24)

    add_styled_paragraph(doc, "Danışman:", size=12, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "[UNVAN AD SOYAD]", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=48)

    add_styled_paragraph(doc, "BİLGİSAYAR MÜHENDİSLİĞİ ANABİLİM DALI", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=60)
    add_styled_paragraph(doc, "ARALIK 2026", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=2)
    add_styled_paragraph(doc, "ANKARA", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=0)

    # --- ETİK BEYAN ---
    doc.add_page_break()
    add_styled_paragraph(doc, "ETİK BEYAN", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.5, space_after=24)
    add_styled_paragraph(
        doc,
        "Gazi Üniversitesi Fen Bilimleri Enstitüsü Tez Yazım Kurallarına uygun olarak hazırladığım "
        "“Mamdani Bulanık Mantık Sistemi ile Şarap Kalitesi Değerlendirmesi” başlıklı bu proje/tez "
        "çalışmasında; tez/rapor içinde sunduğum verileri, bilgileri ve dokümanları akademik ve etik "
        "kurallar çerçevesinde elde ettiğimi, tüm bilgi, belge, değerlendirme ve sonuçları bilimsel "
        "etik ve ahlak kurallarına uygun olarak sunduğumu, çalışmada yararlandığım eserlerin tümüne "
        "uygun atıfta bulunarak kaynak gösterdiğimi, kullanılan verilerde herhangi bir değişiklik "
        "yapmadığımı, bu çalışmanın özgün olduğunu bildirir, aksi bir durumda aleyhime doğabilecek "
        "tüm hak kayıplarını kabullendiğimi beyan ederim.",
        size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.5, space_after=48
    )
    add_styled_paragraph(doc, "[ÖĞRENCİ ADI SOYADI]", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=4)
    add_styled_paragraph(doc, "İmza: ........................", size=12, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=4)
    add_styled_paragraph(doc, "Tarih: .../12/2026", size=12, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=0)

    # =========================================================================
    # SECTION 2: FRONT MATTER (Lowercase Roman Page Numbers: iv, v, vi...)
    # =========================================================================
    sec1 = doc.add_section()
    apply_gazi_margins(sec1)
    sec1.footer.is_linked_to_previous = False
    set_section_page_num_fmt(sec1, fmt="lowerRoman", start=4)
    add_page_number_field(sec1.footer.paragraphs[0], font_size=11)

    # --- ÖZET ---
    add_styled_paragraph(doc, "MAMDANİ BULANIK MANTIK SİSTEMİ İLE ŞARAP KALİTESİ DEĞERLENDİRMESİ", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_after=4)
    add_styled_paragraph(doc, "(Proje Raporu)", size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_after=10)
    add_styled_paragraph(doc, "ÖZET", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_after=10)
    add_styled_paragraph(
        doc,
        "Şarap kalitesinin değerlendirilmesi geleneksel olarak insan tadımcılar tarafından gerçekleştirilen "
        "duyusal analizlere dayanmaktadır; ancak bu süreç öznel, zaman alıcı ve maliyetlidir. Öte yandan "
        "şarabın fizikokimyasal ölçümleri nesnel ve hızlı biçimde elde edilebilmesine karşın, kimyasal "
        "parametreler ile duyusal kalite algısı arasındaki ilişki doğrusal olmayan ve belirsizlik içeren "
        "bir yapı sergilemektedir. Bu çalışmada, şarap kalitesinin açıklanabilir ve insan mantığına yakın "
        "bir karar destek mekanizmasıyla tahmin edilmesi amacıyla Mamdani tipi bir Bulanık Mantık Çıkarım "
        "Sistemi (BMÇS) tasarlanmış ve UCI Makine Öğrenmesi Deposu'nda yer alan Portekiz Vinho Verde "
        "Şarap Kalitesi Veri Seti (1.599 kırmızı ve 4.898 beyaz olmak üzere toplam 6.497 örnek) üzerinde "
        "deneysel olarak doğrulanmıştır.",
        size=11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.0, space_after=8
    )
    add_styled_paragraph(
        doc,
        f"Önerilen modelde kalite üzerinde en belirleyici dört fizikokimyasal özellik — alkol oranı (% hacim), "
        f"uçucu asitlik (g/dm³), pH değeri ve yoğunluk (g/cm³) — üçer dilsel kümeye (Düşük, Orta, Yüksek) "
        f"ayrılmış; çıktı değişkeni olan şarap kalitesi ise 0–10 ölçeğinde dört bulanık küme (Düşük, Orta, "
        f"İyi, Çok İyi) ile modellenmiştir. Önolojik uzman bilgisi ve veri dağılımına dayalı 30 adet EĞER–İSE "
        f"(IF–THEN) kuralı oluşturulmuş, Mamdani MIN–MAX çıkarımı ve Ağırlık Merkezi (Centroid) durulaştırma "
        f"yöntemiyle keskin sayısal puanlar üretilmiştir. Birleşik 6.497 örnek üzerinde sistem %100 kural "
        f"kapsamasıyla {fmt_tr(comb['mae'], 3)} Ortalama Mutlak Hata (MAE), {fmt_tr(comb['rmse'], 3)} RMSE, "
        f"r = {fmt_tr(comb['pearson_r'], 3)} Pearson korelasyonu, ±0,5 toleransında %{fmt_tr(comb['tol_05_pct'], 2)} "
        f"ve ±1,0 toleransında %{fmt_tr(comb['tol_10_pct'], 2)} doğruluk elde etmiştir. Ayrıca sistemin "
        f"şeffaf biçimde test edilebilmesi için etkileşimli bir web tabanlı demo geliştirilmiştir.",
        size=11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.0, space_after=10
    )
    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.line_spacing = 1.0
    r1 = p_kw.add_run("Anahtar Kelimeler: ")
    r1.font.name = "Times New Roman"; r1.font.size = Pt(11.5); r1.bold = True
    r2 = p_kw.add_run("Bulanık mantık, Mamdani çıkarım sistemi, şarap kalitesi değerlendirmesi, durulaştırma, UCI Wine Quality.")
    r2.font.name = "Times New Roman"; r2.font.size = Pt(11.5)

    # --- ABSTRACT ---
    doc.add_page_break()
    add_styled_paragraph(doc, "WINE QUALITY EVALUATION USING A MAMDANI FUZZY LOGIC SYSTEM", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_after=4)
    add_styled_paragraph(doc, "(Project Report)", size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_after=10)
    add_styled_paragraph(doc, "ABSTRACT", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_after=10)
    add_styled_paragraph(
        doc,
        "Wine quality assessment traditionally relies on sensory evaluations conducted by human experts, "
        "which is inherently subjective, time-consuming, and costly. Although physicochemical laboratory "
        "tests provide fast and objective measurements, mapping chemical concentrations to human quality "
        "perception involves non-linear interactions and linguistic uncertainty. In this study, an "
        "interpretable Mamdani Fuzzy Inference System (FIS) is designed to evaluate wine quality and "
        "validated empirically on the UCI Machine Learning Repository Portuguese Vinho Verde Wine Quality "
        "Dataset comprising 6,497 samples (1,599 red and 4,898 white wines).",
        size=11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.0, space_after=8
    )
    add_styled_paragraph(
        doc,
        f"Four key physicochemical inputs—alcohol content (% vol.), volatile acidity (g/dm³), pH, and "
        f"density (g/cm³)—are fuzzified into three linguistic sets (Low, Medium, High) using trapezoidal "
        f"and triangular membership functions, while the output wine quality (0–10 scale) is represented by "
        f"four fuzzy sets (Low, Medium, Good, Very Good). A transparent rule base of 30 domain-grounded "
        f"IF–THEN rules is evaluated using Mamdani MIN–MAX inference and Center of Gravity (Centroid) "
        f"defuzzification. Across all 6,497 samples, the system achieves 100% rule coverage, an MAE of "
        f"{comb['mae']:.3f}, RMSE of {comb['rmse']:.3f}, Pearson correlation r = {comb['pearson_r']:.3f}, "
        f"and tolerance accuracies of {comb['tol_05_pct']:.2f}% (T = 0.5) and {comb['tol_10_pct']:.2f}% "
        f"(T = 1.0). An interactive web-based demonstration has also been built to visualize fuzzification, "
        f"rule activation, and defuzzification in real time.",
        size=11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.0, space_after=10
    )
    p_kwe = doc.add_paragraph()
    p_kwe.paragraph_format.line_spacing = 1.0
    r1 = p_kwe.add_run("Keywords: ")
    r1.font.name = "Times New Roman"; r1.font.size = Pt(11.5); r1.bold = True
    r2 = p_kwe.add_run("Fuzzy logic, Mamdani inference system, wine quality evaluation, centroid defuzzification, UCI Wine Quality.")
    r2.font.name = "Times New Roman"; r2.font.size = Pt(11.5)

    # --- İÇİNDEKİLER ---
    add_h1(doc, "İÇİNDEKİLER", new_page=True, centered=True)
    toc_rows = [
        ("ÖZET", "iv"),
        ("ABSTRACT", "v"),
        ("İÇİNDEKİLER", "vi"),
        ("ÇİZELGELERİN LİSTESİ", "vii"),
        ("ŞEKİLLERİN LİSTESİ", "viii"),
        ("SİMGELER VE KISALTMALAR", "ix"),
        ("1. GİRİŞ", "1"),
        ("   1.1. Problemin Tanımı ve Motivasyon", "1"),
        ("   1.2. Çalışmanın Amacı ve Kapsamı", "2"),
        ("2. KURAMSAL ÇERÇEVE VE LİTERATÜR TARAMASI", "3"),
        ("   2.1. Bulanık Kümeler ve Üyelik Fonksiyonları", "3"),
        ("   2.2. Mamdani Bulanık Çıkarım Mimarisi", "4"),
        ("   2.3. Şarap Kalitesi Tahmininde Literatür Özeti", "6"),
        ("3. MATERYAL VE YÖNTEM", "7"),
        ("   3.1. UCI Şarap Kalitesi Veri Setinin Analizi", "7"),
        ("   3.2. Dilsel Değişkenler ve Üyelik Fonksiyonlarının Tasarımı", "9"),
        ("   3.3. IF–THEN Kural Tabanının Oluşturulması", "11"),
        ("   3.4. Çıkarım ve Ağırlık Merkezi Durulaştırma Süreci", "12"),
        ("4. DENEYSEL BULGULAR VE TARTIŞMA", "14"),
        ("   4.1. Veri Seti Performans Değerlendirmesi", "14"),
        ("   4.2. Karar Yüzeyi ve Duyarlılık Analizi", "16"),
        ("   4.3. Örnek Senaryo Testleri ve Etkileşimli Demo", "17"),
        ("   4.4. Literatür ile Karşılaştırma ve Açıklanabilirlik", "18"),
        ("5. SONUÇ VE ÖNERİLER", "19"),
        ("KAYNAKLAR", "20"),
        ("EKLER", "21"),
    ]
    add_academic_table(doc, ["Bölüm Başlığı", "Sayfa"], toc_rows, font_size=11, col_widths=[12.5, 2.0], align_cols=["l", "c"])

    # --- ÇİZELGELERİN LİSTESİ ---
    add_h1(doc, "ÇİZELGELERİN LİSTESİ", new_page=True, centered=True)
    lot_rows = [
        ("Çizelge 3.1.", "UCI Şarap Kalitesi Veri Seti (n = 6.497) Temel İstatistikleri ve Korelasyonları"),
        ("Çizelge 3.2.", "Girdi ve Çıktı Dilsel Değişkenleri ile Üyelik Fonksiyonu Parametreleri"),
        ("Çizelge 3.3.", "Örnek Mamdani IF–THEN Kural Tabanı Özeti (Seçili Çekirdek Kurallar)"),
        ("Çizelge 4.1.", "Mamdani BMÇS'nin Kırmızı, Beyaz ve Birleşik Veri Setlerindeki Performans Metrikleri"),
        ("Çizelge 4.2.", "Gerçek Kalite Puanlarına Göre Mamdani Tahmin Ortalamaları (Birleşik Veri Seti)"),
        ("Çizelge 4.3.", "Dört Örnek Şarap Senaryosunun Mamdani Çıkarım ve Durulaştırma Sonuçları"),
        ("Çizelge EK-1.", "Sistemde Kullanılan 30 Adet Mamdani IF–THEN Kuralının Tam Listesi"),
    ]
    add_academic_table(doc, ["Çizelge", "Açıklama"], lot_rows, font_size=10.5, col_widths=[3.0, 11.5], align_cols=["l", "l"])

    # --- ŞEKİLLERİN LİSTESİ ---
    add_h1(doc, "ŞEKİLLERİN LİSTESİ", new_page=True, centered=True)
    lof_rows = [
        ("Şekil 3.1.", "Dört Girdi Değişkeni İçin Tasarlanan Üyelik Fonksiyonları"),
        ("Şekil 3.2.", "Çıktı Değişkeni (Şarap Kalite Puanı, 0–10) Üyelik Fonksiyonları"),
        ("Şekil 3.3.", "Örnek Bir Şarap İçin Mamdani Birleştirme ve Ağırlık Merkezi (COG) Durulaştırması"),
        ("Şekil 4.1.", "Alkol Oranı ve Uçucu Asitliğe Göre Mamdani Karar Yüzeyi"),
        ("Şekil 4.2.", "Gerçek Kalite Puanına Göre Mamdani Tahmini ve Mutlak Hata Dağılımı"),
    ]
    add_academic_table(doc, ["Şekil", "Açıklama"], lof_rows, font_size=10.5, col_widths=[2.8, 11.7], align_cols=["l", "l"])

    # --- SİMGELER VE KISALTMALAR ---
    add_h1(doc, "SİMGELER VE KISALTMALAR", new_page=True, centered=True)
    sym_rows = [
        ("BMÇS", "Bulanık Mantık Çıkarım Sistemi (Fuzzy Inference System – FIS)"),
        ("COG", "Ağırlık Merkezi Durulaştırma Yöntemi (Center of Gravity / Centroid)"),
        ("MAE", "Ortalama Mutlak Hata (Mean Absolute Error)"),
        ("RMSE", "Kök Ortalama Kare Hata (Root Mean Squared Error)"),
        ("UA", "Uçucu Asitlik (Volatile Acidity, g/dm³ asetik asit)"),
        ("UCI", "Kaliforniya Üniversitesi Irvine Makine Öğrenmesi Veri Deposu"),
        ("ÜF", "Üyelik Fonksiyonu (Membership Function)"),
        ("μ(x)", "x girdisinin ilgili bulanık kümeye üyelik derecesi, μ(x) ∈ [0, 1]"),
        ("T", "Tolerans eşiği (|ŷ − y| ≤ T koşulunu sağlayan tahmin oranı)"),
    ]
    add_academic_table(doc, ["Simge / Kısaltma", "Açıklama"], sym_rows, font_size=10.5, col_widths=[3.5, 11.0], align_cols=["l", "l"])

    # =========================================================================
    # SECTION 3: MAIN BODY (Arabic Page Numbers: 1, 2, 3...)
    # =========================================================================
    sec2 = doc.add_section()
    apply_gazi_margins(sec2)
    sec2.footer.is_linked_to_previous = False
    set_section_page_num_fmt(sec2, fmt="decimal", start=1)
    add_page_number_field(sec2.footer.paragraphs[0], font_size=11)

    # =========================================================================
    # BÖLÜM 1: GİRİŞ
    # =========================================================================
    add_h1(doc, "1. GİRİŞ", new_page=False)

    add_h2(doc, "1.1. PROBLEMIN TANIMI VE MOTİVASYON")
    add_styled_paragraph(
        doc,
        "Gıda ve içecek endüstrisinde kalite kontrol süreçleri, ürün güvenilirliği, tüketici memnuniyeti ve "
        "sertifikasyon standartları açısından kritik öneme sahiptir. Şarap endüstrisinde kalite değerlendirmesi "
        "geleneksel olarak uzman tadımcılar (sommelier) tarafından gerçekleştirilen duyusal analizlere "
        "dayanmaktadır. Ancak insan duyularına dayalı bu yaklaşım yüksek maliyetli, zaman alıcı ve değerlendiriciler "
        "arasında değişkenlik gösterebilen öznel bir süreçtir [1]. Buna karşın modern enoloji laboratuvarlarında "
        "şarabın alkol oranı, uçucu asitlik, pH değeri ve yoğunluk gibi fizikokimyasal özellikleri düşük "
        "maliyetle, tekrarlanabilir ve nesnel biçimde ölçülebilmektedir."
    )
    add_styled_paragraph(
        doc,
        "Kimyasal ölçüm değerleri ile insanın 'düşük', 'orta', 'iyi' veya 'çok iyi' biçimindeki dilsel kalite "
        "algısı arasında keskin eşiklerle tanımlanamayan, doğrusal olmayan ve belirsizlik içeren bir ilişki "
        "bulunmaktadır. Klasik ikili (Boolean) mantık sistemlerinde örneğin %11,4 alkol oranına sahip bir şarap "
        "ile %11,6 alkol oranına sahip bir şarap yapay bir eşik yüzünden tamamen farklı sınıflara düşebilmektedir. "
        "Kara kutu yapay sinir ağları veya topluluk (ensemble) modelleri yüksek tahmin doğruluğu sunabilse de, "
        "kalite uzmanlarına ve üreticilere kararın nedenini açıklayabilecek şeffaf dilsel kurallar üretememektedir. "
        "Zadeh (1965) tarafından ortaya konulan bulanık mantık teorisi [2] ve Mamdani (1975) tarafından geliştirilen "
        "çıkarım mekanizması [3], tam da bu tür dilsel belirsizlikleri şeffaf EĞER–İSE (IF–THEN) kurallarıyla "
        "modellemek için ideal bir matematiksel çerçeve sunmaktadır."
    )

    add_h2(doc, "1.2. ÇALIŞMANIN AMACI VE KAPSAMI")
    add_styled_paragraph(
        doc,
        "Bu çalışmanın temel amacı, UCI Makine Öğrenmesi Deposu'nda kamuya açık olarak sunulan Portekiz "
        "Vinho Verde Şarap Kalitesi Veri Seti (Wine Quality Dataset) [1] kullanılarak, şarapların temel "
        "fizikokimyasal özelliklerinden sayısal kalite puanı ve dilsel kalite sınıfı üreten açıklanabilir "
        "bir Mamdani Bulanık Mantık Çıkarım Sistemi geliştirmek ve doğrulamaktır. Çalışma kapsamında:"
    )
    bullets = [
        "UCI Şarap Kalitesi veri setindeki 1.599 kırmızı ve 4.898 beyaz şarap örneği (toplam 6.497 örnek) istatistiksel olarak incelenerek kalite üzerinde en etkin dört parametre (alkol oranı, uçucu asitlik, pH ve yoğunluk) belirlenmiştir.",
        "Girdi değişkenleri üçer dilsel kümeye (Düşük, Orta, Yüksek), çıktı değişkeni ise dört dilsel kalite kümesine (Düşük, Orta, İyi, Çok İyi) ayrılarak yamuk ve üçgen üyelik fonksiyonları tasarlanmıştır.",
        "Önolojik alan bilgisi ve veri dağılımına dayalı 30 adet Mamdani IF–THEN kuralı oluşturulmuş, MIN–MAX çıkarımı ve Ağırlık Merkezi (Centroid) durulaştırma yöntemi Python ortamında sıfırdan uygulanmıştır.",
        "Sistemin performansı MAE, RMSE, Pearson korelasyonu, ±0,5 ve ±1,0 tolerans doğrulukları ile 6.497 örnek üzerinde doğrulanmış; ayrıca canlı parametre testi yapılabilen etkileşimli bir web demosu geliştirilmiştir.",
    ]
    for b in bullets:
        add_styled_paragraph(doc, f"• {b}", size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.5, space_after=4)

    # =========================================================================
    # BÖLÜM 2: KURAMSAL ÇERÇEVE VE LİTERATÜR TARAMASI
    # =========================================================================
    add_h1(doc, "2. KURAMSAL ÇERÇEVE VE LİTERATÜR TARAMASI", new_page=True)

    add_h2(doc, "2.1. BULANIK KÜMELER VE ÜYELİK FONKSİYONLARI")
    add_styled_paragraph(
        doc,
        "Klasik küme teorisinde bir x elemanı A kümesine ya tam olarak aittir (1) ya da hiç ait değildir (0). "
        "Zadeh (1965) tarafından tanımlanan bulanık küme kavramında ise her eleman, [0, 1] kapalı aralığında "
        "değer alan bir üyelik fonksiyonu μA(x) aracılığıyla kısmi üyelik derecesine sahip olur [2]. Bu "
        "sayede 'yüksek alkol' veya 'düşük uçucu asitlik' gibi günlük dildeki kavramlar matematiksel olarak "
        "ifade edilebilir. Mühendislik uygulamalarında hesaplama verimliliği ve kolay yorumlanabilirlik "
        "nedeniyle en yaygın kullanılan üyelik fonksiyonları üçgen (triangular) ve yamuk (trapezoidal) "
        "fonksiyonlardır [4]."
    )
    add_styled_paragraph(
        doc,
        "Üçgen üyelik fonksiyonu (a, b, c) parametreleriyle tanımlanır ve x = b tepe noktasında 1 değerini "
        "alırken a ve c sınırlarında doğrusal olarak 0'a iner: μ_üçgen(x; a, b, c) = max(min((x − a)/(b − a), "
        "(c − x)/(c − b)), 0). Yamuk üyelik fonksiyonu ise (a, b, c, d) parametreleriyle [b, c] aralığında "
        "tam üyelik (1) düzlüğü oluşturur: μ_yamuk(x; a, b, c, d) = max(min((x − a)/(b − a), 1, (d − x)/(d − c)), 0). "
        "Evrenin alt ve üst uç bölgelerinde omuzlu yamuk fonksiyonlar, orta bölgelerde ise üçgen fonksiyonlar "
        "kullanılması kesintisiz ve yumuşak geçişler sağlar."
    )

    add_h2(doc, "2.2. MAMDANİ BULANIK ÇIKARIM MİMARİSİ")
    add_styled_paragraph(
        doc,
        "Mamdani ve Assilian (1975) tarafından buhar makinesi kontrolü için geliştirilen Mamdani Bulanık "
        "Çıkarım Sistemi, hem öncül (IF) hem de sonuç (THEN) kısımlarında bulanık kümeler kullanması "
        "nedeniyle insan uzman bilgisinin doğrudan aktarılabildiği en sezgisel çıkarım mimarisidir [3, 5]. "
        "Bir Mamdani sistemi dört ardışık aşamadan oluşur:"
    )
    stages = [
        "1. Bulanıklaştırma (Fuzzification): Ölçülen keskin sayısal girdiler (ör. alkol = %11,8), tanımlı üyelik fonksiyonlarına yerleştirilerek her bir dilsel küme için [0, 1] aralığında üyelik derecelerine dönüştürülür.",
        "2. Kural Değerlendirme ve Çıkarım (Rule Evaluation & Implication): Her IF–THEN kuralındaki VE (AND) bağlacı Mamdani MIN operatörüyle hesaplanarak kuralın tetiklenme gücü (α_i) bulunur. Ardından ilgili çıktı üyelik fonksiyonu bu α_i yüksekliğinden kesilir (clipping): μ'_i(y) = min(α_i, μ_Bi(y)).",
        "3. Birleştirme (Aggregation): Tetiklenen tüm kurallardan elde edilen kesilmiş çıktı bulanık kümeleri MAX operatörüyle tek bir bileşik bulanık çıktı kümesi altında birleştirilir: μ_birleşik(y) = max_i μ'_i(y).",
        "4. Durulaştırma (Defuzzification): Bileşik bulanık kümeden tek bir keskin sayısal sonuç (kalite puanı y*) elde edilir. Bu çalışmada en kararlı ve yaygın yöntem olan Ağırlık Merkezi (Centroid / COG) yöntemi kullanılmıştır: y* = [∫ y · μ_birleşik(y) dy] / [∫ μ_birleşik(y) dy].",
    ]
    for st in stages:
        add_styled_paragraph(doc, st, size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.5, space_after=4)

    add_h2(doc, "2.3. ŞARAP KALİTESİ TAHMİNİNDE LİTERATÜR ÖZETİ")
    add_styled_paragraph(
        doc,
        "UCI Şarap Kalitesi veri setini literatüre kazandıran Cortez vd. (2009), Destek Vektör Makineleri "
        "(SVM), Yapay Sinir Ağları (YSA) ve Çoklu Doğrusal Regresyon (MR) modellerini karşılaştırmıştır [1]. "
        "Çalışmada 11 fizikokimyasal girdinin tamamını kullanan SVM modelinin kırmızı şarapta ±0,5 toleransında "
        "%62,4, ±1,0 toleransında %89,0; beyaz şarapta ise ±0,5 toleransında %64,6, ±1,0 toleransında %86,8 "
        "doğruluk elde ettiği ve alkol ile uçucu asitliğin en belirleyici öznitelikler olduğu gösterilmiştir. "
        "Er ve Atasoy (2016), Rastgele Orman (Random Forest), k-NN ve SVM algoritmalarını PCA ile birlikte "
        "incelemiş ve Rastgele Orman modelinin sınıflandırmada öne çıktığını raporlamıştır [6]."
    )
    add_styled_paragraph(
        doc,
        "Bulanık mantık tabanlı yaklaşımlarda ise Özalp ve Askerzade (2018), ANFIS (Uyarlamalı Ağ Tabanlı "
        "Bulanık Çıkarım Sistemi) ile şarap kalitesini modelleyerek bulanık yaklaşımların gıda kalite "
        "kontrolünde başarılı biçimde uygulanabileceğini ortaya koymuştur [7]. Ancak ANFIS ve siyah-kutu "
        "makine öğrenmesi yöntemlerinin aksine, saf Mamdani bulanık mantık sistemleri eğitim verisine aşırı "
        "uyum (overfitting) riski taşımadan doğrudan insan tarafından okunabilir kurallar sunar ve şarap "
        "üreticilerine hangi kimyasal parametrenin kaliteyi nasıl etkilediğini anlık olarak açıklayabilir."
    )

    # =========================================================================
    # BÖLÜM 3: MATERYAL VE YÖNTEM
    # =========================================================================
    add_h1(doc, "3. MATERYAL VE YÖNTEM", new_page=True)

    add_h2(doc, "3.1. UCI ŞARAP KALİTESİ VERİ SETİNİN ANALİZİ")
    add_styled_paragraph(
        doc,
        "Çalışmada kullanılan veri seti, Portekiz'in kuzey bölgesine özgü 'Vinho Verde' şaraplarına ait "
        "1.599 kırmızı ve 4.898 beyaz şarap olmak üzere toplam 6.497 örnekten oluşmaktadır [1]. Veri setinde "
        "11 adet fizikokimyasal girdi (sabit asitlik, uçucu asitlik, sitrik asit, kalıntı şeker, klorür, "
        "serbest kükürt dioksit, toplam kükürt dioksit, yoğunluk, pH, sülfat, alkol) ve en az üç şarap "
        "uzmanının medyan duyusal değerlendirmesine dayanan 0–10 arası tamsayı kalite puanı yer almaktadır "
        "(gözlenen aralık 3–9, eksik veri bulunmamaktadır)."
    )
    add_styled_paragraph(
        doc,
        "Korelasyon analizi sonucunda birleşik veri setinde kalite puanı ile en güçlü doğrusal ilişkiye "
        "sahip fizikokimyasal değişkenlerin alkol oranı (r = +0,4443), yoğunluk (r = −0,3059) ve uçucu "
        "asitlik (r = −0,2657; kırmızı şarapta r = −0,3906) olduğu görülmüştür. pH değeri ise doğrusal "
        "korelasyonu düşük görünmekle birlikte (r = +0,0195), önolojide şarabın mikrobiyolojik kararlılığını "
        "ve tat dengesini belirleyen doğrusal olmayan kritik bir parametredir (ideal aralık 3,10–3,35). "
        "Seçilen dört girdi değişkeni ile hedef değişkenin temel istatistikleri Çizelge 3.1'de sunulmuştur."
    )

    add_table_caption(doc, "Çizelge 3.1.", "UCI Şarap Kalitesi Veri Seti (n = 6.497) Temel İstatistikleri ve Korelasyonları")
    tr_names = {
        "alcohol": "Alkol Oranı (% hacim)",
        "volatile acidity": "Uçucu Asitlik (g/dm³)",
        "pH": "pH Değeri",
        "density": "Yoğunluk (g/cm³)",
        "quality": "Kalite Puanı (Çıktı)",
    }
    t31_rows = []
    for k in ["alcohol", "volatile acidity", "pH", "density", "quality"]:
        s = ds_stats[k]
        dec = 4 if k == "density" else 2
        t31_rows.append([
            tr_names[k],
            fmt_tr(s["min"], dec),
            fmt_tr(s["q25"], dec),
            fmt_tr(s["median"], dec),
            fmt_tr(s["mean"], dec),
            fmt_tr(s["q75"], dec),
            fmt_tr(s["max"], dec),
            fmt_tr(s["corr_quality"], 4),
        ])
    add_academic_table(
        doc,
        ["Değişken", "Min", "Q25", "Medyan", "Ort.", "Q75", "Maks", "r (Kalite)"],
        t31_rows, font_size=9.5,
        col_widths=[4.0, 1.35, 1.35, 1.45, 1.35, 1.35, 1.45, 1.8],
        align_cols=["l", "c", "c", "c", "c", "c", "c", "c"]
    )

    add_h2(doc, "3.2. DİLSEL DEĞİŞKENLER VE ÜYELİK FONKSİYONLARININ TASARIMI")
    add_styled_paragraph(
        doc,
        "Mamdani bulanık mantık modelinde her girdi değişkeninin söylem evreni (universe of discourse) ve "
        "üyelik fonksiyonu sınırları, hem UCI veri setinin çeyreklik (Q25, Medyan, Q75) dağılımı hem de "
        "önolojik kalite eşikleri dikkate alınarak belirlenmiştir. Düşük ve Yüksek uç kümeler için yamuk "
        "(trapmf), orta kümeler için üçgen (trimf) fonksiyonlar seçilmiş; komşu kümelerin yaklaşık %25–%40 "
        "oranında örtüşmesi sağlanarak karar yüzeyinde keskin sıçramaların önüne geçilmiştir. Çıktı değişkeni "
        "olan Şarap Kalite Puanı [0, 10] aralığında dört dilsel kümeye (Düşük, Orta, İyi, Çok İyi) bölünmüştür. "
        "Tüm parametreler Çizelge 3.2'de, görsel temsilleri ise Şekil 3.1 ve Şekil 3.2'de verilmiştir."
    )

    add_table_caption(doc, "Çizelge 3.2.", "Girdi ve Çıktı Dilsel Değişkenleri ile Üyelik Fonksiyonu Parametreleri")
    t32_rows = []
    for var_key, spec in INPUT_SPECS.items():
        dec = 4 if var_key == "density" else 2
        for skey, (mtype, params, tr_lbl) in spec["sets"].items():
            p_str = "(" + "; ".join(fmt_tr(p, dec) for p in params) + ")"
            t32_rows.append([spec["label_tr"], "Girdi", tr_lbl, "Yamuk" if mtype == "trap" else "Üçgen", p_str])
    for skey, (mtype, params, tr_lbl) in OUTPUT_SPEC["sets"].items():
        p_str = "(" + "; ".join(fmt_tr(p, 1) for p in params) + ")"
        t32_rows.append([OUTPUT_SPEC["label_tr"], "Çıktı", tr_lbl, "Yamuk" if mtype == "trap" else "Üçgen", p_str])

    add_academic_table(
        doc,
        ["Değişken", "Rol", "Dilsel Küme", "Fonksiyon", "Parametreler (a; b; c [; d])"],
        t32_rows, font_size=9.5,
        col_widths=[3.6, 1.5, 2.0, 1.8, 5.6],
        align_cols=["l", "c", "c", "c", "c"]
    )

    add_figure(
        doc,
        os.path.join(fig_dir, "fig1_girdi_uyelik_fonksiyonlari.png"),
        "Şekil 3.1.",
        "Dört Girdi Değişkeni (Alkol, Uçucu Asitlik, pH, Yoğunluk) İçin Tasarlanan Üyelik Fonksiyonları",
        width_cm=14.2
    )

    add_figure(
        doc,
        os.path.join(fig_dir, "fig2_cikti_uyelik_fonksiyonlari.png"),
        "Şekil 3.2.",
        "Çıktı Değişkeni (Şarap Kalite Puanı, 0–10) Üyelik Fonksiyonları",
        width_cm=13.8
    )

    add_h2(doc, "3.3. IF–THEN KURAL TABANININ OLUŞTURULMASI")
    add_styled_paragraph(
        doc,
        "Kural tabanı, girdi uzayında hiçbir boş bölge (dead zone) bırakmayacak biçimde iki katmanlı olarak "
        "tasarlanmıştır: İlk 27 kural, en yüksek korelasyonlu üç değişkenin (Alkol × Uçucu Asitlik × Yoğunluk) "
        "tüm 3³ = 27 kombinasyonunu eksiksiz biçimde kapsayarak %100 veri kapsaması garanti etmektedir. "
        "Buna ek olarak pH değerinin şarap dengesi ve mikrobiyolojik kararlılık üzerindeki düzenleyici etkisini "
        "yansıtan 3 uzman kuralı (K28–K30) sisteme dahil edilerek toplam 30 adet şeffaf EĞER–İSE kuralı elde "
        "edilmiştir. Temel kural mantığını özetleyen seçili kurallar Çizelge 3.3'te, tüm 30 kuralın listesi "
        "ise EK-1'de sunulmuştur."
    )

    add_table_caption(doc, "Çizelge 3.3.", "Örnek Mamdani IF–THEN Kural Tabanı Özeti (Seçili Çekirdek Kurallar)")
    term_map = {"dusuk": "Düşük", "orta": "Orta", "yuksek": "Yüksek", "iyi": "İyi", "cok_iyi": "Çok İyi"}
    sample_rids = {"K01", "K04", "K09", "K10", "K14", "K18", "K23", "K27", "K28", "K30"}
    t33_rows = []
    for rid, conds, cons, rat in RULES:
        if rid in sample_rids:
            parts = []
            if "alcohol" in conds: parts.append(f"Alkol={term_map[conds['alcohol']]}")
            if "volatile_acidity" in conds: parts.append(f"UA={term_map[conds['volatile_acidity']]}")
            if "density" in conds: parts.append(f"Yoğ.={term_map[conds['density']]}")
            if "pH" in conds: parts.append(f"pH={term_map[conds['pH']]}")
            t33_rows.append([rid, " VE ".join(parts), term_map[cons]])
    add_academic_table(
        doc,
        ["Kural", "Öncül Koşul (EĞER ...)", "Sonuç (Kalite)"],
        t33_rows, font_size=9.5,
        col_widths=[1.5, 10.2, 2.8],
        align_cols=["c", "l", "c"]
    )

    add_h2(doc, "3.4. ÇIKARIM VE AĞIRLIK MERKEZİ DURULAŞTIRMA SÜRECİ")
    add_styled_paragraph(
        doc,
        "Sistemde Mamdani çıkarımı uygulanırken öncül koşullardaki VE (AND) bağlaçları için MIN T-normu, "
        "kural sonucu kesme (implication) için MIN operatörü ve tetiklenen kuralların birleştirilmesi "
        "(aggregation) için MAX S-normu kullanılmıştır. Elde edilen bileşik bulanık çıktı eğrisi, [0, 10] "
        "aralığında 401 ayrık nokta (Δy = 0,025) üzerinde yamuksal sayısal integrasyon kullanılarak Ağırlık "
        "Merkezi (Centroid / COG) yöntemiyle durulaştırılmıştır. Şekil 3.3, örnek bir şarap (Alkol = %10,9; "
        "Uçucu Asitlik = 0,25 g/dm³; pH = 3,18; Yoğunluk = 0,9924 g/cm³) için birleştirilmiş bulanık alanı "
        "ve elde edilen ağırlık merkezini (y* = 6,80; İyi) göstermektedir."
    )

    add_figure(
        doc,
        os.path.join(fig_dir, "fig3_mamdani_durulastirma_ornegi.png"),
        "Şekil 3.3.",
        "Örnek Bir Şarap İçin Mamdani Birleştirme (MAX) ve Ağırlık Merkezi (COG) Durulaştırma Süreci",
        width_cm=13.8
    )

    # =========================================================================
    # BÖLÜM 4: DENEYSEL BULGULAR VE TARTIŞMA
    # =========================================================================
    add_h1(doc, "4. DENEYSEL BULGULAR VE TARTIŞMA", new_page=True)

    add_h2(doc, "4.1. VERİ SETİ PERFORMANS DEĞERLENDİRMESİ")
    add_styled_paragraph(
        doc,
        "Geliştirilen Mamdani Bulanık Mantık Çıkarım Sistemi, herhangi bir denetimli makine öğrenmesi eğitimi "
        "uygulanmaksızın doğrudan uzman kuralları ve üyelik fonksiyonlarıyla UCI Şarap Kalitesi veri setindeki "
        "tüm kırmızı (n = 1.599), beyaz (n = 4.898) ve birleşik (n = 6.497) örnekler üzerinde test edilmiştir. "
        "Cortez vd. (2009) çalışmasıyla uyumlu olarak [1] Ortalama Mutlak Hata (MAE), Kök Ortalama Kare Hata "
        "(RMSE), Pearson korelasyon katsayısı (r) ve ±0,5 ile ±1,0 puan tolerans doğrulukları (T = 0,5 ve T = 1,0) "
        "hesaplanarak Çizelge 4.1'de sunulmuştur."
    )

    add_table_caption(doc, "Çizelge 4.1.", "Mamdani BMÇS'nin Kırmızı, Beyaz ve Birleşik Veri Setlerindeki Performans Metrikleri")
    t41_rows = []
    for lbl, m in [("Kırmızı Şarap", red), ("Beyaz Şarap", white), ("Birleşik Veri Seti", comb)]:
        t41_rows.append([
            lbl,
            f"{m['n']:,}".replace(",", "."),
            f"%{fmt_tr(m['rule_coverage_pct'], 0)}",
            fmt_tr(m["mae"], 3),
            fmt_tr(m["rmse"], 3),
            fmt_tr(m["pearson_r"], 3),
            f"%{fmt_tr(m['tol_05_pct'], 2)}",
            f"%{fmt_tr(m['tol_10_pct'], 2)}",
            f"%{fmt_tr(m['class_4_acc_pct'], 2)}",
        ])
    add_academic_table(
        doc,
        ["Alt Küme", "n", "Kapsama", "MAE", "RMSE", "Pearson r", "T ≤ 0,5", "T ≤ 1,0", "4-Sınıf Doğr."],
        t41_rows, font_size=9.0,
        col_widths=[2.8, 1.2, 1.3, 1.3, 1.3, 1.5, 1.6, 1.6, 1.9],
        align_cols=["l", "c", "c", "c", "c", "c", "c", "c", "c"]
    )

    add_styled_paragraph(
        doc,
        f"Çizelge 4.1 incelendiğinde, sistemin tüm 6.497 örnekte %100 kural kapsamasına ulaştığı, birleşik "
        f"veri setinde {fmt_tr(comb['mae'], 3)} MAE, {fmt_tr(comb['rmse'], 3)} RMSE ve r = {fmt_tr(comb['pearson_r'], 3)} "
        f"korelasyon sağladığı görülmektedir. Özellikle ±1,0 puan toleransında birleşik veri setinde "
        f"%{fmt_tr(comb['tol_10_pct'], 2)} (beyaz şarapta %{fmt_tr(white['tol_10_pct'], 2)}, kırmızı şarapta "
        f"%{fmt_tr(red['tol_10_pct'], 2)}) doğruluk elde edilmesi dikkat çekicidir. Üstelik kırmızı şarap alt "
        f"kümesinde ulaşılan r = {fmt_tr(red['pearson_r'], 3)} korelasyonu, tekil olarak en güçlü özellik olan "
        f"alkol oranının korelasyonunu (r = 0,476) geride bırakarak çok değişkenli bulanık kural etkileşiminin "
        f"anlamlı katkısını kanıtlamaktadır."
    )

    add_table_caption(doc, "Çizelge 4.2.", "Gerçek Kalite Puanlarına Göre Mamdani Tahmin Ortalamaları (Birleşik Veri Seti, n = 6.497)")
    t42_rows = []
    for q_str, info in comb["by_actual_quality"].items():
        t42_rows.append([
            f"Kalite = {q_str}",
            f"{info['count']:,}".replace(",", "."),
            fmt_tr(info["pred_mean"], 3),
            f"± {fmt_tr(info['pred_std'], 3)}",
        ])
    add_academic_table(
        doc,
        ["Gerçek Duyusal Puan (UCI)", "Örnek Sayısı", "Mamdani Tahmin Ortalaması", "Standart Sapma"],
        t42_rows, font_size=10,
        col_widths=[4.2, 2.8, 4.2, 3.3],
        align_cols=["c", "c", "c", "c"]
    )

    add_styled_paragraph(
        doc,
        "Çizelge 4.2 ve Şekil 4.2, gerçek duyusal kalite puanı 3'ten 9'a yükseldikçe Mamdani tahmin "
        "ortalamalarının da monoton biçimde arttığını göstermektedir. Sistem, insan tadımcıların yüksek "
        "kalite olarak nitelendirdiği örnekleri tutarlı biçimde daha yüksek puanlara, kusurlu düşük kaliteli "
        "örnekleri ise daha düşük puanlara yerleştirmektedir."
    )

    add_figure(
        doc,
        os.path.join(fig_dir, "fig5_performans_degerlendirme.png"),
        "Şekil 4.2.",
        "Gerçek Kalite Puanına Göre Mamdani Tahmini (Sol) ve Mutlak Hata Dağılımı (Sağ, n = 6.497)",
        width_cm=14.4
    )

    add_h2(doc, "4.2. KARAR YÜZEYİ VE DUYARLILIK ANALİZİ")
    add_styled_paragraph(
        doc,
        "Mamdani sisteminin doğrusal olmayan davranışını ve yumuşak geçiş yeteneğini incelemek amacıyla, pH = 3,22 "
        "ve yoğunluk = 0,9945 g/cm³ sabit tutularak alkol oranı ile uçucu asitlik düzleminde 2 boyutlu karar "
        "yüzeyi (kontur haritası) üretilmiştir (Şekil 4.1). Grafikten görüleceği üzere alkol oranı %11,5'in "
        "üzerine çıkarken uçucu asitlik 0,35 g/dm³ altında kaldığında kalite puanı 7,0–8,2 bandına yükselmekte; "
        "buna karşın uçucu asitlik 0,70 g/dm³ eşiğini aştığında alkol yüksek olsa dahi kalite belirgin biçimde "
        "düşmektedir. Üyelik fonksiyonlarının örtüşen yapısı sayesinde karar yüzeyinde ani basamak sıçramaları "
        "oluşmamaktadır."
    )

    add_figure(
        doc,
        os.path.join(fig_dir, "fig4_karar_yuzeyi.png"),
        "Şekil 4.1.",
        "Alkol Oranı ve Uçucu Asitliğe Göre Mamdani Karar Yüzeyi (pH = 3,22; Yoğunluk = 0,9945 g/cm³)",
        width_cm=13.8
    )

    add_h2(doc, "4.3. ÖRNEK SENARYO TESTLERİ VE ETKİLEŞİMLİ DEMO")
    add_styled_paragraph(
        doc,
        "Geliştirilen sistemin dört farklı kalite sınıfındaki davranışını somutlaştırmak amacıyla temsili dört "
        "şarap profili test edilmiş ve sonuçlar Çizelge 4.3'te özetlenmiştir. Aynı Mamdani çıkarım motoru "
        "tarayıcı tabanlı etkileşimli bir demo uygulamasına da aktarılmış; böylece kullanıcıların dört "
        "kimyasal girdiyi kaydırıcılarla anlık olarak değiştirip üyelik derecelerini, tetiklenen kuralları "
        "ve durulaştırma eğrisini canlı olarak gözlemleyebilmesi sağlanmıştır."
    )

    add_table_caption(doc, "Çizelge 4.3.", "Dört Örnek Şarap Senaryosunun Mamdani Çıkarım ve Durulaştırma Sonuçları")
    t43_rows = []
    for sc in scenarios:
        top_r = ", ".join(f"{r[0]} ({fmt_tr(r[1], 2)})" for r in sc["top_rules"][:2])
        t43_rows.append([
            sc["label"],
            fmt_tr(sc["alcohol"], 1),
            fmt_tr(sc["volatile_acidity"], 2),
            fmt_tr(sc["pH"], 2),
            fmt_tr(sc["density"], 4),
            fmt_tr(sc["score"], 2),
            sc["class"],
            top_r,
        ])
    add_academic_table(
        doc,
        ["Senaryo", "Alkol", "UA", "pH", "Yoğ.", "Puan", "Sınıf", "Baskın Kurallar (α)"],
        t43_rows, font_size=8.5,
        col_widths=[3.4, 1.1, 1.0, 1.0, 1.4, 1.1, 1.5, 4.0],
        align_cols=["l", "c", "c", "c", "c", "c", "c", "l"]
    )

    add_h2(doc, "4.4. LİTERATÜR İLE KARŞILAŞTIRMA VE AÇIKLANABİLİRLİK")
    add_styled_paragraph(
        doc,
        "Cortez vd. (2009) 11 girdinin tamamını kullanan denetimli SVM ile ±1,0 toleransında %86,8–%89,0 "
        "doğruluğa ulaşırken [1], bu çalışmada yalnızca 4 temel kimyasal özellik ve sıfır eğitim parametresiyle "
        f"(tamamen uzman bilgisine dayalı 30 kural) ±1,0 toleransında birleşik veri setinde %{fmt_tr(comb['tol_10_pct'], 2)} "
        "doğruluk elde edilmiştir. Saf Mamdani yaklaşımının temel üstünlüğü tam açıklanabilirlik (XAI) sunmasıdır: "
        "Üretilen her kalite puanı için hangi kuralların hangi tetiklenme gücüyle devreye girdiği ve kararın "
        "hangi kimyasal ölçümden kaynaklandığı üreticiye doğrudan raporlanabilmektedir."
    )

    # =========================================================================
    # BÖLÜM 5: SONUÇ VE ÖNERİLER
    # =========================================================================
    add_h1(doc, "5. SONUÇ VE ÖNERİLER", new_page=True)
    add_styled_paragraph(
        doc,
        "Bu çalışmada şarap kalitesinin fizikokimyasal özelliklerden tahmin edilmesi için Mamdani tipi bir "
        "Bulanık Mantık Çıkarım Sistemi tasarlanmış, Python ortamında kodlanmış, UCI Şarap Kalitesi veri "
        "setindeki 6.497 gerçek örnek üzerinde doğrulanmış ve etkileşimli bir web demosuyla görselleştirilmiştir. "
        "Elde edilen deneysel sonuçlar, alkol oranı, uçucu asitlik, pH ve yoğunluk gibi dört temel parametrenin "
        "dilsel kümelere ayrılarak 30 uzman IF–THEN kuralıyla işlenmesinin, insan tadımcı değerlendirmeleriyle "
        "tutarlı ve bütünüyle açıklanabilir kalite puanları üretebildiğini göstermiştir."
    )
    add_styled_paragraph(
        doc,
        "Gelecek çalışmalarda modelin tahmin keskinliğini daha da artırmak amacıyla aşağıdaki geliştirmeler "
        "önerilmektedir:"
    )
    recs = [
        "Kırmızı ve beyaz şarapların uçucu asitlik ve yoğunluk dağılımları farklılık gösterdiğinden, iki şarap türü için özelleştirilmiş ayrı üyelik fonksiyonu setleri ve kural ağırlıkları tanımlanabilir.",
        "Kırmızı şarapta kalite ile güçlü pozitif korelasyon gösteren sülfatlar (r = +0,251) ve beyaz şarapta etkili olan klorür/serbest kükürt dioksit değişkenleri hiyerarşik bulanık sistem (Hierarchical FIS) mimarisiyle eklenebilir.",
        "Üyelik fonksiyonu sınırları ve kural ağırlıkları, açıklanabilirlik korunarak Genetik Algoritma (GA), Parçacık Sürü Optimizasyonu (PSO) veya ANFIS melez yapılarıyla optimize edilebilir.",
    ]
    for r_txt in recs:
        add_styled_paragraph(doc, f"• {r_txt}", size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.5, space_after=4)

    # =========================================================================
    # KAYNAKLAR
    # =========================================================================
    add_h1(doc, "KAYNAKLAR", new_page=True)
    refs = [
        "[1] Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009). Modeling wine preferences by data mining from physicochemical properties. Decision Support Systems, 47(4), 547–553. https://doi.org/10.1016/j.dss.2009.05.016",
        "[2] Zadeh, L. A. (1965). Fuzzy sets. Information and Control, 8(3), 338–353. https://doi.org/10.1016/S0019-9958(65)90241-X",
        "[3] Mamdani, E. H., & Assilian, S. (1975). An experiment in linguistic synthesis with a fuzzy logic controller. International Journal of Man-Machine Studies, 7(1), 1–13.",
        "[4] Ross, T. J. (2010). Fuzzy Logic with Engineering Applications (3rd ed.). John Wiley & Sons.",
        "[5] Jang, J.-S. R., Sun, C.-T., & Mizutani, E. (1997). Neuro-Fuzzy and Soft Computing: A Computational Approach to Learning and Machine Intelligence. Prentice Hall.",
        "[6] Er, Y., & Atasoy, A. (2016). The classification of white wine and red wine according to their physicochemical qualities. International Journal of Intelligent Systems and Applications in Engineering, 4(Special Issue-1), 23–26.",
        "[7] Özalp, A. E., & Askerzade, İ. N. (2018). A data science study for determining food quality: An application to wine. Communications Faculty of Sciences University of Ankara Series A1 Mathematics and Statistics, 67(2), 762–772.",
        "[8] UCI Machine Learning Repository. (2009). Wine Quality Dataset [Dataset ID: 186]. University of California, Irvine. https://archive.ics.uci.edu/dataset/186/wine+quality",
    ]
    for ref in refs:
        p = add_styled_paragraph(doc, ref, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.0, space_after=6)
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)

    # =========================================================================
    # EKLER
    # =========================================================================
    add_h1(doc, "EKLER", new_page=True)
    add_h2(doc, "EK-1. MAMDANİ IF–THEN KURAL TABANININ TAM LİSTESİ (30 KURAL)")
    add_table_caption(doc, "Çizelge EK-1.", "Sistemde Kullanılan 30 Adet Mamdani IF–THEN Kuralının Tam Listesi ve Önolojik Gerekçeleri")
    ek_rows = []
    for rid, conds, cons, rat in RULES:
        parts = []
        if "alcohol" in conds: parts.append(f"Alkol={term_map[conds['alcohol']]}")
        if "volatile_acidity" in conds: parts.append(f"UA={term_map[conds['volatile_acidity']]}")
        if "density" in conds: parts.append(f"Yoğ.={term_map[conds['density']]}")
        if "pH" in conds: parts.append(f"pH={term_map[conds['pH']]}")
        ek_rows.append([rid, " VE ".join(parts), term_map[cons], rat])
    add_academic_table(
        doc,
        ["No", "Öncül Koşul (EĞER)", "Sonuç", "Önolojik Gerekçe"],
        ek_rows, font_size=8.5,
        col_widths=[1.1, 4.6, 1.7, 7.1],
        align_cols=["c", "l", "c", "l"]
    )

    doc.save(output_docx)
    print(f"Gazi thesis report saved to {output_docx}")


if __name__ == "__main__":
    build_report(
        "/home/antigravity/wine-fuzzy-mamdani/results/evaluation_results.json",
        "/home/antigravity/wine-fuzzy-mamdani/results/figures",
        "/home/antigravity/wine-fuzzy-mamdani/Gazi_Tez_Raporu_Mamdani_Sarap_Kalitesi.docx",
    )
