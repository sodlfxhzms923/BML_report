"""임시 폴더에서 템플릿과 검증기를 함께 검사한다. 실제 PRD에는 접근하지 않는다."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

if __package__:
    from . import validate_prd as validator
else:
    import validate_prd as validator


class ValidationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.files = []
        values = {
            "제품명": "형식 시험", "v주버전.부버전": "v1.0", "YYYY-MM-DD": "2026-01-01",
            "관찰 기간": "7일", "시점과 일수": "가입 후 7일", "기간": "7일",
            "인원": "20", "최소 표본": "20", "최소 인원": "20", "목표값": "40",
            "목표": "40", "상한": "40", "하한": "20", "시간": "10", "비율": "0.25",
            "Actionable 또는 Vanity": "Vanity",
        }
        for source in sorted(validator.TEMPLATES.glob("*.md")):
            text = source.read_text(encoding="utf-8-sig")
            text = re.sub(r"\{\{(.*?)\}\}", lambda m: values.get(m[1], "시험용"), text)
            path = self.root / source.name
            path.write_text(text, encoding="utf-8")
            self.files.append(path)

    def change(self, index, before, after, count=1):
        path = self.files[index]
        text = path.read_text(encoding="utf-8")
        self.assertIn(before, text)
        path.write_text(text.replace(before, after, count), encoding="utf-8")

    def fails(self, rule, index):
        result = validator.validate(self.root)
        self.assertTrue(any(self.files[index].name in msg for msg in result[rule]), result)

    def cli(self, expected):
        result = subprocess.run([sys.executable, "-X", "utf8", validator.__file__],
                                cwd=self.root, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        report = (self.root / "docs/prd/VALIDATION.txt").read_text(encoding="utf-8")
        self.assertEqual(result.stdout, report)
        return report

    def test_valid_before_cycle(self):
        result = validator.validate(self.root)
        self.assertFalse(any(result.values()), result)

    def test_cli_report_and_exit_codes(self):
        report = self.cli(1)
        self.assertIn("[FAIL] B01", report)
        for path in self.files:
            path.rename(self.root / "docs/prd" / path.name)
        report = self.cli(0)
        self.assertEqual(report.count("[PASS]"), 13)
        self.assertTrue(report.rstrip().endswith("전체 13개 / 성공 13개 / 실패 0개"))

    def test_missing_file(self):
        self.files[2].unlink()
        self.fails("B01", 2)

    def test_extra_file(self):
        (self.root / "extra.md").touch()
        self.assertTrue(validator.validate(self.root)["B01"])

    def test_heading(self):
        self.change(0, "## 비전", "## 방향")
        self.fails("B02", 0)

    def test_invalid_calendar_date(self):
        self.change(0, "2026-01-01", "2026-02-30")
        self.fails("B03", 0)

    def test_duplicate_id(self):
        self.change(1, "### H2", "### H1")
        self.fails("B04", 1)

    def test_undefined_id(self):
        self.change(0, "[H1]", "[H99]")
        self.fails("B05", 0)

    def test_wrong_anchor(self):
        self.change(0, "#h1)", "#h2)")
        self.fails("B05", 0)

    def test_missing_growth(self):
        self.change(1, "### H2", "성장")
        self.fails("B06", 1)

    def test_inconsistent_trace(self):
        self.change(1, "[E1](06-experiment-plan.md#e1)", "[E2](06-experiment-plan.md#e2)")
        self.fails("B05", 1)

    def test_incomplete_cycle(self):
        self.change(11, "미실행", "### 사이클 1\n날짜: 2026-01-01")
        self.fails("B07", 11)

    def test_unlinked_id(self):
        self.change(0, "## 비전", "## 비전\nH99")
        self.fails("B05", 0)

    def test_missing_go(self):
        self.change(9, "\nGo: ", "\n대기: ")
        self.fails("R03", 9)

    def test_success_threshold(self):
        self.change(6, "40% 이상", "증가")
        self.fails("R06", 6)

    def test_missing_reverse_link(self):
        self.change(6, "검증 가설: [H1](01-problem-and-hypotheses.md#h1)", "검증 가설: 없음")
        self.fails("B05", 6)

    def test_mvp_hypothesis(self):
        self.change(3, "| In | 시험용 | [H1](01-problem-and-hypotheses.md#h1)", "| In | 시험용 | 없음")
        self.fails("R01", 3)

    def test_stack_empty_cell(self):
        self.change(8, "| 프론트 | 시험용 | 시험용 |", "| 프론트 | 시험용 | |")
        self.fails("R02", 8)

    def test_stack_layer(self):
        self.change(8, "| 인증 |", "| 기타 |")
        self.fails("R02", 8)

    def test_exit_threshold_not_sample_size(self):
        self.change(9, "20명 기준 40% 이상", "20명 기준 완료")
        self.fails("R03", 9)

    def test_invalid_pivot(self):
        self.change(9, "[P1]", "[P99]")
        self.fails("R03", 9)

    def test_no_actionable(self):
        self.change(5, "| Actionable |", "| Vanity |", -1)
        self.fails("R04", 5)

    def test_actionable_missing_goal(self):
        self.change(5, "| [M2](05-metrics.md#m2) | 시험용 | 20명 | 40% 이상",
                    "| [M2](05-metrics.md#m2) | 시험용 | 20명 | 증가")
        self.fails("R04", 5)

    def test_missing_method(self):
        self.change(5, "| [M2](05-metrics.md#m2) | 시험용 | 시험용 |",
                    "| [M2](05-metrics.md#m2) | 시험용 | |")
        self.fails("R04", 5)

    def test_fte_or_time(self):
        self.change(7, "| 10 | 0.25 |", "| | 0.25 |")
        self.assertFalse(validator.validate(self.root)["R05"])
        self.change(7, "| | 0.25 |", "| | |")
        self.fails("R05", 7)

    def test_team_milestone(self):
        self.change(7, "[MS0]", "[MS9]")
        self.fails("R05", 7)

    def test_sample(self):
        self.change(6, "20명", "미계획")
        self.fails("R06", 6)

    def test_duration(self):
        self.change(6, "가입 후 7일", "추후 결정")
        self.fails("R06", 6)

    def test_failure_threshold(self):
        self.change(6, "20% 미만", "저조")
        self.fails("R06", 6)


if __name__ == "__main__":
    unittest.main()
