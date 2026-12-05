"""Build public Markdown and native-equation Word manuals from one source.

Authoring dependency: python-docx 1.2.0. Scoring does not depend on this tool.
Run from any directory: python tools/build_manual.py
"""

from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches, Pt, RGBColor

from manual_equations import equations
from manual_math import equation, node, run as math_run, seq, sub
from manual_content import BLOCKS, BRIEF
from manual_references import REFS, REFERENCE_DATA

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"

def new_document(title):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(1)
    section.left_margin = section.right_margin = Inches(1)
    for style in doc.styles:
        if style.type in {1, 2}:
            style.font.name = "Times New Roman"
            fonts = style.element.get_or_add_rPr().find(qn("w:rFonts"))
            if fonts is not None:
                for key in list(fonts.attrib):
                    if "Theme" in key: del fonts.attrib[key]
    normal = doc.styles["Normal"]
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.1
    normal.paragraph_format.space_after = Pt(6)
    for name, size in [("Title", 18), ("Heading 1", 15)]:
        style = doc.styles[name]
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 0)
        style.paragraph_format.space_after = Pt(6)
    for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple"); field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)
    footer.style.font.size = Pt(10)
    doc.core_properties.title = title
    doc.core_properties.author = "Han Hu"
    doc.core_properties.subject = "BISC-1.0 technical framework"
    doc.add_paragraph(title, "Title")
    return doc


def add_note_reference(paragraph, number):
    run = paragraph.add_run()
    run.font.superscript = True
    reference = OxmlElement("w:footnoteReference")
    reference.set(qn("w:id"), str(number))
    run._r.append(reference)


def add_body_text(paragraph, text):
    """Render simple variable subscripts as editable inline math, not underscores."""
    position = 0
    for match in re.finditer(r"\b(TP|FP|FN|[A-Za-z])_([A-Za-z]+)\b", text):
        paragraph.add_run(text[position:match.start()])
        base = match.group(1)
        paragraph._p.append(equation(sub(math_run(base, True) if len(base) > 1 else base, match.group(2))))
        position = match.end()
    paragraph.add_run(text[position:])


