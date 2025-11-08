"""
ABC 분석 레포트 및 매출 활성화 전략 생성 모듈
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from datetime import datetime
import io


class ReportGenerator:
    """레포트 생성 클래스"""

    def __init__(self, abc_result: pd.DataFrame,
                 monthly_trend: pd.DataFrame = None,
                 category_analysis: pd.DataFrame = None,
                 growth_analysis: Dict = None):
        """
        Args:
            abc_result: ABC 분석 결과
            monthly_trend: 월별 추이 데이터
            category_analysis: 카테고리 분석 결과
            growth_analysis: 성장/하락 분석 결과
        """
        self.abc_result = abc_result
        self.monthly_trend = monthly_trend
        self.category_analysis = category_analysis
        self.growth_analysis = growth_analysis

    def generate_executive_summary(self) -> str:
        """경영진 요약 보고서를 생성합니다."""

        summary = []
        summary.append("=" * 60)
        summary.append("ABC 분석 종합 보고서")
        summary.append("=" * 60)
        summary.append(f"\n분석 일자: {datetime.now().strftime('%Y년 %m월 %d일')}\n")

        # 1. ABC 등급 요약
        summary.append("\n[1] ABC 등급 분석 요약")
        summary.append("-" * 60)

        for grade in ['A', 'B', 'C']:
            grade_data = self.abc_result[self.abc_result['ABC등급'] == grade]
            product_count = len(grade_data)
            product_ratio = product_count / len(self.abc_result) * 100
            sales_ratio = grade_data['매출액_비율'].sum()

            summary.append(f"\n{grade}등급:")
            summary.append(f"  - 상품 수: {product_count}개 ({product_ratio:.1f}%)")
            summary.append(f"  - 매출 비중: {sales_ratio:.1f}%")

            if grade == 'A':
                summary.append(f"  - 핵심 전략: 집중 관리 및 마케팅 투자")
            elif grade == 'B':
                summary.append(f"  - 핵심 전략: A등급 전환 노력 필요")
            else:
                summary.append(f"  - 핵심 전략: 재고 최적화 및 단종 검토")

        # 2. 월별 매출 추이
        if self.monthly_trend is not None and len(self.monthly_trend) > 0:
            summary.append("\n\n[2] 월별 매출 추이")
            summary.append("-" * 60)

            latest_month = self.monthly_trend.iloc[-1]
            previous_month = self.monthly_trend.iloc[-2] if len(self.monthly_trend) > 1 else None

            summary.append(f"\n최근 월({latest_month['년월']}): {latest_month['매출액']:,.0f}원")

            if previous_month is not None:
                growth = latest_month['매출_증감률']
                trend = "증가" if growth > 0 else "감소"
                summary.append(f"전월 대비: {abs(growth):.1f}% {trend}")

        # 3. 카테고리 분석
        if self.category_analysis is not None:
            summary.append("\n\n[3] 카테고리별 매출 분석")
            summary.append("-" * 60)

            top_categories = self.category_analysis.head(3)
            for idx, row in top_categories.iterrows():
                summary.append(f"\n{row['카테고리']}: {row['매출액']:,.0f}원 ({row['매출_비율']:.1f}%)")

        # 4. 성장/하락 상품
        if self.growth_analysis:
            summary.append("\n\n[4] 주요 성장/하락 상품")
            summary.append("-" * 60)

            if self.growth_analysis.get('성장') is not None:
                summary.append("\n▲ TOP 3 성장 상품:")
                for idx, row in self.growth_analysis['성장'].head(3).iterrows():
                    summary.append(f"  • {row['상품명']}: +{row['증감률']:.1f}%")

            if self.growth_analysis.get('하락') is not None:
                summary.append("\n▼ TOP 3 하락 상품:")
                for idx, row in self.growth_analysis['하락'].head(3).iterrows():
                    summary.append(f"  • {row['상품명']}: {row['증감률']:.1f}%")

        return "\n".join(summary)

    def generate_sales_strategy(self) -> str:
        """매출 활성화 전략을 생성합니다."""

        strategy = []
        strategy.append("\n" + "=" * 60)
        strategy.append("매출 활성화 종합 전략")
        strategy.append("=" * 60)

        # A등급 상품 전략
        a_products = self.abc_result[self.abc_result['ABC등급'] == 'A']

        strategy.append("\n\n[전략 1] A등급 상품 집중 관리 (핵심 매출원)")
        strategy.append("-" * 60)
        strategy.append(f"\n대상 상품: {len(a_products)}개 (전체 매출의 {a_products['매출액_비율'].sum():.1f}%)")
        strategy.append("\n실행 방안:")
        strategy.append("  1. 재고 확보: 품절 방지를 위한 안전 재고 유지")
        strategy.append("  2. 프로모션 강화:")
        strategy.append("     - 전단지/온라인 배너 우선 노출")
        strategy.append("     - 번들 상품 구성 (A등급 + B/C등급)")
        strategy.append("  3. 가격 전략:")
        strategy.append("     - 경쟁사 가격 모니터링 강화")
        strategy.append("     - 적정 마진 유지하며 가격 경쟁력 확보")
        strategy.append("  4. 진열 위치: 매장 내 골든존 배치")

        # B등급 상품 전략
        b_products = self.abc_result[self.abc_result['ABC등급'] == 'B']

        strategy.append("\n\n[전략 2] B등급 상품 A등급 전환 전략")
        strategy.append("-" * 60)
        strategy.append(f"\n대상 상품: {len(b_products)}개 (전체 매출의 {b_products['매출액_비율'].sum():.1f}%)")
        strategy.append("\n실행 방안:")
        strategy.append("  1. 판촉 활동:")
        strategy.append("     - 1+1, 2+1 등 구매 유도 프로모션")
        strategy.append("     - 할인 쿠폰 발행")
        strategy.append("  2. 교차 판매:")
        strategy.append("     - A등급 상품 구매 시 B등급 추천")
        strategy.append("     - 세트 상품 구성")
        strategy.append("  3. 고객 피드백 수집 및 상품 개선")
        strategy.append("  4. SNS/온라인 마케팅 강화")

        # C등급 상품 전략
        c_products = self.abc_result[self.abc_result['ABC등급'] == 'C']

        strategy.append("\n\n[전략 3] C등급 상품 최적화 전략")
        strategy.append("-" * 60)
        strategy.append(f"\n대상 상품: {len(c_products)}개 (전체 매출의 {c_products['매출액_비율'].sum():.1f}%)")
        strategy.append("\n실행 방안:")
        strategy.append("  1. 재고 관리:")
        strategy.append("     - 최소 재고 유지")
        strategy.append("     - 발주 주기 연장")
        strategy.append("  2. 단종 검토:")
        strategy.append("     - 6개월 이상 저조한 상품은 단종 고려")
        strategy.append("     - 대체 상품 발굴")
        strategy.append("  3. 재고 소진 프로모션:")
        strategy.append("     - 파격 할인 (30~50%)")
        strategy.append("     - 덤 증정 이벤트")
        strategy.append("  4. 틈새 시장 공략:")
        strategy.append("     - 특정 고객층 타겟팅")

        # 성장 상품 기반 전략
        if self.growth_analysis and self.growth_analysis.get('성장') is not None:
            strategy.append("\n\n[전략 4] 성장 상품 집중 육성")
            strategy.append("-" * 60)

            top_growth = self.growth_analysis['성장'].head(5)
            strategy.append("\n주요 성장 상품:")
            for idx, row in top_growth.iterrows():
                strategy.append(f"  • {row['상품명']} (성장률: +{row['증감률']:.1f}%)")

            strategy.append("\n실행 방안:")
            strategy.append("  1. 재고 증량: 성장세 지속을 위한 충분한 재고 확보")
            strategy.append("  2. 마케팅 투자 확대")
            strategy.append("  3. 연관 상품 라인업 확대")
            strategy.append("  4. 프리미엄 포지셔닝 검토")

        # 하락 상품 기반 전략
        if self.growth_analysis and self.growth_analysis.get('하락') is not None:
            strategy.append("\n\n[전략 5] 하락 상품 회복 전략")
            strategy.append("-" * 60)

            top_decline = self.growth_analysis['하락'].head(5)
            strategy.append("\n주요 하락 상품:")
            for idx, row in top_decline.iterrows():
                strategy.append(f"  • {row['상품명']} (하락률: {row['증감률']:.1f}%)")

            strategy.append("\n실행 방안:")
            strategy.append("  1. 원인 분석:")
            strategy.append("     - 경쟁 제품 출시")
            strategy.append("     - 가격 경쟁력 저하")
            strategy.append("     - 상품 품질 이슈")
            strategy.append("     - 시장 트렌드 변화")
            strategy.append("  2. 회복 조치:")
            strategy.append("     - 가격 재조정")
            strategy.append("     - 리뉴얼 검토")
            strategy.append("     - 타겟 고객 재설정")
            strategy.append("  3. 빠른 의사결정: 3개월 내 회복 안 되면 단종")

        # 계절성 활용 전략
        strategy.append("\n\n[전략 6] 시즌별 프로모션 전략")
        strategy.append("-" * 60)
        strategy.append("\n1. 성수기 대비:")
        strategy.append("   - 2개월 전 재고 확보")
        strategy.append("   - 시즌 상품 집중 마케팅")
        strategy.append("\n2. 비수기 활성화:")
        strategy.append("   - 비수기 특별 할인")
        strategy.append("   - 새로운 수요 창출 이벤트")

        # 종합 실행 타임라인
        strategy.append("\n\n[실행 타임라인]")
        strategy.append("-" * 60)
        strategy.append("\n즉시 실행 (1주 이내):")
        strategy.append("  □ A등급 상품 재고 점검 및 발주")
        strategy.append("  □ 전단지/배너에 A등급 상품 우선 배치")
        strategy.append("  □ C등급 저성과 상품 단종 검토 시작")
        strategy.append("\n1개월 내:")
        strategy.append("  □ B등급 상품 프로모션 기획 및 실행")
        strategy.append("  □ 성장 상품 추가 발주 및 마케팅")
        strategy.append("  □ 하락 상품 원인 분석 완료")
        strategy.append("\n3개월 내:")
        strategy.append("  □ 전략 실행 결과 모니터링")
        strategy.append("  □ ABC 재분석 및 전략 수정")
        strategy.append("  □ 신규 상품 라인업 검토")

        # KPI 및 목표
        strategy.append("\n\n[핵심 성과 지표 (KPI)]")
        strategy.append("-" * 60)
        strategy.append("\n1. 매출 성장률: 전월 대비 +5% 이상")
        strategy.append("2. A등급 상품 매출 비중: 70% 이상 유지")
        strategy.append("3. B등급→A등급 전환: 분기당 2개 이상")
        strategy.append("4. 재고 회전율: 20% 개선")
        strategy.append("5. 품절률: 5% 이하 유지")

        return "\n".join(strategy)

    def generate_product_recommendations(self, top_n: int = 10) -> pd.DataFrame:
        """전단상품 추천 목록을 생성합니다."""

        a_products = self.abc_result[self.abc_result['ABC등급'] == 'A'].copy()

        # 추천 우선순위 점수 계산
        a_products['추천_우선순위'] = a_products['매출액_비율']

        # 성장 상품이면 가산점
        if self.growth_analysis and self.growth_analysis.get('성장') is not None:
            growth_products = self.growth_analysis['성장']['상품명'].tolist()
            product_name_col = a_products.columns[1]  # 상품명 컬럼
            a_products.loc[
                a_products[product_name_col].isin(growth_products),
                '추천_우선순위'
            ] *= 1.2

        # 정렬
        recommendations = a_products.sort_values('추천_우선순위', ascending=False).head(top_n)

        # 추천 사유 추가
        recommendations['추천_사유'] = '핵심 매출 상품 (A등급)'

        if self.growth_analysis and self.growth_analysis.get('성장') is not None:
            growth_products = self.growth_analysis['성장']['상품명'].tolist()
            product_name_col = recommendations.columns[1]
            mask = recommendations[product_name_col].isin(growth_products)
            recommendations.loc[mask, '추천_사유'] = '핵심 매출 + 성장세 (A등급)'

        return recommendations

    def save_full_report(self, output_file: str):
        """전체 레포트를 엑셀 파일로 저장합니다."""

        with pd.ExcelWriter(output_file, engine='xlsxwriter') as writer:
            workbook = writer.book

            # 포맷 정의
            title_format = workbook.add_format({
                'bold': True,
                'font_size': 14,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'align': 'center',
                'valign': 'vcenter'
            })

            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#D9E1F2',
                'border': 1
            })

            # 1. 요약 보고서
            summary_text = self.generate_executive_summary()
            summary_df = pd.DataFrame({'보고서': [summary_text]})
            summary_df.to_excel(writer, sheet_name='경영진_요약', index=False)

            # 2. 전략 보고서
            strategy_text = self.generate_sales_strategy()
            strategy_df = pd.DataFrame({'전략': [strategy_text]})
            strategy_df.to_excel(writer, sheet_name='매출활성화_전략', index=False)

            # 3. ABC 분석 결과
            self.abc_result.to_excel(writer, sheet_name='ABC분석_상세', index=False)

            # 4. 전단상품 추천
            recommendations = self.generate_product_recommendations()
            recommendations.to_excel(writer, sheet_name='전단상품_추천', index=False)

            # 5. 월별 추이
            if self.monthly_trend is not None:
                self.monthly_trend.to_excel(writer, sheet_name='월별_매출추이', index=False)

            # 6. 카테고리 분석
            if self.category_analysis is not None:
                self.category_analysis.to_excel(writer, sheet_name='카테고리_분석', index=False)

            # 7. 성장/하락 상품
            if self.growth_analysis:
                if self.growth_analysis.get('성장') is not None:
                    self.growth_analysis['성장'].to_excel(writer, sheet_name='성장_상품', index=False)
                if self.growth_analysis.get('하락') is not None:
                    self.growth_analysis['하락'].to_excel(writer, sheet_name='하락_상품', index=False)

        print(f"전체 레포트가 저장되었습니다: {output_file}")


if __name__ == "__main__":
    print("레포트 생성 모듈이 로드되었습니다.")
