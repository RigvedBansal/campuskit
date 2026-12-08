import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

try:
    from pypdf import PdfWriter
except ImportError:
    PdfWriter = None


@unittest.skipIf(PdfWriter is None, "pypdf not installed")
class TestPdfTools(unittest.TestCase):
    def setUp(self):
        import tempfile

        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.pdfs = []
        for i in range(3):
            path = self.dir / f"deck{i}.pdf"
            writer = PdfWriter()
            for _ in range(i + 1):
                writer.add_blank_page(width=200, height=200)
            with open(path, "wb") as fh:
                writer.write(fh)
            self.pdfs.append(path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_merge_page_count(self):
        import pdf_tools

        out = self.dir / "merged.pdf"
        pages = pdf_tools.merge_pdfs(self.pdfs, out)
        self.assertEqual(pages, 6)
        from pypdf import PdfReader

        self.assertEqual(len(PdfReader(str(out)).pages), 6)

    def test_extract_returns_string_per_page(self):
        import pdf_tools

        text = pdf_tools.extract_text(self.pdfs[2])
        self.assertIsInstance(text, str)
        self.assertEqual(text.count("\f"), 2)  # 3 pages -> 2 separators


if __name__ == "__main__":
    unittest.main()
