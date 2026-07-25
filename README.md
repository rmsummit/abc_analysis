# ABC 분석 및 전단상품 추천 시스템

엑셀 파일의 매출 데이터를 분석하여 ABC 분석을 수행하고, 네이버 데이터랩과 쇼핑 API를 활용하여 트렌드를 조회한 후 전단상품을 추천하는 시스템입니다.

## 고객 납품파일 자동 생성

상품명, 매출액, 판매수량 열이 있는 고객 Excel을 다음 명령으로 검증하면
`경영요약`, `ABC상세`, `30일실행계획`, `검증및한계` 시트가 포함된 납품파일이 생성됩니다.

```bash
python run_delivery.py 고객매출.xlsx -o 납품용_ABC매출진단.xlsx
```

열 이름이 다르면 `--product-col`, `--sales-col`, `--quantity-col` 옵션으로 지정합니다.

## 주요 기능

### 1. ABC 분석
- 엑셀 파일에서 매출 데이터 읽기
- 파레토 법칙 기반 ABC 등급 분류
- 상품별 매출 비율, 누적 비율 계산
- 등급별 요약 통계 제공

### 2. 네이버 트렌드 분석
- 네이버 데이터랩 API를 통한 검색 트렌드 조회
- 키워드별 검색량 추이 분석
- 트렌드 상승/하락 추세 파악

### 3. 네이버 쇼핑 트렌드
- 네이버 쇼핑 API를 통한 인기 상품 조회
- 키워드별 베스트 상품 검색
- 가격, 브랜드, 쇼핑몰 정보 수집

### 4. 전단상품 추천
- ABC 분석 결과와 트렌드 데이터 결합
- 매출 성과와 시장 트렌드를 고려한 추천 점수 계산
- 전단광고에 적합한 상품 자동 선정

## 설치 방법

### 1. 필수 라이브러리 설치

```bash
pip install -r requirements.txt
```

### 2. 네이버 API 설정

1. [네이버 개발자 센터](https://developers.naver.com/)에 접속
2. 애플리케이션 등록
   - 데이터랩(쇼핑인사이트) API 추가
   - 검색 API 추가
3. Client ID와 Client Secret 발급
4. `config.json` 파일에 API 키 입력

```json
{
  "naver_api": {
    "client_id": "발급받은_클라이언트_아이디",
    "client_secret": "발급받은_클라이언트_시크릿"
  }
}
```

## 사용 방법

### 1. 샘플 데이터 생성 (테스트용)

```bash
python create_sample_data.py
```

### 2. 기본 실행

```bash
python main.py sample_sales_data.xlsx
```

### 3. 트렌드 분석 포함 실행

```bash
python main.py sample_sales_data.xlsx --keywords 무선이어폰 블루투스스피커 보조배터리
```

### 4. 컬럼명 지정

```bash
python main.py my_data.xlsx \
  --product-col "제품명" \
  --sales-col "총매출" \
  --quantity-col "판매량"
```

### 5. 출력 파일명 지정

```bash
python main.py sample_sales_data.xlsx --output result.xlsx
```

## 입력 파일 형식

엑셀 파일은 다음과 같은 컬럼을 포함해야 합니다:

| 상품명 | 매출액 | 판매수량 |
|--------|--------|----------|
| 무선 이어폰 | 8,500,000 | 170 |
| 스마트폰 케이스 | 6,200,000 | 124 |
| ... | ... | ... |

- **상품명**: 제품 이름
- **매출액**: 총 매출액 (숫자)
- **판매수량**: 판매된 개수 (숫자)

컬럼명이 다른 경우 `--product-col`, `--sales-col`, `--quantity-col` 옵션으로 지정할 수 있습니다.

## 출력 결과

분석 결과는 엑셀 파일로 저장되며, 다음 시트들을 포함합니다:

### 1. ABC분석 시트
- 순위
- 상품명
- 매출액
- 판매수량
- 매출액 비율
- 누적 비율
- ABC 등급

### 2. 전단상품추천 시트
- 추천 순위
- 상품명
- 매출액
- ABC 등급
- 추천 점수 (매출 + 트렌드 종합)
- 트렌드 점수
- 트렌드 추세

### 3. ABC요약 시트
- 등급별 상품 수
- 등급별 상품 비율
- 등급별 매출액
- 등급별 매출 비율

### 4. 트렌드상품 시트 (네이버 API 사용 시)
- 키워드
- 상품명
- 최저가
- 브랜드
- 쇼핑몰
- 링크

## 프로젝트 구조

```
abc_analysis/
├── abc_analyzer.py          # ABC 분석 모듈
├── naver_api.py             # 네이버 API 연동 모듈
├── main.py                  # 메인 애플리케이션
├── create_sample_data.py    # 샘플 데이터 생성
├── requirements.txt         # 의존성 라이브러리
├── config.json             # 설정 파일
├── README.md               # 프로젝트 설명
└── sample_sales_data.xlsx  # 샘플 데이터 (생성됨)
```

## ABC 분석이란?

ABC 분석은 파레토 법칙(80:20 법칙)을 적용한 재고 관리 기법입니다.

- **A등급**: 상위 20% 상품, 전체 매출의 70% 차지
  - 집중 관리 대상
  - 전단광고 우선 순위

- **B등급**: 중간 30% 상품, 전체 매출의 20% 차지
  - 정기적 모니터링 필요
  - 프로모션 고려 대상

- **C등급**: 하위 50% 상품, 전체 매출의 10% 차지
  - 최소 재고 유지
  - 단종 검토 대상

## 전단상품 추천 로직

추천 점수 = (매출 점수 × 0.6) + (트렌드 점수 × 0.4)

1. **매출 점수**: ABC 분석 결과 기반
   - A등급 상품 중심으로 평가
   - 매출액을 0~100 점수로 정규화

2. **트렌드 점수**: 네이버 데이터랩 기반
   - 검색 트렌드 지수 활용
   - 상승 추세 상품 우대

3. **최종 추천**
   - 추천 점수 상위 상품 선정
   - 매출 실적과 시장 트렌드 균형

## 설정 옵션 (config.json)

```json
{
  "naver_api": {
    "client_id": "",
    "client_secret": ""
  },
  "abc_analysis": {
    "a_threshold": 0.7,    // A등급 기준 (누적 70%)
    "b_threshold": 0.9     // B등급 기준 (누적 90%)
  },
  "recommendation": {
    "trend_weight": 0.4,   // 트렌드 가중치
    "sales_weight": 0.6,   // 매출 가중치
    "min_trend_score": 50  // 최소 트렌드 점수
  }
}
```

## 문제 해결

### 네이버 API 오류
- API 키가 올바르게 설정되었는지 확인
- 네이버 개발자 센터에서 API 사용 설정 확인
- 일일 API 호출 한도 확인

### 엑셀 파일 읽기 오류
- 파일 경로가 정확한지 확인
- 엑셀 파일이 열려있지 않은지 확인
- 컬럼명이 정확한지 확인

### 인코딩 오류
- 엑셀 파일을 UTF-8 인코딩으로 저장
- Python 3.7 이상 사용 권장

## 라이선스

MIT License

## 개발자

ABC 분석 및 전단상품 추천 시스템

## 참고 자료

- [네이버 데이터랩 API](https://developers.naver.com/docs/serviceapi/datalab/search/search.md)
- [네이버 쇼핑 API](https://developers.naver.com/docs/serviceapi/search/shopping/shopping.md)
- [ABC 분석 이론](https://en.wikipedia.org/wiki/ABC_analysis)
