# 프로젝트 설정 가이드

## 🚀 빠른 시작

### 방법 1: 자동 스크립트 사용 (권장)

```bash
# 스크립트에 실행 권한 부여
chmod +x setup.sh

# 스크립트 실행
./setup.sh

# 가상환경 활성화
source metavenv/bin/activate

# .env 파일 생성 (API 키 설정)
cat > .env << EOF
GOOGLE_API_KEY=your-api-key-here
EOF

# 프로그램 실행
python image_prompt_generator.py
```

### 방법 2: 수동 설정

#### 1. 가상환경 생성

```bash
python3 -m venv metavenv
```

#### 2. 가상환경 활성화

```bash
source metavenv/bin/activate
```

활성화되면 터미널 프롬프트 앞에 `(metavenv)`가 표시됩니다.

#### 3. pip 업그레이드 (선택사항)

```bash
pip install --upgrade pip
```

#### 4. 패키지 설치

```bash
pip install -r requirements.txt
```

설치되는 패키지:
- `pygame>=2.5.0` - 테트리스 게임용
- `google-generativeai>=0.3.0` - Google Gemini API
- `Pillow>=10.0.0` - 이미지 처리
- `python-dotenv>=1.0.0` - .env 파일 관리

#### 5. API 키 설정 (.env 파일 사용)

프로젝트 루트에 `.env` 파일을 생성하고 Google Gemini API 키를 추가하세요:

```bash
# .env 파일 생성
cat > .env << EOF
GOOGLE_API_KEY=your-api-key-here
EOF
```

또는 텍스트 에디터로 직접 `.env` 파일을 만들고 다음 내용을 입력하세요:
```
GOOGLE_API_KEY=your-api-key-here
```

**⚠️ 중요:** `.env` 파일은 Git에 커밋되지 않습니다 (`.gitignore`에 포함됨). 실제 API 키를 입력하세요.

**대안:** 환경 변수로 직접 설정하려면:
```bash
export GOOGLE_API_KEY='your-api-key-here'
```

#### 6. 프로그램 실행

```bash
python image_prompt_generator.py
```

## 📝 유용한 명령어

### 가상환경 비활성화
```bash
deactivate
```

### 설치된 패키지 확인
```bash
pip list
```

### 가상환경 삭제 후 재생성
```bash
deactivate  # 먼저 비활성화
rm -rf metavenv  # 가상환경 삭제
python3 -m venv metavenv  # 재생성
source metavenv/bin/activate  # 활성화
pip install -r requirements.txt  # 패키지 재설치
```

## ⚠️ 문제 해결

### Python 3가 없는 경우
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

### 가상환경이 활성화되지 않는 경우
```bash
# Python 버전 확인
python3 --version

# venv 모듈 확인
python3 -m venv --help
```

### 패키지 설치 오류
```bash
# pip 업그레이드 후 재시도
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

