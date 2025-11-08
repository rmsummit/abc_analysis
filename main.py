"""
ABC 분석 및 전단상품 추천 메인 애플리케이션
"""

import os
import sys
import json
import pandas as pd
from typing import List, Dict, Optional
from abc_analyzer import ABCAnalyzer
from naver_api import NaverAPIManager


class PromoProductRecommender:
    """전단상품 추천 시스템"""

    def __init__(self, config_file: str = "config.json"):
        """
        Args:
            config_file: 설정 파일 경로
        """
        self.config = self._load_config(config_file)
        self.abc_analyzer = ABCAnalyzer()
        self.naver_api = None

        # 네이버 API 초기화
        if self.config.get('naver_api'):
            self.naver_api = NaverAPIManager(
                client_id=self.config['naver_api'].get('client_id', ''),
                client_secret=self.config['naver_api'].get('client_secret', '')
            )

    def _load_config(self, config_file: str) -> Dict:
        """설정 파일을 로드합니다."""
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 기본 설정 생성
            default_config = {
                "naver_api": {
                    "client_id": "",
                    "client_secret": ""
                },
                "abc_analysis": {
                    "a_threshold": 0.7,
                    "b_threshold": 0.9
                },
                "recommendation": {
                    "trend_weight": 0.4,
                    "sales_weight": 0.6,
                    "min_trend_score": 50
                }
            }
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, ensure_ascii=False, indent=2)
            print(f"기본 설정 파일이 생성되었습니다: {config_file}")
            print("네이버 API 키를 설정해주세요.")
            return default_config

    def analyze_sales_data(self,
                          excel_file: str,
                          product_col: str = '상품명',
                          sales_col: str = '매출액',
                          quantity_col: str = '판매수량') -> pd.DataFrame:
        """
        매출 데이터를 분석합니다.

        Args:
            excel_file: 엑셀 파일 경로
            product_col: 상품명 컬럼
            sales_col: 매출액 컬럼
            quantity_col: 판매수량 컬럼

        Returns:
            pd.DataFrame: ABC 분석 결과
        """
        print(f"\n[1] 엑셀 파일 분석 중: {excel_file}")
        self.abc_analyzer.load_excel(excel_file)

        abc_config = self.config.get('abc_analysis', {})
        result = self.abc_analyzer.analyze(
            product_col=product_col,
            sales_col=sales_col,
            quantity_col=quantity_col,
            a_threshold=abc_config.get('a_threshold', 0.7),
            b_threshold=abc_config.get('b_threshold', 0.9)
        )

        # 요약 정보 출력
        summary = self.abc_analyzer.get_summary()
        print("\n=== ABC 분석 요약 ===")
        for grade, info in summary.items():
            print(f"{grade}등급: {info['상품수']}개 ({info['상품비율']}) - "
                  f"매출비율: {info['매출비율']}")

        return result

    def get_trend_analysis(self, keywords: List[str], days: int = 30) -> Dict:
        """
        네이버 트렌드 분석을 수행합니다.

        Args:
            keywords: 검색할 키워드 리스트
            days: 분석 기간

        Returns:
            Dict: 트렌드 분석 결과
        """
        if not self.naver_api:
            print("\n[경고] 네이버 API가 설정되지 않았습니다.")
            print("config.json 파일에 API 키를 입력해주세요.")
            return None

        print(f"\n[2] 네이버 트렌드 분석 중: {', '.join(keywords)}")
        analysis = self.naver_api.get_comprehensive_analysis(keywords, days)

        if analysis and analysis.get('트렌드_분석'):
            print("\n=== 트렌드 분석 결과 ===")
            for keyword, stats in analysis['트렌드_분석'].items():
                print(f"{keyword}: 평균 {stats['평균']:.1f}, "
                      f"최근 {stats['최근값']}, 추세 {stats['추세']}")

        return analysis

    def recommend_promo_products(self,
                                abc_result: pd.DataFrame,
                                trend_analysis: Optional[Dict] = None,
                                top_n: int = 10) -> pd.DataFrame:
        """
        전단상품을 추천합니다.

        Args:
            abc_result: ABC 분석 결과
            trend_analysis: 트렌드 분석 결과
            top_n: 추천할 상품 수

        Returns:
            pd.DataFrame: 추천 상품 목록
        """
        print(f"\n[3] 전단상품 추천 중 (상위 {top_n}개)")

        # A등급 상품 필터링
        a_grade_products = abc_result[abc_result['ABC등급'] == 'A'].copy()

        # 추천 점수 계산
        config = self.config.get('recommendation', {})
        sales_weight = config.get('sales_weight', 0.6)
        trend_weight = config.get('trend_weight', 0.4)

        # 매출 점수 (정규화)
        max_sales = a_grade_products.iloc[:, 2].max()  # 매출액 컬럼
        a_grade_products['매출_점수'] = (
            a_grade_products.iloc[:, 2] / max_sales * 100
        )

        # 트렌드 점수 추가
        a_grade_products['트렌드_점수'] = 50  # 기본값

        if trend_analysis and trend_analysis.get('트렌드_분석'):
            product_col = a_grade_products.columns[1]  # 상품명 컬럼

            for idx, row in a_grade_products.iterrows():
                product_name = row[product_col]

                # 상품명과 매칭되는 키워드 찾기
                for keyword, stats in trend_analysis['트렌드_분석'].items():
                    if keyword in product_name or product_name in keyword:
                        a_grade_products.at[idx, '트렌드_점수'] = stats['최근값']
                        a_grade_products.at[idx, '트렌드_추세'] = stats['추세']
                        break

        # 최종 추천 점수 계산
        a_grade_products['추천_점수'] = (
            a_grade_products['매출_점수'] * sales_weight +
            a_grade_products['트렌드_점수'] * trend_weight
        ).round(2)

        # 추천 점수 기준으로 정렬
        recommendations = a_grade_products.sort_values(
            by='추천_점수',
            ascending=False
        ).head(top_n)

        # 결과 컬럼 선택
        result_cols = [col for col in recommendations.columns if col in [
            '순위', recommendations.columns[1], recommendations.columns[2],
            'ABC등급', '매출액_비율', '추천_점수', '트렌드_점수', '트렌드_추세'
        ]]

        return recommendations[result_cols]

    def save_results(self,
                    abc_result: pd.DataFrame,
                    recommendations: pd.DataFrame,
                    trend_products: List[Dict] = None,
                    output_file: str = "analysis_result.xlsx"):
        """
        분석 결과를 저장합니다.

        Args:
            abc_result: ABC 분석 결과
            recommendations: 추천 상품 목록
            trend_products: 트렌드 상품 목록
            output_file: 출력 파일명
        """
        print(f"\n[4] 결과 저장 중: {output_file}")

        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # ABC 분석 결과
            abc_result.to_excel(writer, sheet_name='ABC분석', index=False)

            # 전단상품 추천
            recommendations.to_excel(writer, sheet_name='전단상품추천', index=False)

            # ABC 요약
            summary = self.abc_analyzer.get_summary()
            summary_df = pd.DataFrame(summary).T
            summary_df.to_excel(writer, sheet_name='ABC요약')

            # 트렌드 상품 (있는 경우)
            if trend_products:
                trend_df = pd.DataFrame(trend_products)
                trend_df.to_excel(writer, sheet_name='트렌드상품', index=False)

        print(f"✓ 결과가 저장되었습니다: {output_file}")

    def run(self,
            excel_file: str,
            product_col: str = '상품명',
            sales_col: str = '매출액',
            quantity_col: str = '판매수량',
            keywords: List[str] = None,
            output_file: str = "analysis_result.xlsx"):
        """
        전체 분석 프로세스를 실행합니다.

        Args:
            excel_file: 분석할 엑셀 파일
            product_col: 상품명 컬럼
            sales_col: 매출액 컬럼
            quantity_col: 판매수량 컬럼
            keywords: 트렌드 분석 키워드
            output_file: 결과 파일명
        """
        print("=" * 60)
        print("ABC 분석 및 전단상품 추천 시스템")
        print("=" * 60)

        # 1. ABC 분석
        abc_result = self.analyze_sales_data(
            excel_file, product_col, sales_col, quantity_col
        )

        # 2. 트렌드 분석
        trend_analysis = None
        trend_products = None

        if keywords and self.naver_api:
            trend_analysis = self.get_trend_analysis(keywords)
            if trend_analysis:
                trend_products = trend_analysis.get('인기_상품', [])

        # 3. 전단상품 추천
        recommendations = self.recommend_promo_products(
            abc_result, trend_analysis
        )

        print("\n=== 추천 전단상품 TOP 10 ===")
        print(recommendations.to_string(index=False))

        # 4. 결과 저장
        self.save_results(
            abc_result,
            recommendations,
            trend_products,
            output_file
        )

        print("\n" + "=" * 60)
        print("분석이 완료되었습니다!")
        print("=" * 60)


