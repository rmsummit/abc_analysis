"""
ABC 분석 및 전단상품 추천 웹 애플리케이션 (Streamlit)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io

from abc_analyzer import ABCAnalyzer
from monthly_sales_analyzer import MonthlySalesAnalyzer
from report_generator import ReportGenerator
from naver_api import NaverAPIManager


# 페이지 설정
st.set_page_config(
    page_title="ABC 분석 & 전단상품 추천",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 스타일 설정
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    """메인 애플리케이션"""

    st.markdown('<div class="main-header">📊 ABC 분석 & 전단상품 추천 시스템</div>',
                unsafe_allow_html=True)

    # 세션 상태 초기화
    if 'analyzed' not in st.session_state:
        st.session_state.analyzed = False
    if 'abc_result' not in st.session_state:
        st.session_state.abc_result = None

    # 사이드바 - 파일 업로드
    with st.sidebar:
        st.header("📁 데이터 업로드")

        # 1. 상품 마스터 업로드
        st.subheader("1️⃣ 상품 마스터")
        product_file = st.file_uploader(
            "상품 마스터 파일을 선택하세요 (Excel)",
            type=['xlsx', 'xls'],
            key='product_master',
            help="상품코드, 상품명, 카테고리 등이 포함된 파일"
        )

        # 2. 월별 매출 데이터 업로드
        st.subheader("2️⃣ 월별 매출 데이터")
        sales_file = st.file_uploader(
            "월별 매출 데이터 파일을 선택하세요 (Excel)",
            type=['xlsx', 'xls'],
            key='sales_data',
            help="상품코드, 날짜, 매출액, 판매수량 등이 포함된 파일"
        )

        st.divider()

        # 컬럼 매핑 설정
        st.header("⚙️ 컬럼 설정")

        with st.expander("상품 마스터 컬럼", expanded=False):
            product_code_col = st.text_input("상품코드 컬럼", "상품코드")
            product_name_col = st.text_input("상품명 컬럼", "상품명")
            category_col = st.text_input("카테고리 컬럼", "카테고리")

        with st.expander("매출 데이터 컬럼", expanded=False):
            sales_product_code_col = st.text_input("상품코드 컬럼 (매출)", "상품코드", key='sales_code')
            date_col = st.text_input("날짜 컬럼", "날짜")
            sales_col = st.text_input("매출액 컬럼", "매출액")
            quantity_col = st.text_input("판매수량 컬럼", "판매수량")

        st.divider()

        # ABC 분석 설정
        st.header("📊 ABC 분석 설정")
        a_threshold = st.slider("A등급 기준 (%)", 60, 80, 70) / 100
        b_threshold = st.slider("B등급 기준 (%)", 80, 95, 90) / 100

        st.divider()

        # 네이버 API 설정 (선택사항)
        st.header("🔍 네이버 트렌드 (선택)")
        use_naver = st.checkbox("네이버 트렌드 분석 사용")

        naver_client_id = ""
        naver_client_secret = ""
        keywords = []

        if use_naver:
            naver_client_id = st.text_input("Client ID", type="password")
            naver_client_secret = st.text_input("Client Secret", type="password")
            keywords_input = st.text_input("검색 키워드 (쉼표로 구분)", "")
            if keywords_input:
                keywords = [k.strip() for k in keywords_input.split(',')]

        st.divider()

        # 분석 실행 버튼
        analyze_button = st.button("🚀 분석 시작", type="primary", use_container_width=True)

    # 메인 영역
    if not product_file or not sales_file:
        # 안내 메시지
        st.info("👈 왼쪽 사이드바에서 파일을 업로드해주세요.")

        # 샘플 데이터 다운로드
        st.subheader("📥 샘플 데이터 다운로드")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**상품 마스터 샘플**")
            sample_product = create_sample_product_master()
            st.dataframe(sample_product.head())
            st.download_button(
                "샘플 다운로드",
                data=convert_df_to_excel(sample_product),
                file_name="샘플_상품마스터.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        with col2:
            st.markdown("**월별 매출 샘플**")
            sample_sales = create_sample_monthly_sales()
            st.dataframe(sample_sales.head())
            st.download_button(
                "샘플 다운로드",
                data=convert_df_to_excel(sample_sales),
                file_name="샘플_월별매출.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        # 사용 방법 안내
        with st.expander("📖 사용 방법"):
            st.markdown("""
            ### 사용 방법

            1. **파일 준비**
               - 상품 마스터: 상품코드, 상품명, 카테고리 정보
               - 월별 매출: 상품코드, 날짜, 매출액, 판매수량 정보

            2. **파일 업로드**
               - 좌측 사이드바에서 두 파일을 업로드

            3. **컬럼 설정**
               - 엑셀 파일의 컬럼명이 다른 경우 매핑 설정

            4. **분석 실행**
               - "분석 시작" 버튼 클릭

            5. **결과 확인**
               - ABC 분석 결과, 차트, 전략 보고서 확인
               - 레포트 다운로드
            """)

        return

    # 분석 실행
    if analyze_button:
        with st.spinner("분석 중... 잠시만 기다려주세요."):
            try:
                # 1. 데이터 로드
                product_df = pd.read_excel(product_file)
                sales_df = pd.read_excel(sales_file)

                st.success(f"✓ 상품 마스터: {len(product_df)}개 상품 로드")
                st.success(f"✓ 매출 데이터: {len(sales_df)}건 로드")

                # 2. 월별 매출 분석
                monthly_analyzer = MonthlySalesAnalyzer()
                monthly_analyzer.load_product_master(
                    product_df,
                    product_code_col=product_code_col,
                    product_name_col=product_name_col,
                    category_col=category_col
                )
                monthly_analyzer.load_monthly_sales(
                    sales_df,
                    product_code_col=sales_product_code_col,
                    date_col=date_col,
                    sales_col=sales_col,
                    quantity_col=quantity_col
                )

                # 3. 상품별 집계
                product_sales = monthly_analyzer.aggregate_by_product()

                # 4. ABC 분석
                abc_analyzer = ABCAnalyzer()
                abc_analyzer.df = product_sales

                abc_result = abc_analyzer.analyze(
                    product_col='상품명',
                    sales_col='매출액',
                    quantity_col='판매수량' if '판매수량' in product_sales.columns else None,
                    a_threshold=a_threshold,
                    b_threshold=b_threshold
                )

                # 5. 월별 추이 및 기타 분석
                monthly_trend = monthly_analyzer.get_monthly_trend()
                category_analysis = monthly_analyzer.get_category_analysis()
                growth_analysis = monthly_analyzer.get_growth_products()

                # 6. 네이버 트렌드 (선택)
                trend_analysis = None
                if use_naver and naver_client_id and naver_client_secret and keywords:
                    try:
                        naver_api = NaverAPIManager(naver_client_id, naver_client_secret)
                        trend_analysis = naver_api.get_comprehensive_analysis(keywords)
                    except Exception as e:
                        st.warning(f"네이버 트렌드 분석 실패: {e}")

                # 세션에 저장
                st.session_state.analyzed = True
                st.session_state.abc_result = abc_result
                st.session_state.monthly_trend = monthly_trend
                st.session_state.category_analysis = category_analysis
                st.session_state.growth_analysis = growth_analysis
                st.session_state.trend_analysis = trend_analysis
                st.session_state.abc_analyzer = abc_analyzer

                st.success("✅ 분석이 완료되었습니다!")

            except Exception as e:
                st.error(f"❌ 분석 중 오류 발생: {e}")
                st.exception(e)
                return

    # 분석 결과 표시
    if st.session_state.analyzed:
        display_results()


def display_results():
    """분석 결과를 표시합니다."""

    # 탭 생성
    tabs = st.tabs([
        "📊 대시보드",
        "📈 ABC 분석",
        "📅 월별 추이",
        "🏷️ 카테고리",
        "📋 전단상품 추천",
        "📝 종합 레포트"
    ])

    # 탭 1: 대시보드
    with tabs[0]:
        display_dashboard()

    # 탭 2: ABC 분석
    with tabs[1]:
        display_abc_analysis()

    # 탭 3: 월별 추이
    with tabs[2]:
        display_monthly_trend()

    # 탭 4: 카테고리 분석
    with tabs[3]:
        display_category_analysis()

    # 탭 5: 전단상품 추천
    with tabs[4]:
        display_promo_recommendations()

    # 탭 6: 종합 레포트
    with tabs[5]:
        display_full_report()


def display_dashboard():
    """대시보드를 표시합니다."""

    st.subheader("📊 종합 대시보드")

    abc_result = st.session_state.abc_result
    summary = st.session_state.abc_analyzer.get_summary()

    # KPI 카드
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_products = len(abc_result)
        st.metric("총 상품 수", f"{total_products}개")

    with col2:
        total_sales = abc_result['매출액'].sum()
        st.metric("총 매출액", f"{total_sales:,.0f}원")

    with col3:
        a_products = summary['A']['상품수']
        st.metric("A등급 상품", f"{a_products}개")

    with col4:
        a_sales_ratio = summary['A']['매출비율']
        st.metric("A등급 매출 비중", a_sales_ratio)

    st.divider()

    # ABC 등급 분포 차트
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 등급별 상품 수")
        grade_count = abc_result['ABC등급'].value_counts().reset_index()
        grade_count.columns = ['등급', '상품수']

        fig = px.pie(grade_count, values='상품수', names='등급',
                     color='등급',
                     color_discrete_map={'A': '#2ecc71', 'B': '#f39c12', 'C': '#e74c3c'})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("### 등급별 매출 비중")
        grade_sales = abc_result.groupby('ABC등급')['매출액'].sum().reset_index()

        fig = px.bar(grade_sales, x='ABC등급', y='매출액',
                     color='ABC등급',
                     color_discrete_map={'A': '#2ecc71', 'B': '#f39c12', 'C': '#e74c3c'})
        st.plotly_chart(fig, use_container_width=True)


def display_abc_analysis():
    """ABC 분석 결과를 표시합니다."""

    st.subheader("📈 ABC 분석 결과")

    abc_result = st.session_state.abc_result
    summary = st.session_state.abc_analyzer.get_summary()

    # 요약 정보
    st.markdown("### 등급별 요약")

    cols = st.columns(3)

    for idx, (grade, color) in enumerate([('A', '#2ecc71'), ('B', '#f39c12'), ('C', '#e74c3c')]):
        with cols[idx]:
            st.markdown(f"""
            <div style='background-color: {color}; padding: 1rem; border-radius: 0.5rem; color: white;'>
                <h2 style='margin:0; color: white;'>{grade}등급</h2>
                <p style='font-size: 1.2rem; margin:0.5rem 0;'>{summary[grade]['상품수']}개 ({summary[grade]['상품비율']})</p>
                <p style='font-size: 1.5rem; font-weight: bold; margin:0;'>매출 {summary[grade]['매출비율']}</p>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # 파레토 차트
    st.markdown("### 파레토 차트 (누적 매출 비율)")

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=abc_result['순위'],
        y=abc_result['매출액'],
        name='매출액',
        marker_color='lightblue'
    ))

    fig.add_trace(go.Scatter(
        x=abc_result['순위'],
        y=abc_result['누적_비율'] * 100,
        name='누적 비율',
        yaxis='y2',
        marker_color='red',
        line=dict(width=3)
    ))

    fig.update_layout(
        yaxis=dict(title='매출액'),
        yaxis2=dict(title='누적 비율 (%)', overlaying='y', side='right'),
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # 등급별 상품 목록
    st.markdown("### 등급별 상품 목록")

    selected_grade = st.radio("등급 선택", ['전체', 'A', 'B', 'C'], horizontal=True)

    if selected_grade == '전체':
        filtered_df = abc_result
    else:
        filtered_df = abc_result[abc_result['ABC등급'] == selected_grade]

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=400
    )


