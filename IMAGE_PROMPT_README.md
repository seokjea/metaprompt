# 이미지 프롬프트 자동 생성 도구

이미지 생성을 위한 상세 프롬프트를 자동으로 생성하는 도구입니다.

## 아이디어 개요

이 코드의 핵심은 API를 두 번 호출하는 **체인(Chain)** 구조입니다:

1. **1차 호출 (Gemini)**: 사용자의 간단한 아이디어(예: "도서관 고양이")를 입력받아, 이미지 생성 모델이 알아들을 수 있는 상세하고 풍부한 프롬프트를 생성합니다.

2. **2차 호출 (Imagen/Nano Banana)**: 1차에서 생성된 상세 프롬프트를 입력으로 넣어 고품질 이미지를 생성합니다.

과제에서는 하나의 모델을 선택하라고 했으므로, 여기서는 **1번 단계(Gemini를 이용해 상세 프롬프트를 생성하는 부분)**에 집중한 데모 코드를 제공합니다.

## 설치 방법

### 1. 필요한 패키지 설치

```bash
pip install -r requirements.txt
```

또는 개별 설치:

```bash
pip install google-generativeai pillow
```

### 2. Google API 키 설정

Google Gemini API 키가 필요합니다. [Google AI Studio](https://makersuite.google.com/app/apikey)에서 발급받을 수 있습니다.

#### Windows PowerShell에서 설정:

```powershell
$env:GOOGLE_API_KEY="your-api-key-here"
```

#### Windows CMD에서 설정:

```cmd
set GOOGLE_API_KEY=your-api-key-here
```

#### Linux/Mac에서 설정:

```bash
export GOOGLE_API_KEY="your-api-key-here"
```

#### 영구 설정 (Windows)

PowerShell:
```powershell
[System.Environment]::SetEnvironmentVariable('GOOGLE_API_KEY', 'your-api-key-here', 'User')
```

CMD (관리자 권한 필요):
```cmd
setx GOOGLE_API_KEY "your-api-key-here"
```

## 사용 방법

### 기본 사용법

```python
python image_prompt_generator.py
```

기본적으로 코드는 다음 간단한 아이디어를 사용합니다:
- `"a cat sleeping on a stack of books in a library, warm lighting"`

### 코드에서 직접 사용하기

```python
from image_prompt_generator import generate_detailed_prompt, run_automatic_image_pipeline

# 방법 1: 프롬프트만 생성
simple_idea = "도서관에서 책을 읽는 고양이"
detailed_prompt = generate_detailed_prompt(simple_idea)
print(detailed_prompt)

# 방법 2: 전체 파이프라인 실행 (프롬프트 생성만)
run_automatic_image_pipeline("해변의 일몰", generate_image=False)

# 방법 3: 이미지까지 생성 (실험적)
run_automatic_image_pipeline("해변의 일몰", generate_image=True, save_image=True)
```

### 코드 수정하여 사용자 입력 받기

`image_prompt_generator.py` 파일의 마지막 부분을 수정:

```python
if __name__ == "__main__":
    # 사용자 입력 받기
    user_idea = input("간단한 아이디어를 입력하세요: ")
    run_automatic_image_pipeline(user_idea, generate_image=False)
```

## 주요 함수 설명

### `generate_detailed_prompt(simple_idea: str) -> str`

사용자의 간단한 아이디어를 상세한 이미지 프롬프트로 변환합니다.

**입력 예시:**
- `"도서관 고양이"`
- `"해변의 일몰"`
- `"cyberpunk city at night"`

**출력 예시:**
```
A serene orange tabby cat peacefully sleeping on a towering stack of vintage leather-bound books in a warm, cozy library, bathed in golden afternoon sunlight streaming through tall windows, cinematic composition, soft focus, photorealistic, cozy atmosphere
```

### `generate_image_from_prompt(detailed_prompt: str, save_path: str = None) -> bytes | None`

생성된 프롬프트로 이미지를 생성합니다 (실험적 기능).

⚠️ **주의**: 현재 Gemini API의 이미지 생성 기능은 제한적일 수 있습니다. 프롬프트 생성에 집중하는 것이 권장됩니다.

### `run_automatic_image_pipeline(user_idea: str, generate_image: bool = False, save_image: bool = False)`

전체 파이프라인을 실행합니다.

## 과제 제출 시 주의사항

1. **API 키 보안**: 
   - `image_prompt_generator.py` 파일에는 API 키를 하드코딩하지 마세요
   - 환경 변수 사용을 권장합니다
   - GitHub에 업로드할 때는 `.gitignore`에 API 키 관련 파일이 포함되어 있는지 확인하세요

2. **코드 설명**:
   - 코드의 각 단계를 주석으로 명확히 설명했습니다
   - 메타프롬프트의 역할과 체인 구조를 이해하시면 교수님께 아이디어를 설명하기에 완벽합니다

3. **데모 실행**:
   - 코드를 실행하면 콘솔에 각 단계의 진행 상황과 생성된 프롬프트가 출력됩니다
   - 이를 스크린샷으로 캡처하여 제출할 수 있습니다

## 문제 해결

### API 키 오류

```
🚨 오류: API 키 설정이 필요합니다.
```

**해결 방법:**
1. 환경 변수가 올바르게 설정되었는지 확인
2. PowerShell/CMD를 재시작한 후 다시 시도
3. API 키가 유효한지 확인

### 패키지 설치 오류

```bash
pip install --upgrade pip
pip install google-generativeai pillow
```

### 이미지 생성이 안 될 때

- Gemini의 이미지 생성 기능은 제한적일 수 있습니다
- 1단계(프롬프트 생성)가 성공했다면 과제 목표는 달성한 것입니다
- 생성된 프롬프트를 다른 이미지 생성 도구(Stable Diffusion, DALL-E, Midjourney 등)에 사용할 수 있습니다

## 참고 자료

- [Google Generative AI Python SDK 문서](https://ai.google.dev/docs)
- [Gemini API 가이드](https://ai.google.dev/gemini-api/docs)

