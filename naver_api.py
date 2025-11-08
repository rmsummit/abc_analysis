"""
네이버 데이터랩 및 쇼핑 API 연동 모듈
"""

import requests
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta


class NaverDataLab:
    """네이버 데이터랩 API 클라이언트"""

    def __init__(self, client_id: str, client_secret: str):
        """
        Args:
            client_id: 네이버 API Client ID
            client_secret: 네이버 API Client Secret
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.datalab_url = "https://openapi.naver.com/v1/datalab/search"

    def get_trend(self,
                  keywords: List[str],
                  start_date: str = None,
                  end_date: str = None,
                  time_unit: str = 'date',
                  device: str = '',
                  ages: List[str] = None,
                  gender: str = '') -> Dict:
        """
        검색어 트렌드를 조회합니다.

        Args:
            keywords: 검색할 키워드 리스트 (최대 5개)
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            time_unit: 구간 단위 (date, week, month)
            device: 기기 (pc, mo, 빈 문자열=전체)
            ages: 연령대 리스트
            gender: 성별 (m, f, 빈 문자열=전체)

        Returns:
            Dict: API 응답 데이터
        """
        # 날짜 기본값 설정
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

        # 요청 데이터 구성
        keyword_groups = []
        for i, keyword in enumerate(keywords[:5]):  # 최대 5개
            group = {
                "groupName": f"그룹{i+1}",
                "keywords": [keyword]
            }
            keyword_groups.append(group)

        body = {
            "startDate": start_date,
            "endDate": end_date,
            "timeUnit": time_unit,
            "keywordGroups": keyword_groups
        }

        if device:
            body["device"] = device
        if gender:
            body["gender"] = gender
        if ages:
            body["ages"] = ages

        # API 요청
        headers = {
            "X-Naver-Client-Id": self.client_id,
            "X-Naver-Client-Secret": self.client_secret,
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(
                self.datalab_url,
                headers=headers,
                data=json.dumps(body)
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"API 요청 오류: {e}")
            if hasattr(e.response, 'text'):
                print(f"응답 내용: {e.response.text}")
            return None

    def analyze_trend(self, trend_data: Dict) -> Dict:
        """
        트렌드 데이터를 분석합니다.

        Args:
            trend_data: get_trend()의 반환값

        Returns:
            Dict: 분석 결과
        """
        if not trend_data or 'results' not in trend_data:
            return None

        analysis = {}

        for result in trend_data['results']:
            keyword = result['title']
            data_points = result['data']

            # 통계 계산
            ratios = [point['ratio'] for point in data_points]
            analysis[keyword] = {
                '평균': sum(ratios) / len(ratios),
                '최대값': max(ratios),
                '최소값': min(ratios),
                '최근값': ratios[-1] if ratios else 0,
                '추세': '상승' if len(ratios) > 1 and ratios[-1] > ratios[0] else '하락'
            }

        return analysis


class NaverShopping:
    """네이버 쇼핑 검색 API 클라이언트"""

    def __init__(self, client_id: str, client_secret: str):
        """
        Args:
            client_id: 네이버 API Client ID
            client_secret: 네이버 API Client Secret
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.shopping_url = "https://openapi.naver.com/v1/search/shop.json"

    def search(self,
               query: str,
               display: int = 10,
               start: int = 1,
               sort: str = 'sim') -> Dict:
        """
        쇼핑 상품을 검색합니다.

        Args:
            query: 검색 키워드
            display: 검색 결과 출력 건수 (10~100)
            start: 검색 시작 위치 (1~1000)
            sort: 정렬 옵션 (sim: 정확도, date: 날짜, asc: 가격 오름차순, dsc: 가격 내림차순)

        Returns:
            Dict: API 응답 데이터
        """
        headers = {
            "X-Naver-Client-Id": self.client_id,
            "X-Naver-Client-Secret": self.client_secret
        }

        params = {
            "query": query,
            "display": display,
            "start": start,
            "sort": sort
        }

        try:
            response = requests.get(
                self.shopping_url,
                headers=headers,
                params=params
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"API 요청 오류: {e}")
            if hasattr(e.response, 'text'):
                print(f"응답 내용: {e.response.text}")
            return None

    def get_trending_products(self, keywords: List[str], top_n: int = 5) -> List[Dict]:
        """
        트렌드 키워드에 대한 인기 상품을 조회합니다.

        Args:
            keywords: 검색할 키워드 리스트
            top_n: 각 키워드별 상위 N개 상품

        Returns:
            List[Dict]: 상품 정보 리스트
        """
        trending_products = []

        for keyword in keywords:
            result = self.search(query=keyword, display=top_n, sort='sim')

            if result and 'items' in result:
                for item in result['items']:
                    product = {
                        '키워드': keyword,
                        '상품명': item.get('title', '').replace('<b>', '').replace('</b>', ''),
                        '최저가': item.get('lprice', 0),
                        '브랜드': item.get('brand', ''),
                        '제조사': item.get('maker', ''),
                        '쇼핑몰': item.get('mallName', ''),
                        '링크': item.get('link', '')
                    }
                    trending_products.append(product)

        return trending_products


class NaverAPIManager:
    """네이버 API 통합 관리 클래스"""

    def __init__(self, client_id: str, client_secret: str):
        """
        Args:
            client_id: 네이버 API Client ID
            client_secret: 네이버 API Client Secret
        """
        self.datalab = NaverDataLab(client_id, client_secret)
        self.shopping = NaverShopping(client_id, client_secret)

    def get_comprehensive_analysis(self,
                                   keywords: List[str],
                                   days: int = 30) -> Dict:
        """
        키워드에 대한 종합 분석을 수행합니다.

        Args:
            keywords: 분석할 키워드 리스트
            days: 분석 기간 (일)

        Returns:
            Dict: 종합 분석 결과
        """
        # 트렌드 데이터 조회
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        trend_data = self.datalab.get_trend(
            keywords=keywords,
            start_date=start_date,
            end_date=end_date
        )

        # 트렌드 분석
        trend_analysis = self.datalab.analyze_trend(trend_data) if trend_data else {}

        # 쇼핑 트렌드 상품 조회
        trending_products = self.shopping.get_trending_products(keywords)

        return {
            '트렌드_데이터': trend_data,
            '트렌드_분석': trend_analysis,
            '인기_상품': trending_products
        }


if __name__ == "__main__":
    # 테스트 코드
    print("네이버 API 모듈이 로드되었습니다.")
    print("\n사용 방법:")
    print("1. 네이버 개발자 센터에서 애플리케이션 등록")
    print("2. Client ID와 Client Secret 발급")
    print("3. config.json 파일에 API 키 설정")