def display_monthly_trend():
    """월별 추이를 표시합니다."""

    st.subheader("📅 월별 매출 추이")

    if st.session_state.monthly_trend is None or len(st.session_state.monthly_trend) == 0:
        st.warning("월별 추이 데이터가 없습니다.")
        return

    monthly_trend = st.session_state.monthly_trend

    # 월별 매출 차트
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=monthly_trend['년월'],
        y=monthly_trend['매출액'],
        mode='lines+markers',
        name='매출액',
        line=dict(width=3, color='#3498db'),
        marker=dict(size=10)
    ))

    fig.update_layout(
        title='월별 매출액 추이',
        xaxis_title='년월',
        yaxis_title='매출액 (원)',
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)

    # 증감률 차트
    fig2 = go.Figure()

    colors = ['red' if x < 0 else 'green' for x in monthly_trend['매출_증감률']]

    fig2.add_trace(go.Bar(
        x=monthly_trend['년월'],
        y=monthly_trend['매출_증감률'],
        marker_color=colors,
        name='증감률'
    ))

    fig2.update_layout(
        title='전월 대비 매출 증감률',
        xaxis_title='년월',
        yaxis_title='증감률 (%)',
        hovermode='x unified'
    )

    st.plotly_chart(fig2, use_container_width=True)

    # 데이터 테이블
    st.dataframe(monthly_trend, use_container_width=True)


