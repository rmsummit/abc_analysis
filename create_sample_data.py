"""
샘플 데이터 생성 스크립트
"""

import pandas as pd
import numpy as np


def create_sample_excel():
    """샘플 엑셀 파일을 생성합니다."""

    # 샘플 상품 데이터
    products = [
        '무선 이어폰', '스마트폰 케이스', '보조배터리', '블루투스 스피커', '휴대폰 거치대',
        '충전 케이블', '화면보호필름', '셀카봉', '차량용 충전기', '이어폰 케이스',
        '태블릿 PC', '노트북 가방', '무선 마우스', '키보드', '웹캠',
        '모니터', 'USB 허브', '외장하드', 'SSD', '메모리카드',
        '운동화', '티셔츠', '청바지', '모자', '양말',
        '가방', '지갑', '벨트', '선글라스', '시계',
        '텀블러', '우산', '마스크', '손소독제', '물티슈',
        '노트', '볼펜', '형광펜', '포스트잇', '파일',
        '커피', '녹차', '과자', '초콜릿', '젤리',
        '샴푸', '바디워시', '치약', '칫솔', '수건'
    ]

    # 파레토 법칙을 반영한 매출 데이터 생성
    np.random.seed(42)
    n_products = len(products)

    # 상위 20%가 80% 매출을 차지하도록 설정
    sales = []
    top_20_count = int(n_products * 0.2)

    # A등급 (상위 20%): 높은 매출
    for i in range(top_20_count):
        sales.append(np.random.randint(5000000, 10000000))

    # B등급 (중간 30%): 중간 매출
    b_count = int(n_products * 0.3)
    for i in range(b_count):
        sales.append(np.random.randint(1000000, 5000000))

    # C등급 (하위 50%): 낮은 매출
    c_count = n_products - top_20_count - b_count
    for i in range(c_count):
        sales.append(np.random.randint(100000, 1000000))

    # 섞기
    np.random.shuffle(sales)

    # 판매수량 계산 (평균 단가 가정)
    avg_price = 50000
    quantities = [int(sale / avg_price * np.random.uniform(0.8, 1.2)) for sale in sales]

    # 데이터프레임 생성
    df = pd.DataFrame({
        '상품명': products,
        '매출액': sales,
        '판매수량': quantities,
        '카테고리': [
            '전자기기' if i < 20 else
            '패션' if i < 30 else
            '생활용품' if i < 40 else
            '문구' if i < 45 else
            '식품' if i < 50 else
            '뷰티'
            for i in range(n_products)
        ]
    })

    # 엑셀 파일로 저장
    output_file = 'sample_sales_data.xlsx'
    df.to_excel(output_file, index=False)
    print(f"샘플 데이터가 생성되었습니다: {output_file}")
    print(f"\n총 {len(df)}개 상품")
    print(f"총 매출액: {df['매출액'].sum():,}원")
    print(f"총 판매수량: {df['판매수량'].sum():,}개")

    # 데이터 미리보기
    print("\n=== 데이터 미리보기 ===")
    print(df.head(10))

    return output_file


if __name__ == "__main__":
    create_sample_excel()