def attach_notes(path, keys):
    """Attach native Word footnotes with source hyperlinks to an authored DOCX."""
    if not keys: return
    with ZipFile(path) as package:
        files = {item.filename: package.read(item.filename) for item in package.infolist()}
    notes = etree.Element(qn("w:footnotes"), nsmap={"w": W, "r": R})
    relationships = etree.Element("{" + PKG + "}Relationships")
    for identifier, kind in [(-1, "separator"), (0, "continuationSeparator")]:
        note = etree.SubElement(notes, qn("w:footnote"), {qn("w:type"): kind, qn("w:id"): str(identifier)})
        etree.SubElement(etree.SubElement(etree.SubElement(note, qn("w:p")), qn("w:r")), qn("w:" + kind))
    for number, key in enumerate(keys, 1):
        text, url = REFS[key]
        note = etree.SubElement(notes, qn("w:footnote"), {qn("w:id"): str(number)})
        paragraph = etree.SubElement(note, qn("w:p"))
        properties = etree.SubElement(paragraph, qn("w:pPr"))
        etree.SubElement(properties, qn("w:spacing"), {qn("w:after"): "60", qn("w:line"): "240", qn("w:lineRule"): "auto"})
        def note_run(parent, content=None, reference=False):
            run = etree.SubElement(parent, qn("w:r"))
            props = etree.SubElement(run, qn("w:rPr"))
            etree.SubElement(props, qn("w:rFonts"), {qn("w:ascii"): "Times New Roman", qn("w:hAnsi"): "Times New Roman"})
            etree.SubElement(props, qn("w:sz"), {qn("w:val"): "18"})
            if reference:
                etree.SubElement(props, qn("w:vertAlign"), {qn("w:val"): "superscript"})
                etree.SubElement(run, qn("w:footnoteRef"))
            else:
                etree.SubElement(run, qn("w:t"), {qn("xml:space"): "preserve"}).text = content
        note_run(paragraph, reference=True)
        note_run(paragraph, " " + text + " ")
        relation = "rId" + str(number)
        link = etree.SubElement(paragraph, qn("w:hyperlink"), {qn("r:id"): relation})
        note_run(link, "Source")
        etree.SubElement(relationships, "{" + PKG + "}Relationship", Id=relation, Type=R + "/hyperlink", Target=url, TargetMode="External")
    files["word/footnotes.xml"] = etree.tostring(notes, xml_declaration=True, encoding="UTF-8", standalone=True)
    files["word/_rels/footnotes.xml.rels"] = etree.tostring(relationships, xml_declaration=True, encoding="UTF-8", standalone=True)
    rels = etree.fromstring(files["word/_rels/document.xml.rels"])
    etree.SubElement(rels, "{" + PKG + "}Relationship", Id="rIdBiscFootnotes", Type=R + "/footnotes", Target="footnotes.xml")
    files["word/_rels/document.xml.rels"] = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
    types = etree.fromstring(files["[Content_Types].xml"])
    etree.SubElement(types, "{" + CT + "}Override", PartName="/word/footnotes.xml", ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml")
    files["[Content_Types].xml"] = etree.tostring(types, xml_declaration=True, encoding="UTF-8", standalone=True)
    with ZipFile(path, "w", ZIP_DEFLATED) as package:
        for name, payload in files.items(): package.writestr(name, payload)


def build(title, blocks, basename):
    DOCS.mkdir(exist_ok=True)
    doc, markdown, note_keys = new_document(title), ["# " + title, ""], []
    eqs, number = equations(), 0
    for block in blocks:
        kind, text = block[:2]
        if kind == "h":
            doc.add_heading(text, 1)
            markdown.extend(["## " + text, ""])
        elif kind == "p":
            paragraph = doc.add_paragraph()
            add_body_text(paragraph, text)
            suffix = ""
            for key in block[2]:
                # Each supported source is cited at first substantive use.
                if key not in note_keys:
                    if suffix:
                        paragraph.add_run(",").font.superscript = True
                    note_keys.append(key)
                    add_note_reference(paragraph, len(note_keys))
                    suffix += "[^" + key + "]"
            md_text = re.sub(r"\b(TP|FP|FN|[A-Za-z])_([A-Za-z]+)\b", r"$\1_{\2}$", text)
            markdown.extend([md_text + suffix, ""])
        elif kind == "e":
            number += 1
            latex, expression = eqs[text]
            # Keep an introductory paragraph and consecutive display equations
            # together when Word paginates the document.
            doc.paragraphs[-1].paragraph_format.keep_with_next = True
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.space_before = Pt(4)
            paragraph.paragraph_format.space_after = Pt(8)
            paragraph.paragraph_format.keep_together = True
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph._p.append(node("oMathPara", equation(seq(expression, math_run("    (" + str(number) + ")", True)))))
            markdown.extend(["$$", latex, "$$", ""])
    for key in note_keys:
        text, url = REFS[key]
        markdown.extend(["[^" + key + "]: " + text + " [Source](" + url + ").", ""])
    path = DOCS / (basename + ".docx")
    doc.save(path)
    attach_notes(path, note_keys)
    (DOCS / (basename + ".md")).write_text("\n".join(markdown), encoding="utf-8")
    print(f"Built {basename}: {number} native equations, {len(note_keys)} footnotes")


def add_hyperlink(paragraph, label, url):
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True))
    link_run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    fonts.set(qn("w:ascii"), "Times New Roman")
    fonts.set(qn("w:hAnsi"), "Times New Roman")
    properties.append(fonts)
    color = OxmlElement("w:color"); color.set(qn("w:val"), "0563C1")
    properties.append(color)
    link_run.append(properties)
    text = OxmlElement("w:t"); text.text = label
    link_run.append(text)
    link.append(link_run)
    paragraph._p.append(link)


def build_reference_list():
    title = "Competition references and download links"
    doc = new_document(title)
    intro = ("The list contains every reference cited in the technical framework. "
             "PDF links identify the published paper, conference version, author manuscript, "
             "or preprint. Software and dataset references link to their source pages. "
             "Checked December 5, 2026. Some publishers or download servers may restrict automated access.")
    doc.add_paragraph(intro)
    markdown = ["# " + title, "", intro, ""]
    count = 0
    for category in ["Paper", "Software", "Data"]:
        heading = {"Paper": "Papers", "Software": "Software and implementations", "Data": "Development data"}[category]
        doc.add_heading(heading, 1)
        markdown.extend(["## " + heading, ""])
        for reference in REFERENCE_DATA.values():
            if reference["kind"] != category:
                continue
            count += 1
            paragraph = doc.add_paragraph(str(count) + ". " + reference["citation"])
            paragraph.paragraph_format.keep_with_next = True
            paragraph = doc.add_paragraph(reference["purpose"])
            paragraph.paragraph_format.keep_with_next = True
            links = doc.add_paragraph()
            add_hyperlink(links, "Article or source page", reference["url"])
            md_links = "[Article or source page](" + reference["url"] + ")"
            if reference.get("download"):
                links.add_run(". ")
                add_hyperlink(links, reference["label"], reference["download"])
                md_links += ". [" + reference["label"] + "](" + reference["download"] + ")"
            markdown.extend([str(count) + ". " + reference["citation"], "", reference["purpose"], "", md_links, ""])
    doc.save(DOCS / "reference_downloads.docx")
    (DOCS / "reference_downloads.md").write_text("\n".join(markdown), encoding="utf-8")
    print(f"Built reference_downloads: {count} linked references")


if __name__ == "__main__":
    build("Boiling image segmentation: technical framework", BLOCKS, "technical_framework")
    build(BRIEF[0][0], [("p", text, refs) for text, refs in BRIEF[1:]], "brief_statement")
    build_reference_list()