def display_category_analysis():
    """카테고리 분석을 표시합니다."""

    st.subheader("🏷️ 카테고리별 분석")

    if st.session_state.category_analysis is None:
        st.warning("카테고리 데이터가 없습니다.")
        return

    category_analysis = st.session_state.category_analysis

    # 카테고리별 매출 차트
    fig = px.bar(
        category_analysis,
        x='카테고리',
        y='매출액',
        color='매출_비율',
        text='매출_비율',
        color_continuous_scale='Blues'
    )

    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.update_layout(title='카테고리별 매출액')

    st.plotly_chart(fig, use_container_width=True)

    # 카테고리별 상품 수 차트
    fig2 = px.pie(
        category_analysis,
        values='상품수',
        names='카테고리',
        title='카테고리별 상품 수'
    )

    st.plotly_chart(fig2, use_container_width=True)

    # 데이터 테이블
    st.dataframe(category_analysis, use_container_width=True)


def display_promo_recommendations():
    """전단상품 추천을 표시합니다."""

    st.subheader("📋 전단상품 추천")

    # 레포트 생성기 생성
    report_gen = ReportGenerator(
        abc_result=st.session_state.abc_result,
        monthly_trend=st.session_state.monthly_trend,
        category_analysis=st.session_state.category_analysis,
        growth_analysis=st.session_state.growth_analysis
    )

    recommendations = report_gen.generate_product_recommendations(top_n=20)

    st.markdown("### 📌 추천 전단상품 TOP 20")

    st.dataframe(
        recommendations,
        use_container_width=True,
        height=500
    )

    # 성장/하락 상품
    if st.session_state.growth_analysis:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📈 성장 상품 TOP 10")
            if st.session_state.growth_analysis.get('성장') is not None:
                st.dataframe(
                    st.session_state.growth_analysis['성장'].head(10),
                    use_container_width=True
                )

        with col2:
            st.markdown("### 📉 하락 상품 TOP 10")
            if st.session_state.growth_analysis.get('하락') is not None:
                st.dataframe(
                    st.session_state.growth_analysis['하락'].head(10),
                    use_container_width=True
                )


