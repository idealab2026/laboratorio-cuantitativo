"""Regression cases for a full set of links that was nevertheless unusable."""
import copy
import unittest
from package_pltr import ARCHIVE_REVIEW as EDITION, ARCHIVE_ORIGIN as PRIOR, read
from pltr_archive import build
from thesis_archive import audit, frozen, verify, FROZEN, verify_captions

class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.web = (EDITION/"index.html").read_text()
        cls.old = (PRIOR/"index.html").read_text()

    def test_from_original(self):
        old = read(PRIOR/"entrega.json")
        new = read(EDITION/"entrega.json")
        self.assertEqual(self.web,build(self.old).replace(
            old["downloads"]["pdf"]["id"],new["downloads"]["pdf"]["id"]))
        index,data = audit("PLTR",self.web)
        self.assertEqual([index[k] for k in ("references","supplement","documents","groups")],[116,1,111,10])
        self.assertEqual({tuple(r["ids"]) for r in data["records"] if len(r["ids"])>1},
            {("R","G02"),("V","S08"),("K","S09"),("Q","S01"),("G","G65"),("PD1","M21")})
        self.assertIn("IGV",data["additional"])

    def test_flat_archive_blocked_for_any_symbol(self):
        for ticker in ("PLTR","NEW"):
            with self.assertRaisesRegex(ValueError,"archivo común"):
                audit(ticker,self.old)

    def test_equal_counts_are_insufficient(self):
        for token in ('type="search"', 'class="archive-valuation"', 'data-source-type="annual"',
                      '<span>PDF</span>', "li.hidden=!words.every", "<span>HTML</span>", 'href="#report-documents"',
                      'href="https://stockanalysis.com/etf/igv/history/"'):
            with self.subTest(token=token):
                self.assertIn(token,self.web)
                altered = self.web.replace(token,"invalid",1)
                self.assertEqual(self.web.count("<a "),altered.count("<a "))
                with self.assertRaises(ValueError):
                    audit("PLTR",altered)

    def test_print_separate(self):
        before,tail=self.web.split('<div id="source-end">')
        with self.assertRaisesRegex(ValueError,"print"):
            audit("PLTR",before+'<div id="source-end">'+tail.replace("Informes anuales","Sin categoría",1))

    def test_previous_approval_does_not_transfer(self):
        with self.assertRaises(ValueError):
            verify("PLTR",self.web,read(PRIOR/"validacion.json"))
        for ticker,(receipt,page) in FROZEN.items():
            self.assertTrue(frozen(ticker,receipt,page))
            self.assertFalse(frozen(ticker,receipt,"revised"))
            self.assertFalse(frozen(ticker,"revised",page))
            self.assertFalse(frozen("NEW",receipt,page))

    def test_swapped_pdf_destinations(self):
        rows = [dict(ids=[k],label=k+" title",kind="PDF",href=k,group="annual") for k in "AB"]
        data = dict(records=rows,sources={"Reports":["A"]},groups={"annual":"Reports"})
        items = [("A","Atitle·A·PDF"),("A","Atitle·"),("A","A·PDF"),("B","Btitle·B·PDF")]
        verify_captions(items,data)
        with self.assertRaisesRegex(ValueError,"destino del PDF"):
            verify_captions([("B",items[0][1]),*items[1:-1],("A",items[-1][1])],data)

    def test_signed_review(self):
        original=read(EDITION/"validacion.json")
        verify("PLTR",self.web,original)
        for key in ("review","pdf","index","web","status","evidence"):
            copy_seal=copy.deepcopy(original)
            del copy_seal["archive_review"][key]
            with self.assertRaises(ValueError):
                verify("PLTR",self.web,copy_seal)