def main():
    """메인 함수"""
    import argparse

    parser = argparse.ArgumentParser(
        description='ABC 분석 및 전단상품 추천 시스템'
    )
    parser.add_argument(
        'excel_file',
        help='분석할 엑셀 파일 경로'
    )
    parser.add_argument(
        '--product-col',
        default='상품명',
        help='상품명 컬럼명 (기본값: 상품명)'
    )
    parser.add_argument(
        '--sales-col',
        default='매출액',
        help='매출액 컬럼명 (기본값: 매출액)'
    )
    parser.add_argument(
        '--quantity-col',
        default='판매수량',
        help='판매수량 컬럼명 (기본값: 판매수량)'
    )
    parser.add_argument(
        '--keywords',
        nargs='+',
        help='트렌드 분석 키워드 (공백으로 구분)'
    )
    parser.add_argument(
        '--output',
        default='analysis_result.xlsx',
        help='결과 파일명 (기본값: analysis_result.xlsx)'
    )

    args = parser.parse_args()

    # 추천 시스템 실행
    recommender = PromoProductRecommender()
    recommender.run(
        excel_file=args.excel_file,
        product_col=args.product_col,
        sales_col=args.sales_col,
        quantity_col=args.quantity_col,
        keywords=args.keywords,
        output_file=args.output
    )


if __name__ == "__main__":
    main()
