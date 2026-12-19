"""Generate the downloadable sample battery passport PDF (EN + ZH).

The sample is deliberately fictional: it uses the reserved .invalid TLD and the
01 Demo Street address, and it does not contain a declaration of conformity.
Every page carries a SPECIMEN watermark so a printed copy cannot be mistaken
for a real passport.
"""

import pathlib

import qrcode
import qrcode.image.svg
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether,
                                PageTemplate, Paragraph, Spacer, Table,
                                TableStyle)

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "downloads"
QR_DIR = ROOT / "public" / "demo"
SITE = "https://eudppprovider.com"

CYAN = colors.HexColor("#0e7490")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748b")
AMBER_BG = colors.HexColor("#fef3c7")
AMBER_LINE = colors.HexColor("#f59e0b")
GRID = colors.HexColor("#cbd5e1")

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))


def qr_png(url: str, path: pathlib.Path) -> pathlib.Path:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(path)
    return path


def qr_svg(url: str, path: pathlib.Path) -> pathlib.Path:
    factory = qrcode.image.svg.SvgPathImage
    img = qrcode.make(url, image_factory=factory, box_size=12, border=2)
    img.save(path)
    return path


DATA = {
    "en": {
        "url": f"{SITE}/demo/battery-passport-sample/",
        "banner": "SPECIMEN · SIMULATED DATA · NOT A REAL BATTERY · NO LEGAL EFFECT",
        "title": "Sample Battery Passport",
        "subtitle": "Portable rechargeable lithium-ion battery pack · demonstration record",
        "intro": (
            "This document shows how a portable battery's information record can be laid out "
            "under Regulation (EU) 2023/1542, Article 13 and Annex VI. Every value below is "
            "invented for the purpose of demonstration. The manufacturer, address, model, serial "
            "number and composition are fictional; the contact details use the reserved "
            ".invalid domain. No declaration of conformity is issued for this specimen and none "
            "of it has legal effect."
        ),
        "qr_caption": "Scan to open the live sample page",
        "sections": [
            ("01", "Basic information", [
                ("Battery name", "Specimen portable rechargeable lithium-ion battery pack"),
                ("Battery category", "Portable battery (simulated)"),
                ("Chemical system", "Lithium-ion polymer, Li(Ni0.6Mn0.2Co0.2)O2"),
                ("Product model", "DEMO-PBP-4S2P-144"),
                ("Rated voltage", "14.4 V"),
                ("Rated capacity", "10.0 Ah / 144 Wh"),
                ("Weight", "1.15 kg"),
                ("Date of manufacture", "2026-11 (simulated)"),
                ("Place of manufacture", "01 Demo Street, 10115 Berlin, Germany (fictional address)"),
            ]),
            ("02", "Manufacturer (fictional)", [
                ("Legal name", "Specimen Battery Manufacturing Ltd — fictional entity"),
                ("Address", "01 Demo Street, 10115 Berlin, Germany"),
                ("Website", "https://example.invalid"),
                ("Compliance contact", "compliance@example.invalid"),
                ("Telephone", "Not provided in this specimen"),
            ]),
            ("03", "Characteristic data sheet", [
                ("Weight", "1.15 kg"),
                ("Rated capacity", "10.0 Ah"),
                ("Rated energy", "144 Wh"),
                ("Rated voltage", "14.4 V"),
            ]),
            ("04", "Chemical composition above 0.1% mass fraction (illustrative, not measured)", [
                ("Nickel", "21.4 %"),
                ("Graphite", "16.8 %"),
                ("Cobalt", "12.9 %"),
                ("Lithium", "10.6 %"),
                ("Electrolyte and binder", "9.9 %"),
                ("Iron", "9.7 %"),
                ("Copper", "8.1 %"),
                ("Aluminium", "7.4 %"),
                ("Manganese", "3.2 %"),
            ]),
            ("05", "Available fire extinguishing agents", [
                ("Suitable agents", "Water, dry sand, carbon dioxide, ABC dry powder"),
                ("Method", (
                    "For a lithium-ion thermal event, cool the cells continuously with a large "
                    "volume of water and block propagation between cells. A small amount of water "
                    "is ineffective. Covering alone is not a strategy. Responders need protective "
                    "equipment and must monitor for re-ignition in a safe area."
                )),
            ]),
            ("06", "Declaration of hazardous substances", [
                ("Mercury (Hg)", "Declared ≤ 0.0005 % by weight (simulated value)"),
                ("Cadmium (Cd)", "Declared ≤ 0.002 % by weight (simulated value)"),
                ("Lead (Pb)", "Declared ≤ 0.004 % by weight (simulated value)"),
                ("Annex I limits", (
                    "Annex I sets content limits in three entries of unequal scope: mercury "
                    "0.0005 % reaches batteries of every category (since 18 February 2024); "
                    "cadmium 0.002 % and lead 0.01 % reach portable batteries only, the lead "
                    "entry applying from 18 August 2024 and not to portable zinc-air button "
                    "cells until 18 August 2028. The cadmium 0.002 % and lead 0.004 % figures "
                    "in Article 13(5) are chemical-symbol marking thresholds that apply to "
                    "every battery category. The two are different instruments and do not "
                    "substitute for each other."
                )),
                ("Other regimes", (
                    "REACH (EC) 1907/2006 Annex XVII and the POPs Regulation (EU) 2019/1021 "
                    "apply in addition. No SVHC above 0.1 % by weight is declared in this specimen."
                )),
            ]),
            ("07", "Warnings and precautions", [
                ("Polarity", "Confirm + and − before installation. Reversed polarity causes over-discharge or venting."),
                ("Short circuit", "Do not short-circuit, heat, incinerate or open the pack."),
                ("Forced discharge", "Forced discharge generates internal gas and can swell or rupture the pack."),
                ("Mixing", "Do not mix old and new cells, or cells of different models, brands or capacities."),
                ("Welding", "Do not weld directly on the cell body; the heat damages the seal."),
                ("Storage", "Remove the pack from equipment that will not be used for a long period."),
                ("Transport", "Keep away from keys and coins; an external short is the most common transport failure."),
                ("Leakage", "Avoid skin and eye contact. Flush with water for at least 15 minutes and seek medical attention."),
            ]),
            ("08", "Waste prevention and management", [
                ("(a) End-user role in prevention", (
                    "Follow the equipment instructions, avoid extreme temperatures, remove the pack "
                    "from equipment going unused, and hand the depleted pack to a collection point."
                )),
                ("(b) Separate collection", (
                    "Waste batteries must be kept out of unsorted municipal waste and never "
                    "discarded with household refuse."
                )),
                ("(c) Take-back routes", (
                    "Retail take-back points, municipal recycling centres, and collection points "
                    "operated for producer responsibility organisations. Collected packs are sorted, "
                    "pre-treated (discharged, electrolyte neutralised) and materially recycled."
                )),
                ("(d) Handling safety", (
                    "Do not store waste packs with metal objects. Seal a leaking or deformed pack in "
                    "a plastic bag and wear gloves. Never incinerate. Keep away from children."
                )),
                ("(e) Symbol meaning", (
                    "The crossed-out wheeled bin means the battery must not go into unsorted household "
                    "waste and must be collected separately (Article 13(4), mandatory from 18 August 2025). "
                    "The CE mark means the product has undergone the applicable conformity assessment. "
                    "The Cd and Pb symbols mean cadmium above 0.002 % or lead above 0.004 %. "
                    "The QR code, mandatory from 18 February 2027, resolves to the information required "
                    "for the battery's category (Article 13(6))."
                )),
                ("(f) Environmental and health effects", (
                    "The pack contains lithium, nickel, cobalt, manganese, copper, aluminium, graphite "
                    "and organic electrolyte. Landfill or incineration can release electrolyte into soil "
                    "and water, and undischarged lithium-ion packs can ignite during waste compaction. "
                    "Swallowing a small cell can cause chemical burns."
                )),
            ]),
            ("09", "Removability and replaceability", [
                ("Requirement", (
                    "A portable battery must be removable and replaceable by the end user at any time, "
                    "using commercially available general-purpose tools, or by hand. The obligation "
                    "covers the complete battery, not individual cells."
                )),
                ("Prohibited", "Disassembly with specialised tools, heat or solvents."),
                ("From 18 February 2027", (
                    "The appliance manufacturer must ensure end users can remove and replace the "
                    "complete battery themselves (Article 11)."
                )),
            ]),
            ("10", "Declaration of conformity", [
                ("Status in this specimen", (
                    "None. This sample deliberately carries no declaration of conformity, no DoC "
                    "number, no issue date and no signatory, because issuing one for a fictional "
                    "product would be a false statement. In a real record this block holds the DoC "
                    "reference, the issue date, the signatory and the list of provisions assessed."
                )),
                ("Attachments in a real record", (
                    "Manufacturers often publish UN 38.3, IEC 62133, UL 2054, an MSDS, a REACH SVHC "
                    "screening report and transport reports behind the same link. Article 13(6) does "
                    "not require this; it is a commercial choice."
                )),
            ]),
        ],
        "footer": (
            "Specimen document generated for demonstration. Simulated data, fictional manufacturer, "
            "no declaration of conformity, no certification, no affiliation with the European "
            "Commission or any market surveillance authority."
        ),
        "scan_note": "The QR code on this page points to the live sample record.",
        "watermark": "SPECIMEN",
    },
    "zh": {
        "url": f"{SITE}/zh/demo/battery-passport-sample/",
        "banner": "样本 · 模拟数据 · 非真实电池 · 无法律效力",
        "title": "电池护照样本",
        "subtitle": "便携式可充电锂离子电池包 · 演示记录",
        "intro": (
            "本文件演示一块便携式电池的信息记录，如何依据 Regulation (EU) 2023/1542 第 13 条与附件 VI 组织成页。"
            "以下全部数值均为演示而虚构：制造商、地址、型号、序列号与成分为虚构，联系方式使用保留域名 .invalid。"
            "本样本不出具符合性声明，整份文件不具法律效力。"
        ),
        "qr_caption": "扫码打开在线样本页",
        "sections": [
            ("01", "基本信息", [
                ("电池名称", "样本便携式可充电锂离子电池包"),
                ("电池类别", "便携式电池（模拟）"),
                ("化学体系", "锂离子聚合物，Li(Ni0.6Mn0.2Co0.2)O2"),
                ("产品型号", "DEMO-PBP-4S2P-144"),
                ("额定电压", "14.4 V"),
                ("额定容量", "10.0 Ah / 144 Wh"),
                ("重量", "1.15 kg"),
                ("生产日期", "2026-11（模拟）"),
                ("生产地点", "德国柏林 10115，Demo 街 01 号（虚构地址）"),
            ]),
            ("02", "制造商（虚构）", [
                ("法定名称", "Specimen Battery Manufacturing Ltd（虚构主体）"),
                ("地址", "德国柏林 10115，Demo 街 01 号"),
                ("官网", "https://example.invalid"),
                ("合规联系人", "compliance@example.invalid"),
                ("电话", "本样本不提供"),
            ]),
            ("03", "特性数据表", [
                ("重量", "1.15 kg"),
                ("额定容量", "10.0 Ah"),
                ("额定能量", "144 Wh"),
                ("额定电压", "14.4 V"),
            ]),
            ("04", "质量分数超过 0.1% 的化学成分（示意值，非实测）", [
                ("镍", "21.4 %"),
                ("石墨", "16.8 %"),
                ("钴", "12.9 %"),
                ("锂", "10.6 %"),
                ("电解液与粘结剂", "9.9 %"),
                ("铁", "9.7 %"),
                ("铜", "8.1 %"),
                ("铝", "7.4 %"),
                ("锰", "3.2 %"),
            ]),
            ("05", "可用灭火剂", [
                ("适用灭火剂", "水、干沙、二氧化碳、ABC 干粉"),
                ("处置方式", "锂离子热失控应优先用大量水持续冷却电芯并阻断热扩散；少量水无效。仅靠覆盖窒息不是处置策略。处置人员须佩戴防护装备，并在安全区域持续监测复燃。"),
            ]),
            ("06", "有害物质声明", [
                ("汞 (Hg)", "申报 ≤ 0.0005%（质量比，模拟值）"),
                ("镉 (Cd)", "申报 ≤ 0.002%（质量比，模拟值）"),
                ("铅 (Pb)", "申报 ≤ 0.004%（质量比，模拟值）"),
                ("附件 I 限值", "附件 I 是三条适用范围不同的含量限值：汞 0.0005% 适用全部类别（2024 年 2 月 18 日起）；镉 0.002% 与铅 0.01% 仅适用便携式电池，其中铅自 2024 年 8 月 18 日起适用，且对便携式锌空纽扣电池至 2028 年 8 月 18 日前不适用。第 13(5) 条的镉 0.002% 与铅 0.004% 是适用于全部类别的化学符号标注阈值。两者性质不同，不能互相替代。"),
                ("其他法规", "另适用 REACH (EC) 1907/2006 附件 XVII 与 POPs 法规 (EU) 2019/1021。本样本未申报任何超过 0.1%（质量比）的 SVHC。"),
            ]),
            ("07", "警告与注意事项", [
                ("极性", "安装前确认 + 与 − 极性，反接会导致过放电或泄压。"),
                ("短路", "禁止短路、加热、焚烧或自行拆解电池包。"),
                ("强制放电", "强制放电会产生内部气体，导致鼓包或破裂。"),
                ("混用", "禁止新旧电芯混用，或与不同型号、品牌、容量差异较大的电芯混用。"),
                ("焊接", "禁止直接在电芯壳体上焊接，高温会破坏密封结构。"),
                ("存放", "长期不使用的设备应取出电池包。"),
                ("运输", "避免与钥匙、硬币等金属物混放，外短路是最常见的运输失效原因。"),
                ("泄漏", "避免接触皮肤与眼睛；接触后以清水冲洗至少 15 分钟并就医。"),
            ]),
            ("08", "废弃物预防与管理信息", [
                ("(a) 终端用户在预防中的角色", "遵循设备使用说明，避免极端温度，长期不用的设备取出电池包，报废后交由指定回收点。"),
                ("(b) 分类收集", "废电池不得混入未分类的城市生活垃圾，不得随意丢弃。"),
                ("(c) 回收与处理路径", "零售回收点、市政回收中心，以及生产者责任组织设置的收集点。收集后经分选、预处理（放电、电解液中 和）与材料化回收。"),
                ("(d) 处理安全", "废电池不得与金属物混放；出现泄漏（白色结晶）、变形或异常发热时，应戴手套并将电池单独封入塑料袋；禁止投入火中；远离儿童。"),
                ("(e) 符号含义", "打叉轮式垃圾桶表示该电池不得混入未分类生活垃圾，须分类收集（第 13(4) 条，2025 年 8 月 18 日起强制）。CE 标志表示产品已完成适用的符合性评定。Cd 与 Pb 符号表示镉超过 0.002% 或铅超过 0.004%。二维码自 2027 年 2 月 18 日起强制，解析至该类别电池所要求的信息（第 13(6) 条）。"),
                ("(f) 对环境和健康的影响", "电池包含锂、镍、钴、锰、铜、铝、石墨与有机电解液。填埋或焚烧可能使电解液进入土壤与水体，未放电的锂离子电池在垃圾压缩过程中可能起火。吞咽小型电芯可能造成化学灼伤。"),
            ]),
            ("09", "可拆卸性与可更换性", [
                ("要求", "便携式电池须能由终端用户随时拆卸与更换，使用市售通用工具或徒手即可。该义务覆盖完整电池，不含其内部单体电芯。"),
                ("禁止", "使用专用工具、加热或溶剂进行拆解。"),
                ("2027 年 2 月 18 日起", "整机厂商须确保终端用户可自行拆卸与更换完整电池（第 11 条）。"),
            ]),
            ("10", "符合性声明", [
                ("本样本状态", "无。本样本刻意不载符合性声明、不载 DoC 编号、签发日期与签署人——为虚构产品出具符合性声明属于虚假陈述。在真实记录中，此板块承载 DoC 编号、签发日期、签署人以及所评估条款的清单。"),
                ("真实记录中的附件", "制造商常在链接后一并公开 UN 38.3、IEC 62133、UL 2054、MSDS、REACH SVHC 筛查报告与运输报告。第 13(6) 条并不要求这些，属商业选择。"),
            ]),
        ],
        "footer": "本样本文件仅用于演示：模拟数据、虚构制造商、不含符合性声明、不含任何认证，与欧盟委员会或任何市场监管机构无隶属关系。",
        "scan_note": "本页二维码指向在线样本记录。",
        "watermark": "样本",
    },
}


