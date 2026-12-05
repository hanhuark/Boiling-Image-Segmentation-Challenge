"""Native Office Math (OMML) constructors; no equation rasterization."""

from copy import deepcopy

from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def node(name, *children):
    element = OxmlElement("m:" + name)
    def flatten(items):
        for item in items:
            if isinstance(item, (list, tuple)):
                yield from flatten(item)
            else:
                yield item
    for child in flatten(children):
        element.append(deepcopy(run(child) if isinstance(child, str) else child))
    return element


def run(text, plain=False):
    element = OxmlElement("m:r")
    if plain:
        properties = OxmlElement("m:rPr")
        style = OxmlElement("m:sty")
        style.set(qn("m:val"), "p")
        properties.append(style)
        element.append(properties)
    properties = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    fonts.set(qn("w:ascii"), "Cambria Math")
    fonts.set(qn("w:hAnsi"), "Cambria Math")
    properties.append(fonts)
    element.append(properties)
    text_node = OxmlElement("m:t")
    text_node.text = text
    text_node.set(qn("xml:space"), "preserve")
    element.append(text_node)
    return element


def seq(*children):
    return list(children)


def sub(base, index):
    return node("sSub", node("e", base), node("sub", index))


def sup(base, index):
    return node("sSup", node("e", base), node("sup", index))


def subsup(base, lower, upper):
    return node("sSubSup", node("e", base), node("sub", lower), node("sup", upper))


def fraction(numerator, denominator):
    return node("f", node("num", numerator), node("den", denominator))


def delimit(expression, left="(", right=")"):
    properties = OxmlElement("m:dPr")
    for tag, value in [("begChr", left), ("endChr", right)]:
        item = OxmlElement("m:" + tag)
        item.set(qn("m:val"), value)
        properties.append(item)
    return node("d", properties, node("e", expression))


def cardinality(expression):
    return delimit(expression, "|", "|")


def root(expression):
    properties = OxmlElement("m:radPr")
    hidden = OxmlElement("m:degHide")
    hidden.set(qn("m:val"), "1")
    properties.append(hidden)
    return node("rad", properties, node("deg"), node("e", expression))


def summation(lower, upper, body):
    properties = OxmlElement("m:naryPr")
    for tag, value in [("chr", "∑"), ("limLoc", "undOvr")]:
        item = OxmlElement("m:" + tag)
        item.set(qn("m:val"), value)
        properties.append(item)
    if upper is None:
        item = OxmlElement("m:supHide")
        item.set(qn("m:val"), "1")
        properties.append(item)
    return node("nary", properties, node("sub", lower), node("sup", "" if upper is None else upper), node("e", body))


def equation(expression):
    return node("oMath", expression)
