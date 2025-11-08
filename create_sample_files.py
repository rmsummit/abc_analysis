"""
웹 애플리케이션용 샘플 파일 생성 스크립트
상품 마스터와 월별 매출 데이터를 별도 파일로 생성합니다.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def create_product_master():
    """상품 마스터 파일을 생성합니다."""

    products = [
        # 전자기기
        {'상품코드': 'P001', '상품명': '무선 이어폰', '카테고리': '전자기기', '단가': 89000},
        {'상품코드': 'P002', '상품명': '스마트폰 케이스', '카테고리': '전자기기', '단가': 25000},
        {'상품코드': 'P003', '상품명': '보조배터리', '카테고리': '전자기기', '단가': 45000},
        {'상품코드': 'P004', '상품명': '블루투스 스피커', '카테고리': '전자기기', '단가': 120000},
        {'상품코드': 'P005', '상품명': '휴대폰 거치대', '카테고리': '전자기기', '단가': 15000},
        {'상품코드': 'P006', '상품명': '충전 케이블', '카테고리': '전자기기', '단가': 12000},
        {'상품코드': 'P007', '상품명': '화면보호필름', '카테고리': '전자기기', '단가': 18000},
        {'상품코드': 'P008', '상품명': '셀카봉', '카테고리': '전자기기', '단가': 22000},
        {'상품코드': 'P009', '상품명': '차량용 충전기', '카테고리': '전자기기', '단가': 28000},
        {'상품코드': 'P010', '상품명': '이어폰 케이스', '카테고리': '전자기기', '단가': 9000},

        # 패션
        {'상품코드': 'P011', '상품명': '운동화', '카테고리': '패션', '단가': 89000},
        {'상품코드': 'P012', '상품명': '티셔츠', '카테고리': '패션', '단가': 25000},
        {'상품코드': 'P013', '상품명': '청바지', '카테고리': '패션', '단가': 65000},
        {'상품코드': 'P014', '상품명': '모자', '카테고리': '패션', '단가': 18000},
        {'상품코드': 'P015', '상품명': '양말', '카테고리': '패션', '단가': 5000},
        {'상품코드': 'P016', '상품명': '가방', '카테고리': '패션', '단가': 120000},
        {'상품코드': 'P017', '상품명': '지갑', '카테고리': '패션', '단가': 45000},
        {'상품코드': 'P018', '상품명': '벨트', '카테고리': '패션', '단가': 28000},
        {'상품코드': 'P019', '상품명': '선글라스', '카테고리': '패션', '단가': 55000},
        {'상품코드': 'P020', '상품명': '시계', '카테고리': '패션', '단가': 150000},

        # 생활용품
        {'상품코드': 'P021', '상품명': '텀블러', '카테고리': '생활용품', '단가': 22000},
        {'상품코드': 'P022', '상품명': '우산', '카테고리': '생활용품', '단가': 18000},
        {'상품코드': 'P023', '상품명': '마스크', '카테고리': '생활용품', '단가': 1500},
        {'상품코드': 'P024', '상품명': '손소독제', '카테고리': '생활용품', '단가': 5000},
        {'상품코드': 'P025', '상품명': '물티슈', '카테고리': '생활용품', '단가': 8000},

        # 문구
        {'상품코드': 'P026', '상품명': '노트', '카테고리': '문구', '단가': 3000},
        {'상품코드': 'P027', '상품명': '볼펜', '카테고리': '문구', '단가': 1000},
        {'상품코드': 'P028', '상품명': '형광펜', '카테고리': '문구', '단가': 2000},
        {'상품코드': 'P029', '상품명': '포스트잇', '카테고리': '문구', '단가': 3500},
        {'상품코드': 'P030', '상품명': '파일', '카테고리': '문구', '단가': 2500},

        # 식품
        {'상품코드': 'P031', '상품명': '커피', '카테고리': '식품', '단가': 15000},
        {'상품코드': 'P032', '상품명': '녹차', '카테고리': '식품', '단가': 12000},
        {'상품코드': 'P033', '상품명': '과자', '카테고리': '식품', '단가': 4000},
        {'상품코드': 'P034', '상품명': '초콜릿', '카테고리': '식품', '단가': 6000},
        {'상품코드': 'P035', '상품명': '젤리', '카테고리': '식품', '단가': 3000},

        # 뷰티
        {'상품코드': 'P036', '상품명': '샴푸', '카테고리': '뷰티', '단가': 18000},
        {'상품코드': 'P037', '상품명': '바디워시', '카테고리': '뷰티', '단가': 15000},
        {'상품코드': 'P038', '상품명': '치약', '카테고리': '뷰티', '단가': 5000},
        {'상품코드': 'P039', '상품명': '칫솔', '카테고리': '뷰티', '단가': 3000},
        {'상품코드': 'P040', '상품명': '수건', '카테고리': '뷰티', '단가': 12000},
    ]

    df = pd.DataFrame(products)
    output_file = '샘플_상품마스터.xlsx'
    df.to_excel(output_file, index=False)

    print(f"✓ 상품 마스터 파일 생성 완료: {output_file}")
    print(f"  - 총 {len(df)}개 상품")
    print(f"  - 카테고리: {df['카테고리'].unique().tolist()}")

    return df


def create_monthly_sales(product_master):
    """월별 매출 데이터를 생성합니다."""

    np.random.seed(42)

    data = []
    products = product_master['상품코드'].tolist()
    prices = dict(zip(product_master['상품코드'], product_master['단가']))

    # 12개월 데이터 생성
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)

    current_date = start_date

    while current_date <= end_date:
        for product_code in products:
            # 상품별로 다른 판매 패턴 적용
            product_idx = int(product_code[1:])

            # A등급 (상위 30%): 높은 판매량
            if product_idx <= 12:
                base_quantity = np.random.randint(100, 300)
                variation = 0.3
            # B등급 (중간 30%): 중간 판매량
            elif product_idx <= 24:
                base_quantity = np.random.randint(30, 100)
                variation = 0.4
            # C등급 (하위 40%): 낮은 판매량
            else:
                base_quantity = np.random.randint(5, 30)
                variation = 0.5

            # 계절성 효과 (일부 상품만)
            month = current_date.month
            seasonal_factor = 1.0

            if product_code in ['P001', 'P004', 'P011', 'P031']:  # 특정 상품은 계절성 있음
                if month in [11, 12, 1, 2]:  # 겨울
                    seasonal_factor = 1.3
                elif month in [6, 7, 8]:  # 여름
                    seasonal_factor = 0.8

            # 트렌드 효과 (일부 상품은 성장/하락)
            months_passed = (current_date - start_date).days / 30
            trend_factor = 1.0

            if product_code in ['P001', 'P003', 'P036']:  # 성장 상품
                trend_factor = 1.0 + (months_passed * 0.03)
            elif product_code in ['P027', 'P028', 'P039']:  # 하락 상품
                trend_factor = 1.0 - (months_passed * 0.02)

            # 최종 판매량 계산
            quantity = int(base_quantity * seasonal_factor * trend_factor *
                          np.random.uniform(1 - variation, 1 + variation))
            quantity = max(0, quantity)  # 음수 방지

            if quantity > 0:
                # 매출액 계산 (단가 x 수량)
                sales = prices[product_code] * quantity

                data.append({
                    '상품코드': product_code,
                    '날짜': current_date.strftime('%Y-%m-%d'),
                    '매출액': sales,
                    '판매수량': quantity
                })

        # 다음 날로 (일별 데이터)
        current_date += timedelta(days=1)

    df = pd.DataFrame(data)
    output_file = '샘플_월별매출.xlsx'
    df.to_excel(output_file, index=False)

    print(f"\n✓ 월별 매출 파일 생성 완료: {output_file}")
    print(f"  - 총 {len(df):,}건 거래")
    print(f"  - 기간: {df['날짜'].min()} ~ {df['날짜'].max()}")
    print(f"  - 총 매출액: {df['매출액'].sum():,.0f}원")
    print(f"  - 총 판매수량: {df['판매수량'].sum():,}개")

    return df


def main():
    """메인 실행 함수"""

    print("=" * 60)
    print("샘플 데이터 파일 생성 중...")
    print("=" * 60)

    # 1. 상품 마스터 생성
    product_master = create_product_master()

    # 2. 월별 매출 생성
    monthly_sales = create_monthly_sales(product_master)

    print("\n" + "=" * 60)
    print("샘플 데이터 생성 완료!")
    print("=" * 60)
    print("\n다음 파일이 생성되었습니다:")
    print("  1. 샘플_상품마스터.xlsx")
    print("  2. 샘플_월별매출.xlsx")
    print("\n이 파일들을 웹 애플리케이션에 업로드하여 테스트할 수 있습니다.")


if __name__ == "__main__":
    main()
