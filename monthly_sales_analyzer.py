"""
월별 매출 데이터 분석 모듈
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime


class MonthlySalesAnalyzer:
    """월별 매출 데이터 분석 클래스"""

    def __init__(self):
        self.product_master = None
        self.monthly_sales = None
        self.merged_data = None

    def load_product_master(self, df: pd.DataFrame,
                           product_code_col: str = '상품코드',
                           product_name_col: str = '상품명',
                           category_col: str = '카테고리') -> pd.DataFrame:
        """
        상품 마스터 데이터를 로드합니다.

        Args:
            df: 상품 마스터 데이터프레임
            product_code_col: 상품코드 컬럼명
            product_name_col: 상품명 컬럼명
            category_col: 카테고리 컬럼명

        Returns:
            pd.DataFrame: 로드된 상품 마스터
        """
        self.product_master = df.copy()

        # 컬럼명 표준화
        rename_dict = {}
        if product_code_col != '상품코드':
            rename_dict[product_code_col] = '상품코드'
        if product_name_col != '상품명':
            rename_dict[product_name_col] = '상품명'
        if category_col in df.columns and category_col != '카테고리':
            rename_dict[category_col] = '카테고리'

        if rename_dict:
            self.product_master.rename(columns=rename_dict, inplace=True)

        return self.product_master

    def load_monthly_sales(self, df: pd.DataFrame,
                          product_code_col: str = '상품코드',
                          date_col: str = '날짜',
                          sales_col: str = '매출액',
                          quantity_col: str = '판매수량') -> pd.DataFrame:
        """
        월별 매출 데이터를 로드합니다.

        Args:
            df: 월별 매출 데이터프레임
            product_code_col: 상품코드 컬럼명
            date_col: 날짜 컬럼명
            sales_col: 매출액 컬럼명
            quantity_col: 판매수량 컬럼명

        Returns:
            pd.DataFrame: 로드된 월별 매출 데이터
        """
        self.monthly_sales = df.copy()

        # 컬럼명 표준화
        rename_dict = {}
        if product_code_col != '상품코드':
            rename_dict[product_code_col] = '상품코드'
        if date_col != '날짜':
            rename_dict[date_col] = '날짜'
        if sales_col != '매출액':
            rename_dict[sales_col] = '매출액'
        if quantity_col in df.columns and quantity_col != '판매수량':
            rename_dict[quantity_col] = '판매수량'

        if rename_dict:
            self.monthly_sales.rename(columns=rename_dict, inplace=True)

        # 날짜 형식 변환
        if '날짜' in self.monthly_sales.columns:
            self.monthly_sales['날짜'] = pd.to_datetime(self.monthly_sales['날짜'])
            self.monthly_sales['년월'] = self.monthly_sales['날짜'].dt.to_period('M')

        return self.monthly_sales

    def merge_data(self) -> pd.DataFrame:
        """
        상품 마스터와 월별 매출 데이터를 병합합니다.

        Returns:
            pd.DataFrame: 병합된 데이터
        """
        if self.product_master is None or self.monthly_sales is None:
            raise ValueError("상품 마스터와 월별 매출 데이터를 먼저 로드하세요.")

        self.merged_data = pd.merge(
            self.monthly_sales,
            self.product_master,
            on='상품코드',
            how='left'
        )

        return self.merged_data

    def aggregate_by_product(self) -> pd.DataFrame:
        """
        상품별로 매출 데이터를 집계합니다.

        Returns:
            pd.DataFrame: 상품별 집계 데이터
        """
        if self.merged_data is None:
            self.merge_data()

        agg_dict = {
            '매출액': 'sum'
        }

        if '판매수량' in self.merged_data.columns:
            agg_dict['판매수량'] = 'sum'

        product_sales = self.merged_data.groupby(['상품코드', '상품명']).agg(agg_dict).reset_index()

        # 카테고리 정보 추가
        if '카테고리' in self.product_master.columns:
            product_sales = pd.merge(
                product_sales,
                self.product_master[['상품코드', '카테고리']],
                on='상품코드',
                how='left'
            )

        return product_sales

    def get_monthly_trend(self) -> pd.DataFrame:
        """
        월별 매출 추이를 반환합니다.

        Returns:
            pd.DataFrame: 월별 매출 추이
        """
        if self.merged_data is None:
            self.merge_data()

        monthly_trend = self.merged_data.groupby('년월').agg({
            '매출액': 'sum',
            '판매수량': 'sum' if '판매수량' in self.merged_data.columns else 'count'
        }).reset_index()

        monthly_trend['년월'] = monthly_trend['년월'].astype(str)

        # 전월 대비 증감률 계산
        monthly_trend['매출_증감률'] = monthly_trend['매출액'].pct_change() * 100
        monthly_trend['매출_증감률'] = monthly_trend['매출_증감률'].fillna(0).round(2)

        return monthly_trend

    def get_category_analysis(self) -> pd.DataFrame:
        """
        카테고리별 분석을 수행합니다.

        Returns:
            pd.DataFrame: 카테고리별 분석 결과
        """
        if self.merged_data is None:
            self.merge_data()

        if '카테고리' not in self.merged_data.columns:
            return None

        category_sales = self.merged_data.groupby('카테고리').agg({
            '매출액': 'sum',
            '판매수량': 'sum' if '판매수량' in self.merged_data.columns else 'count',
            '상품코드': 'nunique'
        }).reset_index()

        category_sales.columns = ['카테고리', '매출액', '판매수량', '상품수']
        category_sales = category_sales.sort_values('매출액', ascending=False)

        # 비율 계산
        total_sales = category_sales['매출액'].sum()
        category_sales['매출_비율'] = (category_sales['매출액'] / total_sales * 100).round(2)

        return category_sales

    def get_growth_products(self, top_n: int = 10) -> Dict[str, pd.DataFrame]:
        """
        성장/하락 상품을 분석합니다.

        Args:
            top_n: 반환할 상품 수

        Returns:
            Dict: 성장 및 하락 상품 목록
        """
        if self.merged_data is None:
            self.merge_data()

        # 최근 3개월과 이전 3개월 비교
        months = sorted(self.merged_data['년월'].unique())

        if len(months) < 2:
            return {'성장': None, '하락': None}

        mid_point = len(months) // 2
        recent_months = months[mid_point:]
        previous_months = months[:mid_point]

        # 최근 매출
        recent_sales = self.merged_data[
            self.merged_data['년월'].isin(recent_months)
        ].groupby('상품코드')['매출액'].sum()

        # 이전 매출
        previous_sales = self.merged_data[
            self.merged_data['년월'].isin(previous_months)
        ].groupby('상품코드')['매출액'].sum()

        # 두 기간에 한 번이라도 등장한 모든 상품을 같은 인덱스로 맞춘다.
        # 신규/단종 상품 때문에 Series 길이가 달라도 안전하게 계산된다.
        all_codes = recent_sales.index.union(previous_sales.index)
        recent_sales = recent_sales.reindex(all_codes, fill_value=0)
        previous_sales = previous_sales.reindex(all_codes, fill_value=0)

        # 이전 매출이 0인 신규 상품은 무한대 대신 별도 신규 여부로 표시한다.
        growth_rate = pd.Series(0.0, index=all_codes)
        comparable = previous_sales > 0
        growth_rate.loc[comparable] = (
            (recent_sales.loc[comparable] - previous_sales.loc[comparable])
            / previous_sales.loc[comparable]
            * 100
        )
        growth_df = pd.DataFrame({
            '상품코드': all_codes,
            '증감률': growth_rate.reindex(all_codes).values,
            '이전_매출': previous_sales.values,
            '최근_매출': recent_sales.values,
            '신규상품': (previous_sales.eq(0) & recent_sales.gt(0)).values
        })

        # 상품명 추가
        growth_df = pd.merge(
            growth_df,
            self.product_master[['상품코드', '상품명']],
            on='상품코드',
            how='left'
        )

        # 성장/하락 상품 분류
        growth_products = growth_df.sort_values('증감률', ascending=False).head(top_n)
        decline_products = growth_df.sort_values('증감률', ascending=True).head(top_n)

        return {
            '성장': growth_products,
            '하락': decline_products
        }

    def get_seasonal_analysis(self) -> pd.DataFrame:
        """
        계절성 분석을 수행합니다.

        Returns:
            pd.DataFrame: 월별 계절성 패턴
        """
        if self.merged_data is None:
            self.merge_data()

        # 월 추출
        self.merged_data['월'] = self.merged_data['날짜'].dt.month

        # 월별 평균 매출
        seasonal = self.merged_data.groupby('월')['매출액'].mean().reset_index()
        seasonal.columns = ['월', '평균_매출']
        seasonal = seasonal.sort_values('월')

        # 계절 구분
        def get_season(month):
            if month in [3, 4, 5]:
                return '봄'
            elif month in [6, 7, 8]:
                return '여름'
            elif month in [9, 10, 11]:
                return '가을'
            else:
                return '겨울'

        seasonal['계절'] = seasonal['월'].apply(get_season)

        return seasonal


if __name__ == "__main__":
    print("월별 매출 분석 모듈이 로드되었습니다.")