def build(lang: str, qr_file: pathlib.Path) -> pathlib.Path:
    d = DATA[lang]
    zh = lang == "zh"
    body_font = "STSong-Light" if zh else "Helvetica"
    bold_font = "STSong-Light" if zh else "Helvetica-Bold"

    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("t", parent=styles["Title"], fontName=bold_font,
                             fontSize=22, leading=27, textColor=colors.HexColor("#0f172a"),
                             alignment=TA_LEFT, spaceAfter=2)
    s_sub = ParagraphStyle("s", fontName=body_font, fontSize=10, leading=14,
                           textColor=MUTED, spaceAfter=8)
    s_body = ParagraphStyle("b", fontName=body_font, fontSize=8.6, leading=12.4,
                            textColor=SLATE)
    s_h = ParagraphStyle("h", fontName=bold_font, fontSize=11, leading=14,
                         textColor=CYAN, spaceBefore=8, spaceAfter=4)
    s_banner = ParagraphStyle("ban", fontName=bold_font, fontSize=8, leading=10,
                              textColor=colors.HexColor("#7c2d12"))
    s_cap = ParagraphStyle("cap", fontName=body_font, fontSize=7, leading=9,
                           textColor=MUTED, alignment=1)
    s_note = ParagraphStyle("note", fontName=bold_font, fontSize=7.2, leading=9.6,
                            textColor=colors.HexColor("#92400e"))

    out = OUT_DIR / f"sample-battery-passport-{lang}.pdf"

    def decorate(canvas, doc):
        canvas.saveState()
        w, h = A4
        canvas.setFont(bold_font, 58 if not zh else 46)
        canvas.setFillColor(colors.Color(0.55, 0.60, 0.66, alpha=0.10))
        canvas.translate(w / 2, h / 2)
        canvas.rotate(32)
        canvas.drawCentredString(0, 0, d["watermark"] * 2)
        canvas.restoreState()

        canvas.saveState()
        canvas.setFillColor(AMBER_BG)
        canvas.rect(0, h - 16 * mm, w, 16 * mm, stroke=0, fill=1)
        canvas.setStrokeColor(AMBER_LINE)
        canvas.setLineWidth(0.8)
        canvas.line(0, h - 16 * mm, w, h - 16 * mm)
        canvas.setFillColor(colors.HexColor("#7c2d12"))
        canvas.setFont(bold_font, 7.4)
        canvas.drawCentredString(w / 2, h - 10.5 * mm, d["banner"])
        canvas.setFont(body_font, 6.8)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 10 * mm, d["footer"][:110])
        canvas.drawRightString(w - 18 * mm, 10 * mm, str(doc.page))
        canvas.restoreState()

    doc = BaseDocTemplate(
        str(out), pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=22 * mm, bottomMargin=16 * mm,
        title=f"{d['title']} — specimen",
        author="EU DPP Provider",
        subject="Demonstration sample record, simulated data, no legal effect",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=decorate)])

    story = []
    head = Table(
        [[
            Paragraph(f'<b>{d["title"]}</b><br/><font size="8" color="#64748b">{d["subtitle"]}</font>', s_title),
            Image(str(qr_file), width=30 * mm, height=30 * mm),
        ]],
        colWidths=[doc.width - 34 * mm, 34 * mm],
    )
    head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(head)
    story.append(Paragraph(d["qr_caption"], s_cap))
    story.append(Spacer(1, 5 * mm))

    note = Table([[Paragraph(d["intro"], s_note)]], colWidths=[doc.width])
    note.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fffbeb")),
        ("BOX", (0, 0), (-1, -1), 0.7, AMBER_LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(note)

    for num, heading, rows in d["sections"]:
        block = [Paragraph(f"{num} · {heading}", s_h)]
        table_rows = [[Paragraph(f"<b>{k}</b>", s_body), Paragraph(v, s_body)] for k, v in rows]
        t = Table(table_rows, colWidths=[42 * mm, doc.width - 42 * mm])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LINEBELOW", (0, 0), (-1, -2), 0.4, GRID),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f8fafc")),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("BOX", (0, 0), (-1, -1), 0.5, GRID),
        ]))
        block.append(t)
        story.append(KeepTogether(block))

    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph(d["scan_note"], s_cap))
    doc.build(story)
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QR_DIR.mkdir(parents=True, exist_ok=True)

    en_png = QR_DIR / "_qr-en.png"
    zh_png = QR_DIR / "_qr-zh.png"
    qr_png(DATA["en"]["url"], en_png)
    qr_png(DATA["zh"]["url"], zh_png)
    qr_svg(DATA["en"]["url"], QR_DIR / "sample-battery-passport-qr.svg")
    qr_svg(DATA["zh"]["url"], QR_DIR / "sample-battery-passport-qr-zh.svg")

    for lang, png in (("en", en_png), ("zh", zh_png)):
        out = build(lang, png)
        print(f"{out.relative_to(ROOT)}  {out.stat().st_size:,} bytes")

    for p in (en_png, zh_png):
        p.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