def display_full_report():
    """종합 레포트를 표시합니다."""

    st.subheader("📝 종합 레포트 및 매출 활성화 전략")

    # 레포트 생성기 생성
    report_gen = ReportGenerator(
        abc_result=st.session_state.abc_result,
        monthly_trend=st.session_state.monthly_trend,
        category_analysis=st.session_state.category_analysis,
        growth_analysis=st.session_state.growth_analysis
    )

    # 경영진 요약
    st.markdown("### 📊 경영진 요약")
    summary_text = report_gen.generate_executive_summary()
    st.text(summary_text)

    st.divider()

    # 매출 활성화 전략
    st.markdown("### 🎯 매출 활성화 전략")
    strategy_text = report_gen.generate_sales_strategy()
    st.text(strategy_text)

    st.divider()

    # 레포트 다운로드
    st.markdown("### 💾 레포트 다운로드")

    col1, col2 = st.columns(2)

    with col1:
        # 엑셀 레포트
        output = io.BytesIO()
        report_gen.save_full_report(output)
        output.seek(0)

        st.download_button(
            label="📥 전체 레포트 다운로드 (Excel)",
            data=output,
            file_name=f"ABC분석_레포트_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    with col2:
        # ABC 분석 결과만
        abc_excel = convert_df_to_excel(st.session_state.abc_result)

        st.download_button(
            label="📥 ABC 분석 결과 다운로드 (Excel)",
            data=abc_excel,
            file_name=f"ABC분석_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


def create_sample_product_master():
    """샘플 상품 마스터를 생성합니다."""

    products = [
        {'상품코드': 'P001', '상품명': '무선 이어폰', '카테고리': '전자기기'},
        {'상품코드': 'P002', '상품명': '스마트폰 케이스', '카테고리': '전자기기'},
        {'상품코드': 'P003', '상품명': '보조배터리', '카테고리': '전자기기'},
        {'상품코드': 'P004', '상품명': '블루투스 스피커', '카테고리': '전자기기'},
        {'상품코드': 'P005', '상품명': '휴대폰 거치대', '카테고리': '전자기기'},
    ]

    return pd.DataFrame(products)


def create_sample_monthly_sales():
    """샘플 월별 매출 데이터를 생성합니다."""

    import numpy as np
    from datetime import datetime, timedelta

    data = []
    products = ['P001', 'P002', 'P003', 'P004', 'P005']

    for i in range(6):  # 6개월
        date = datetime.now() - timedelta(days=30 * i)

        for product in products:
            sales = np.random.randint(100000, 1000000)
            quantity = np.random.randint(10, 100)

            data.append({
                '상품코드': product,
                '날짜': date.strftime('%Y-%m-%d'),
                '매출액': sales,
                '판매수량': quantity
            })

    return pd.DataFrame(data)


def convert_df_to_excel(df):
    """데이터프레임을 엑셀 바이트로 변환합니다."""

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False)
    output.seek(0)
    return output


if __name__ == "__main__":
    main()
