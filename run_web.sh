#!/bin/bash

# ABC 분석 웹 애플리케이션 실행 스크립트

echo "========================================"
echo "ABC 분석 & 전단상품 추천 시스템"
echo "========================================"
echo ""
echo "웹 애플리케이션을 시작합니다..."
echo ""

# Streamlit 실행
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
