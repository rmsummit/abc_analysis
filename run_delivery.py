"""고객 매출 엑셀을 검증하고 납품용 ABC 진단 파일을 생성한다."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from abc_analyzer import ABCAnalyzer


def build_action_plan(result: pd.DataFrame) -> pd.DataFrame:
    grade_sales = result.groupby("ABC등급")["매출액_비율"].sum()
    return pd.DataFrame(
        [
            ["1~3일", "기준 확정", "매출·수량 단위와 분석기간 확인", "계산 검산 승인"],
            ["4~7일", "A등급 보호", "결품·진열·발주 우선 점검", "결품 상품 목록"],
            ["8~14일", "B등급 실험", "연관구매 또는 묶음행사 3종 실행", "행사 전후 매출"],
            ["15~21일", "C등급 검증", "재고·이익·전략상품 여부 확인", "검토 상품 20개"],
            [
                "22~30일",
                "다음 달 결정",
                f"A {grade_sales.get('A', 0):.1f}% / B {grade_sales.get('B', 0):.1f}% / "
                f"C {grade_sales.get('C', 0):.1f}% 결과로 확대·수정·중단 결정",
                "월간 실행안",
            ],
        ],
        columns=["기간", "목표", "실행", "완료기준"],
    )


def create_delivery(
    input_file: str,
    output_file: str,
    product_col: str = "상품명",
    sales_col: str = "매출액",
    quantity_col: str = "판매수량",
    a_threshold: float = 0.7,
    b_threshold: float = 0.9,
) -> Path:
    analyzer = ABCAnalyzer(input_file)
    raw = analyzer.load_excel()
    result = analyzer.analyze(
        product_col=product_col,
        sales_col=sales_col,
        quantity_col=quantity_col,
        a_threshold=a_threshold,
        b_threshold=b_threshold,
    )

    summary = pd.DataFrame(analyzer.get_summary()).T.reset_index(names="등급")
    summary["검증메모"] = summary["등급"].map(
        {
            "A": "결품 방지와 핵심 진열을 우선 점검",
            "B": "4주 판촉 실험 후 A 전환 여부 판단",
            "C": "재고·이익·전략상품 확인 전 일괄 단종 금지",
        }
    )
    validation = pd.DataFrame(
        [
            ["입력 행 수", len(raw), "원본 시트 기준"],
            ["집계 상품 수", len(result), "동일 상품명은 합산"],
            ["총매출", result[sales_col].sum(), "0보다 큰 숫자만 허용"],
            ["ABC 기준", f"A {a_threshold:.0%} / B {b_threshold:.0%}", "누적매출 기준"],
            ["한계", "원가·재고 미입력 시 수익성·회전율 판단 제외", "추정값을 확정값으로 표시하지 않음"],
        ],
        columns=["항목", "결과", "판정기준"],
    )

    destination = Path(output_file)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(destination, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="경영요약", index=False)
        result.to_excel(writer, sheet_name="ABC상세", index=False)
        build_action_plan(result).to_excel(writer, sheet_name="30일실행계획", index=False)
        validation.to_excel(writer, sheet_name="검증및한계", index=False)

        for sheet in writer.book.worksheets:
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for cell in sheet[1]:
                cell.fill = PatternFill("solid", fgColor="1B365D")
                cell.font = Font(color="FFFFFF", bold=True)
                cell.alignment = Alignment(horizontal="center")
            for column in sheet.columns:
                width = min(max(len(str(cell.value or "")) for cell in column) + 2, 48)
                sheet.column_dimensions[get_column_letter(column[0].column)].width = width

        for cell in writer.book["경영요약"]["D"][1:]:
            cell.number_format = '#,##0"원"'
        abc_sheet = writer.book["ABC상세"]
        for cell in abc_sheet["C"][1:]:
            cell.number_format = '#,##0"원"'
        for cell in abc_sheet["D"][1:]:
            cell.number_format = '#,##0"개"'
        for cell in abc_sheet["E"][1:]:
            cell.number_format = '0.00"%"'
        for cell in abc_sheet["F"][1:]:
            cell.number_format = "0.0%"
        writer.book["검증및한계"]["B4"].number_format = '#,##0"원"'

    return destination


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="고객용 ABC 매출진단 납품파일 생성")
    parser.add_argument("input", help="입력 Excel 파일")
    parser.add_argument("-o", "--output", default="납품용_ABC매출진단.xlsx")
    parser.add_argument("--product-col", default="상품명")
    parser.add_argument("--sales-col", default="매출액")
    parser.add_argument("--quantity-col", default="판매수량")
    parser.add_argument("--a-threshold", type=float, default=0.7)
    parser.add_argument("--b-threshold", type=float, default=0.9)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    saved = create_delivery(
        args.input,
        args.output,
        args.product_col,
        args.sales_col,
        args.quantity_col,
        args.a_threshold,
        args.b_threshold,
    )
    print(f"납품파일 생성 완료: {saved.resolve()}")
