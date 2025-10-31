#!/bin/bash
# 가상환경 설정 스크립트

echo "🚀 가상환경 설정을 시작합니다..."

# 1. 가상환경 생성
echo "📦 가상환경 생성 중..."
python3 -m venv venv

# 2. 가상환경 활성화
echo "✅ 가상환경 활성화..."
source venv/bin/activate

# 3. pip 업그레이드
echo "⬆️  pip 업그레이드 중..."
pip install --upgrade pip

# 4. requirements.txt 설치
echo "📚 패키지 설치 중..."
pip install -r requirements.txt

echo ""
echo "✅ 설정 완료!"
echo ""
echo "💡 가상환경 활성화 방법:"
echo "   source venv/bin/activate"
echo ""
echo "💡 가상환경 비활성화 방법:"
echo "   deactivate"
echo ""
echo "💡 API 키 설정 방법:"
echo "   export GOOGLE_API_KEY='your-api-key-here'"
echo ""
echo "💡 프로그램 실행 방법:"
echo "   python image_prompt_generator.py"

