"""
ABC 분석 모듈
엑셀 파일에서 매출 데이터를 읽어 ABC 분석을 수행합니다.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import os


class ABCAnalyzer:
    """ABC 분석을 수행하는 클래스"""

    def __init__(self, excel_file: str = None):
        """
        Args:
            excel_file: 분석할 엑셀 파일 경로
        """
        self.excel_file = excel_file
        self.df = None
        self.result_df = None

    def load_excel(self, excel_file: str = None, sheet_name: str = 0) -> pd.DataFrame:
        """
        엑셀 파일을 읽어옵니다.

        Args:
            excel_file: 엑셀 파일 경로
            sheet_name: 시트 이름 또는 인덱스

        Returns:
            pd.DataFrame: 읽어온 데이터프레임
        """
        if excel_file:
            self.excel_file = excel_file

        if not self.excel_file or not os.path.exists(self.excel_file):
            raise FileNotFoundError(f"엑셀 파일을 찾을 수 없습니다: {self.excel_file}")

        self.df = pd.read_excel(self.excel_file, sheet_name=sheet_name)
        return self.df

    def analyze(self,
                product_col: str = '상품명',
                sales_col: str = '매출액',
                quantity_col: str = '판매수량',
                a_threshold: float = 0.7,
                b_threshold: float = 0.9) -> pd.DataFrame:
        """
        ABC 분석을 수행합니다.

        Args:
            product_col: 상품명 컬럼명
            sales_col: 매출액 컬럼명
            quantity_col: 판매수량 컬럼명
            a_threshold: A등급 임계값 (누적 비율)
            b_threshold: B등급 임계값 (누적 비율)

        Returns:
            pd.DataFrame: ABC 분석 결과
        """
        if self.df is None:
            raise ValueError("먼저 load_excel()을 호출하여 데이터를 로드하세요.")

        required = [product_col, sales_col]
        missing = [col for col in required if col not in self.df.columns]
        if missing:
            raise ValueError(f"필수 컬럼이 없습니다: {', '.join(missing)}")

        if not 0 < a_threshold < b_threshold < 1:
            raise ValueError("ABC 임계값은 0 < A < B < 1 조건을 만족해야 합니다.")

        # 동일 상품이 여러 행에 있으면 먼저 합산한다.
        aggregation = {sales_col: 'sum'}
        if quantity_col in self.df.columns:
            aggregation[quantity_col] = 'sum'
        result = self.df.groupby(product_col, as_index=False, dropna=False).agg(aggregation)

        result[sales_col] = pd.to_numeric(result[sales_col], errors='coerce')
        if result[sales_col].isna().any():
            raise ValueError(f"{sales_col} 컬럼에 숫자가 아닌 값이 있습니다.")
        if (result[sales_col] < 0).any():
            raise ValueError(f"{sales_col} 컬럼에 음수 값이 있습니다.")

        # 매출액 기준으로 내림차순 정렬
        result = result.sort_values(by=sales_col, ascending=False).reset_index(drop=True)

        # 누적 매출액 및 비율 계산
        result['누적_매출액'] = result[sales_col].cumsum()
        total_sales = result[sales_col].sum()
        if total_sales <= 0:
            raise ValueError("총매출액은 0보다 커야 합니다.")
        result['매출액_비율'] = (result[sales_col] / total_sales * 100).round(2)
        result['누적_비율'] = (result['누적_매출액'] / total_sales).round(4)

        # 판매수량이 있는 경우 추가 분석
        if quantity_col in result.columns:
            result[quantity_col] = pd.to_numeric(result[quantity_col], errors='coerce')
            if result[quantity_col].isna().any() or (result[quantity_col] < 0).any():
                raise ValueError(f"{quantity_col} 컬럼은 0 이상의 숫자여야 합니다.")
            total_quantity = result[quantity_col].sum()
            result['수량_비율'] = (
                result[quantity_col] / total_quantity * 100
            ).round(2) if total_quantity > 0 else 0.0

        # 임계값을 처음 넘기는 상품도 앞 등급에 포함한다.
        # 그렇지 않으면 첫 상품 비중이 70%를 넘는 경우 A등급이 0개가 된다.
        result['직전_누적_비율'] = (
            result['누적_매출액'] - result[sales_col]
        ) / total_sales

        def classify_abc(previous_ratio):
            if previous_ratio < a_threshold:
                return 'A'
            elif previous_ratio < b_threshold:
                return 'B'
            else:
                return 'C'

        result['ABC등급'] = result['직전_누적_비율'].apply(classify_abc)

        # 순위 추가
        result['순위'] = range(1, len(result) + 1)

        # 컬럼 순서 조정
        cols = ['순위', product_col, sales_col]
        if quantity_col in result.columns:
            cols.append(quantity_col)
        cols.extend(['매출액_비율', '누적_비율', 'ABC등급'])

        self.result_df = result[cols]
        return self.result_df

    def get_summary(self) -> Dict[str, any]:
        """
        ABC 분석 요약 정보를 반환합니다.

        Returns:
            Dict: 등급별 통계 정보
        """
        if self.result_df is None:
            raise ValueError("먼저 analyze()를 호출하여 분석을 수행하세요.")

        summary = {}
        for grade in ['A', 'B', 'C']:
            grade_data = self.result_df[self.result_df['ABC등급'] == grade]
            summary[grade] = {
                '상품수': len(grade_data),
                '상품비율': f"{len(grade_data) / len(self.result_df) * 100:.2f}%",
                '매출액': grade_data.iloc[:, 2].sum(),  # 매출액 컬럼
                '매출비율': f"{grade_data['매출액_비율'].sum():.2f}%"
            }

        return summary

    def save_result(self, output_file: str):
        """
        분석 결과를 엑셀 파일로 저장합니다.

        Args:
            output_file: 저장할 파일 경로
        """
        if self.result_df is None:
            raise ValueError("먼저 analyze()를 호출하여 분석을 수행하세요.")

        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # 분석 결과 시트
            self.result_df.to_excel(writer, sheet_name='ABC분석결과', index=False)

            # 요약 시트
            summary = self.get_summary()
            summary_df = pd.DataFrame(summary).T
            summary_df.to_excel(writer, sheet_name='요약')

        print(f"분석 결과가 저장되었습니다: {output_file}")

    def get_top_products(self, n: int = 10, grade: str = None) -> pd.DataFrame:
        """
        상위 N개 상품을 반환합니다.

        Args:
            n: 반환할 상품 수
            grade: 특정 등급만 필터링 (A, B, C)

        Returns:
            pd.DataFrame: 상위 상품 목록
        """
        if self.result_df is None:
            raise ValueError("먼저 analyze()를 호출하여 분석을 수행하세요.")

        df = self.result_df
        if grade:
            df = df[df['ABC등급'] == grade]

        return df.head(n)


if __name__ == "__main__":
    # 테스트 코드
    print("ABC Analyzer 모듈이 로드되었습니다.")
