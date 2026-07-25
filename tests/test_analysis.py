import pandas as pd
import tempfile
import unittest
from pathlib import Path

from abc_analyzer import ABCAnalyzer
from monthly_sales_analyzer import MonthlySalesAnalyzer
from run_delivery import create_delivery


class AnalysisTests(unittest.TestCase):
    def test_abc_aggregates_duplicates_and_includes_crossing_item(self):
        analyzer = ABCAnalyzer()
        analyzer.df = pd.DataFrame(
            {
                "상품명": ["A", "A", "B", "C"],
                "매출액": [400, 350, 150, 100],
                "판매수량": [4, 3, 2, 1],
            }
        )

        result = analyzer.analyze()

        self.assertEqual(result["상품명"].tolist(), ["A", "B", "C"])
        self.assertEqual(result.loc[0, "매출액"], 750)
        self.assertEqual(result.loc[0, "판매수량"], 7)
        self.assertEqual(result.loc[0, "ABC등급"], "A")
        self.assertEqual(result.loc[1, "ABC등급"], "B")

    def test_abc_rejects_zero_total_sales(self):
        analyzer = ABCAnalyzer()
        analyzer.df = pd.DataFrame({"상품명": ["A"], "매출액": [0]})

        with self.assertRaisesRegex(ValueError, "총매출액"):
            analyzer.analyze()

    def test_growth_handles_new_and_discontinued_products(self):
        analyzer = MonthlySalesAnalyzer()
        product_master = pd.DataFrame(
            {
                "상품코드": ["A", "B", "C"],
                "상품명": ["기존", "신규", "단종"],
                "카테고리": ["식품", "식품", "생활"],
            }
        )
        sales = pd.DataFrame(
            {
                "상품코드": ["A", "C", "A", "B"],
                "날짜": ["2026-01-01", "2026-01-01", "2026-02-01", "2026-02-01"],
                "매출액": [100, 50, 150, 80],
                "판매수량": [1, 1, 2, 1],
            }
        )

        analyzer.load_product_master(product_master)
        analyzer.load_monthly_sales(sales)
        analyzer.merge_data()
        result = analyzer.get_growth_products(10)
        combined = pd.concat([result["성장"], result["하락"]]).drop_duplicates("상품코드")

        new_product = combined.set_index("상품코드").loc["B"]
        discontinued = combined.set_index("상품코드").loc["C"]
        self.assertTrue(bool(new_product["신규상품"]))
        self.assertEqual(new_product["이전_매출"], 0)
        self.assertEqual(discontinued["증감률"], -100)

    def test_delivery_workbook_is_created_with_required_sheets(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "sales.xlsx"
            destination = Path(directory) / "delivery.xlsx"
            pd.DataFrame(
                {
                    "상품명": ["가", "나", "다"],
                    "매출액": [700, 200, 100],
                    "판매수량": [70, 20, 10],
                }
            ).to_excel(source, index=False)

            create_delivery(str(source), str(destination))

            self.assertTrue(destination.exists())
            self.assertEqual(
                pd.ExcelFile(destination).sheet_names,
                ["경영요약", "ABC상세", "30일실행계획", "검증및한계"],
            )


if __name__ == "__main__":
    unittest.main()
