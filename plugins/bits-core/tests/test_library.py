import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore import library

SAVED_PAGE = """
<html><body>
<a href="https://library.bits-pilani.ac.in/back/backend-media/papers/CHEM%20F214/2025/First/1163_CHEM_F214_20251209120941_Mid_Semester_Question_Paper.pdf">Mid Semester -2025 First Semester</a>
<a href="https://library.bits-pilani.ac.in/back/backend-media/papers/CHEM%20F214/2025/First/1163_CHEM_F214_20251209121025_Comprehensive_Exam_Question_Paper.pdf">Comprehensive -2025 First Semester</a>
<a href="https://library.bits-pilani.ac.in/back/backend-media/papers/CHEM%20F214/2023/First/1157_CHEM_F214_20240216050022_Comprehensive_Exam_Question_Paper.pdf">Comprehensive -2023 First Semester</a>
<a href="https://library.bits-pilani.ac.in/back/backend-media/papers/CHEM%20F214/2023/First/1157_CHEM_F214_20240216050022_Comprehensive_Exam_Question_Paper.pdf">dup link</a>
<a href="https://library.bits-pilani.ac.in/me/pyq/Pilani">not a paper</a>
</body></html>
"""


class TestLibrary(unittest.TestCase):
    def test_parse_links(self):
        papers = library.parse_paper_links(SAVED_PAGE)
        self.assertEqual(len(papers), 3)  # dup removed, non-paper ignored

    def test_metadata(self):
        papers = library.parse_paper_links(SAVED_PAGE)
        first = papers[0]
        self.assertEqual(first["year"], 2025)
        self.assertEqual(first["semester"], "First")
        self.assertEqual(first["exam_type"], "Midsem")  # newest year first

    def test_exam_types(self):
        papers = library.parse_paper_links(SAVED_PAGE)
        types = {(p["year"], p["exam_type"]) for p in papers}
        self.assertIn((2025, "Midsem"), types)
        self.assertIn((2025, "Compre"), types)
        self.assertIn((2023, "Compre"), types)

    def test_course_decoded(self):
        papers = library.parse_paper_links(SAVED_PAGE)
        self.assertEqual(papers[0]["course"], "CHEM F214")


if __name__ == "__main__":
    unittest.main()
