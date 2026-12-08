"""Minimal tracked-changes editor for word/document.xml (lxml)."""
import copy
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(t):
    return "{%s}%s" % (W, t)


class Doc:
    def __init__(self, path, author, date):
        self.path = path
        self.tree = etree.parse(path)
        self.root = self.tree.getroot()
        self.body = self.root.find(q("body"))
        self.author, self.date = author, date
        self._id = 7000
        self.log = []

    # ---------- helpers
    def nid(self):
        self._id += 1
        return str(self._id)

    def mark(self, tag):
        el = etree.Element(q(tag))
        el.set(q("id"), self.nid())
        el.set(q("author"), self.author)
        el.set(q("date"), self.date)
        return el

    def paras(self):
        return list(self.body.iter(q("p")))

    @staticmethod
    def text(p):
        return "".join(t.text or "" for t in p.iter(q("t")))

    def find(self, sub, n=1):
        hits = [p for p in self.paras() if sub in self.text(p)]
        if len(hits) != n:
            raise ValueError(f"find({sub[:60]!r}): {len(hits)} hits, expected {n}")
        return hits

    def one(self, sub):
        return self.find(sub)[0]

    @staticmethod
    def _live_runs(p):
        """Runs not already inside w:del/w:ins created by us, direct or within hyperlinks/smartTags."""
        out = []
        for r in p.iter(q("r")):
            anc = r.getparent()
            if anc.tag in (q("del"), q("ins")):
                continue
            out.append(r)
        return out

    @staticmethod
    def _first_rpr(p):
        for r in p.iter(q("r")):
            if r.find(q("t")) is not None:
                rpr = r.find(q("rPr"))
                return copy.deepcopy(rpr) if rpr is not None else None
        return None

    def _new_run(self, text, rpr):
        r = etree.Element(q("r"))
        if rpr is not None:
            r.append(copy.deepcopy(rpr))
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if i:
                etree.SubElement(r, q("br"))
            t = etree.SubElement(r, q("t"))
            t.text = line
            t.set(XML_SPACE, "preserve")
        return r

    def _ins_run(self, text, rpr):
        ins = self.mark("ins")
        ins.append(self._new_run(text, rpr))
        return ins

    def _del_wrap(self, r):
        for t in r.findall(q("t")):
            t.tag = q("delText")
            t.set(XML_SPACE, "preserve")
        for t in r.findall(q("instrText")):
            t.tag = q("delInstrText")
        d = self.mark("del")
        r.addprevious(d)
        d.append(r)
        return d

    # ---------- operations
    def rewrite(self, p, new_text):
        if p.find(".//{%s}oMath" % M) is not None:
            raise ValueError("paragraph contains math: " + self.text(p)[:60])
        rpr = self._first_rpr(p)
        runs = [r for r in self._live_runs(p) if r.find(q("t")) is not None or r.find(q("br")) is not None
                or r.find(q("tab")) is not None]
        for r in runs:
            self._del_wrap(r)
        p.append(self._ins_run(new_text, rpr))
        self.log.append(("rewrite", new_text[:50]))

    def replace(self, p, old, new):
        for r in self._live_runs(p):
            ts = r.findall(q("t"))
            if len(ts) != 1 or old not in (ts[0].text or ""):
                continue
            full = ts[0].text
            i = full.index(old)
            a, b = full[:i], full[i + len(old):]
            rpr = r.find(q("rPr"))
            parent = r.getparent()
            idx = parent.index(r)
            pieces = []
            if a:
                pieces.append(self._new_run(a, rpr))
            old_run = self._new_run(old, rpr)
            dmark = self.mark("del")
            for t in old_run.findall(q("t")):
                t.tag = q("delText")
            dmark.append(old_run)
            pieces.append(dmark)
            if new:
                pieces.append(self._ins_run(new, rpr))
            if b:
                pieces.append(self._new_run(b, rpr))
            parent.remove(r)
            for k, el in enumerate(pieces):
                parent.insert(idx + k, el)
            self.log.append(("replace", old[:40], new[:40]))
            return True
        raise ValueError(f"replace: {old[:60]!r} not in a single run of {self.text(p)[:60]!r}")

    def replace_in(self, sub, old, new, n=1):
        for p in self.find(sub, n):
            self.replace(p, old, new)

    def append(self, p, text):
        rpr = None
        runs = [r for r in p.iter(q("r")) if r.find(q("t")) is not None]
        if runs and runs[-1].find(q("rPr")) is not None:
            rpr = copy.deepcopy(runs[-1].find(q("rPr")))
        p.append(self._ins_run(text, rpr))
        self.log.append(("append", text[:40]))

    def _new_para(self, like, text):
        np_ = etree.Element(q("p"))
        ppr = like.find(q("pPr"))
        ppr = copy.deepcopy(ppr) if ppr is not None else etree.Element(q("pPr"))
        sect = ppr.find(q("sectPr"))
        if sect is not None:
            ppr.remove(sect)
        prpr = ppr.find(q("rPr"))
        if prpr is None:
            prpr = etree.SubElement(ppr, q("rPr"))
        for old in prpr.findall(q("ins")) + prpr.findall(q("del")):
            prpr.remove(old)
        prpr.insert(0, self.mark("ins"))
        np_.append(ppr)
        np_.append(self._ins_run(text, self._first_rpr(like)))
        return np_

    def insert_after(self, p, text, like=None):
        np_ = self._new_para(like if like is not None else p, text)
        p.addnext(np_)
        self.log.append(("insert", text[:40]))
        return np_

    def insert_before(self, p, text, like=None):
        np_ = self._new_para(like if like is not None else p, text)
        p.addprevious(np_)
        self.log.append(("insert", text[:40]))
        return np_

    def delete_para(self, p):
        for r in [r for r in self._live_runs(p)]:
            self._del_wrap(r)
        ppr = p.find(q("pPr"))
        if ppr is None:
            ppr = etree.Element(q("pPr"))
            p.insert(0, ppr)
        prpr = ppr.find(q("rPr"))
        if prpr is None:
            prpr = etree.SubElement(ppr, q("rPr"))
        prpr.insert(0, self.mark("del"))
        self.log.append(("delete", self.text(p)[:40]))

    def delete_row(self, p):
        tr = p
        while tr is not None and tr.tag != q("tr"):
            tr = tr.getparent()
        if tr is None:
            raise ValueError("not in a table row")
        for cp in list(tr.iter(q("p"))):
            for r in [r for r in self._live_runs(cp)]:
                self._del_wrap(r)
        trpr = tr.find(q("trPr"))
        if trpr is None:
            trpr = etree.Element(q("trPr"))
            tcs = tr.findall(q("tc"))
            tcs[0].addprevious(trpr)
        trpr.append(self.mark("del"))
        self.log.append(("delete_row", self.text(p)[:40]))

    def insert_row_after(self, p, cell_texts):
        tr = p
        while tr is not None and tr.tag != q("tr"):
            tr = tr.getparent()
        if tr is None:
            raise ValueError("not in a table row")
        new_tr = copy.deepcopy(tr)
        trpr = new_tr.find(q("trPr"))
        if trpr is None:
            trpr = etree.Element(q("trPr"))
            new_tr.insert(0, trpr)
        for old in trpr.findall(q("ins")) + trpr.findall(q("del")):
            trpr.remove(old)
        trpr.append(self.mark("ins"))
        tcs = new_tr.findall(q("tc"))
        if len(tcs) != len(cell_texts):
            raise ValueError(f"insert_row_after: {len(cell_texts)} texts for {len(tcs)} cells")
        for tc, text in zip(tcs, cell_texts):
            orig_ps = tc.findall(q("p"))
            template_p = orig_ps[0]
            for extra in orig_ps[1:]:
                tc.remove(extra)
            new_p = self._new_para(template_p, text)
            tc.replace(template_p, new_p)
        tr.addnext(new_tr)
        self.log.append(("insert_row", cell_texts[0][:40]))
        return new_tr

    def save(self):
        self.tree.write(self.path, xml_declaration=True, encoding="UTF-8", standalone=True)
