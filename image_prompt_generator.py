"""
이미지 생성을 위한 상세 프롬프트 자동 생성 도구

이 코드의 핵심은 API를 두 번 호출하는 '체인(Chain)' 구조입니다:
1. Gemini API: 사용자의 간단한 아이디어를 상세한 프롬프트로 변환
2. (선택적) 이미지 생성 API: 생성된 프롬프트로 이미지 생성

과제에서는 1단계에 집중한 데모 코드를 제공합니다.
"""

import google.generativeai as genai
import os
import io
import base64
from PIL import Image as PIL_Image
from dotenv import load_dotenv
from typing import Optional

# .env 파일에서 환경 변수 로드
load_dotenv()


# --- API 키 설정 ---
# .env 파일에서 API 키를 읽어옵니다.
# .env 파일 생성 방법:
#   프로젝트 루트에 .env 파일을 만들고 다음 내용을 추가하세요:
#   GOOGLE_API_KEY=your-api-key-here
try:
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY가 설정되지 않았습니다.")
    genai.configure(api_key=GOOGLE_API_KEY)
    print("✅ API 키 로드 성공 (.env 파일에서)")
except Exception as e:
    print(f"🚨 오류: API 키 설정이 필요합니다. ({e})")
    print("\n[API 키 설정 방법]")
    print("프로젝트 루트에 .env 파일을 생성하고 다음 내용을 추가하세요:")
    print("GOOGLE_API_KEY=your-api-key-here")
    print("\n또는 환경 변수로 설정:")
    print("Linux/Mac: export GOOGLE_API_KEY='your-api-key'")
    print("Windows PowerShell: $env:GOOGLE_API_KEY='your-api-key'")
    exit(1)


# --- 모델 설정 ---
# Gemini 2.0 Flash 또는 1.5 Flash를 사용합니다.
# 지원되는 모델 이름을 확인 후 변경하세요.
# 가능한 모델: 'gemini-2.0-flash-exp', 'gemini-1.5-flash-latest', 'gemini-1.5-pro'
try:
    # 먼저 2.0 Flash 시도
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    print("✅ 모델: gemini-2.0-flash-exp 사용")
except Exception as e:
    print(f"⚠️  gemini-2.0-flash-exp 사용 실패: {e}")
    try:
        # 1.5 Flash로 폴백
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        print("✅ 모델: gemini-1.5-flash-latest 사용")
    except Exception as e2:
        print(f"❌ 모델 설정 실패: {e2}")
        raise


# --- [1단계] 상세 프롬프트 자동 생성 함수 ---
def generate_detailed_prompt(simple_idea: str) -> str:
    """
    (1차 API 호출) 사용자의 간단한 아이디어를 상세한 이미지 프롬프트로 변환합니다.
    
    Args:
        simple_idea: 사용자가 입력한 간단한 아이디어 (예: "도서관 고양이")
    
    Returns:
        상세하게 확장된 이미지 프롬프트
    """
    print("\n" + "="*60)
    print("--- 1단계: '프롬프트 엔지니어' Gemini 호출 ---")
    print("="*60)
    
    # [핵심] Gemini에게 '역할'을 부여하는 메타프롬프트
    master_prompt = f"""
You are an expert 'Visual Prompt Engineer'. Your job is to take a user's simple, vague idea
and expand it into a rich, detailed, and vivid prompt for an AI image generation model.

**Instructions:**
1. Your *only* output is the text prompt for the image model.
2. The prompt MUST be in English.
3. Describe the **Subject**, **Style**, **Lighting**, **Composition**, and **Mood** in a single, descriptive paragraph.
4. **Crucial:** Do not use markdown or labels (like "Subject:"). Output *only* the final, clean prompt text.

**User's Vague Idea:** "{simple_idea}"

**Your Detailed Image Prompt (Output ONLY this text):**
"""
    
    # Gemini API 호출 (텍스트 생성)
    try:
        response = model.generate_content(master_prompt)
        
        # 응답에서 텍스트 추출
        if hasattr(response, 'text'):
            detailed_prompt = response.text.strip()
        elif hasattr(response, 'candidates') and response.candidates:
            # 새로운 API 형식
            detailed_prompt = response.candidates[0].content.parts[0].text.strip()
        else:
            print("❌ 응답에서 텍스트를 찾을 수 없습니다.")
            print(f"[디버그] 응답 구조: {type(response)}")
            return ""
        
        print(f"\n[생성된 상세 프롬프트]")
        print("-" * 60)
        print(detailed_prompt)
        print("-" * 60)
        return detailed_prompt
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        import traceback
        print(f"[상세 오류]: {traceback.format_exc()}")
        return ""


# --- [2단계] 이미지 자동 생성 함수 (선택적) ---
def generate_image_from_prompt(detailed_prompt: str, save_path: str = None) -> bytes | None:
    """
    (2차 API 호출) 1단계에서 생성된 상세 프롬프트를 사용해 이미지를 생성합니다.
    
    Args:
        detailed_prompt: 1단계에서 생성된 상세 프롬프트
        save_path: 이미지를 저장할 경로 (선택적)
    
    Returns:
        이미지 바이트 데이터 또는 None (실패 시)
    """
    print("\n" + "="*60)
    print("--- 2단계: 이미지 생성 ---")
    print("="*60)

    # 0) Google Nano Banana(Images API) 우선 시도
    image_bytes = _try_generate_with_google_images_api(detailed_prompt)
    if image_bytes:
        print("✅ [이미지 생성 성공 - Google Images API]")
        if save_path:
            with open(save_path, 'wb') as f:
                f.write(image_bytes)
            print(f"💾 이미지가 저장되었습니다: {save_path}")
        return image_bytes
    
    # 1) (폴백) Gemini 2.5 Flash Image 경로 - 공식 Client 사용
    try:
        from google import genai as google_genai
        from google.genai import types as google_types
        client = google_genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))

        resp = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=[detailed_prompt],
            # config=google_types.GenerateContentConfig(response_modalities=["Image"])  # 필요 시 활성화
        )

        if not getattr(resp, "candidates", None):
            print("⚠️ candidates 없음 — 안전 필터 또는 일시적 이슈일 수 있음.")
            return None

        image_data = None
        for part in resp.candidates[0].content.parts:
            inline = getattr(part, "inline_data", None)
            if inline and getattr(inline, "data", None):
                image_data = inline.data
                break

        if image_data:
            if isinstance(image_data, str):
                image_data = base64.b64decode(image_data)
            print("✅ [이미지 생성 성공 - Gemini 2.5 Flash Image]")
            if save_path:
                with open(save_path, 'wb') as f:
                    f.write(image_data)
                print(f"💾 이미지가 저장되었습니다: {save_path}")
            return image_data
        else:
            print("⚠️ 이미지 파트 없음(텍스트 응답 등).")
            return None

    except Exception as e:
        print(f"❌ [Gemini Image 경로 오류]: {e}")
        import traceback
        print(f"[상세 오류]: {traceback.format_exc()}")
        return None


# --- Google Images API(Nano Banana) 시도 함수 ---
def _try_generate_with_google_images_api(detailed_prompt: str) -> Optional[bytes]:
    """
    Google의 새로운 Images API(Nano Banana 경로)를 사용해 이미지를 생성합니다.
    - 가능한 여러 응답 구조를 방어적으로 처리합니다.
    - 실패 시 None 반환.
    """
    try:
        # 지연 임포트: 패키지가 없거나 버전이 낮아도 전체 스크립트가 죽지 않도록
        try:
            from google import genai as google_genai  # 새로운 Client API (google-genai 패키지)
        except Exception as e:
            print(f"[Images API] 새 Client 임포트 실패: {e}")
            print("   -> requirements.txt에 'google-genai' 추가 후 설치가 필요합니다.")
            return None

        # 클라이언트 초기화 (v1)
        try:
            client = google_genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))
        except Exception as e:
            print(f"[Images API] Client 생성 실패: {e}")
            return None

        try:
            from google.genai import types as google_types
        except Exception as e:
            print(f"[Images API] types 임포트 실패: {e}")
            return None

        # 권장: 완전한 버전 ID 사용 (공식 문서 권고)
        model_name = "imagen-4.0-generate-001"  # 대안: "imagen-3.0-generate-002"
        print(f"[Images API] 모델 시도: {model_name}")

        resp = client.models.generate_images(
            model=model_name,
            prompt=detailed_prompt,
            config=google_types.GenerateImagesConfig(number_of_images=1)
        )

        # SDK 샘플 형식 파싱
        if getattr(resp, 'generated_images', None):
            img_obj = resp.generated_images[0].image
            img_bytes = getattr(img_obj, 'image_bytes', None) or getattr(img_obj, 'imageBytes', None)
            if img_bytes:
                return img_bytes

        print("[Images API] 응답에서 generated_images를 찾지 못했습니다.")
        return None
    except Exception as e:
        print(f"[Images API] 예기치 못한 오류: {e}")
        return None

# --- 데모 실행 파이프라인 ---
def run_automatic_image_pipeline(user_idea: str, generate_image: bool = False, save_image: bool = False):
    """
    1단계와 2단계를 자동으로 연결(chaining)하여 실행합니다.
    
    Args:
        user_idea: 사용자의 간단한 아이디어
        generate_image: True면 2단계(이미지 생성)도 실행
        save_image: True면 생성된 이미지를 파일로 저장
    """
    print("\n" + "🚀" * 30)
    print(f"🚀 자동 파이프라인 시작: '{user_idea}'")
    print("🚀" * 30)
    
    # 1단계 실행
    detailed_prompt = generate_detailed_prompt(user_idea)
    
    if not detailed_prompt:
        print("\n❌ 프롬프트 생성에 실패했습니다.")
        return
    
    # 2단계 실행 (선택적)
    if generate_image:
        image_data = generate_image_from_prompt(
            detailed_prompt, 
            save_path="generated_image.png" if save_image else None
        )
        
        if image_data:
            print("\n" + "="*60)
            print("--- 최종 결과: 자동 생성된 이미지 ---")
            print("="*60)
            try:
                img = PIL_Image.open(io.BytesIO(image_data))
                print(f"이미지 크기: {img.size[0]}x{img.size[1]} 픽셀")
                if save_image:
                    print("💾 'generated_image.png' 파일로 저장되었습니다.")
                else:
                    print("💡 이미지를 표시하려면 Jupyter Notebook이나 GUI 환경에서 실행하세요.")
            except Exception as e:
                print(f"⚠️  이미지 표시 중 오류: {e}")
        else:
            print("\n⚠️  이미지 생성은 실패했지만, 상세 프롬프트는 성공적으로 생성되었습니다.")
            print("   생성된 프롬프트를 다른 이미지 생성 도구(Stable Diffusion, DALL-E 등)에 사용할 수 있습니다.")
    else:
        print("\n" + "="*60)
        print("--- 최종 결과: 상세 프롬프트 ---")
        print("="*60)
        print("\n💡 이 프롬프트를 사용하여 이미지를 생성할 수 있습니다:")
        print(f"\n{detailed_prompt}\n")
        print("\n💡 2단계(이미지 생성)를 실행하려면 run_automatic_image_pipeline() 호출 시")
        print("   generate_image=True 옵션을 추가하세요.")


# ==================================
# 🚀 데모 실행
# ==================================
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🎨 이미지 프롬프트 생성기")
    print("="*60)
    print("\n간단한 아이디어를 입력하면 상세한 이미지 프롬프트로 변환합니다.")
    print("예시: '도서관에서 책 더미 위에 잠자는 고양이'")
    print("\n" + "-"*60)
    
    # 사용자 입력 받기
    while True:
        user_input = input("\n💭 이미지 아이디어를 입력하세요 (종료: 'quit' 또는 'exit'): ").strip()
        
        if not user_input:
            print("⚠️  입력이 비어있습니다. 다시 입력해주세요.")
            continue
        
        if user_input.lower() in ['quit', 'exit', 'q', '종료']:
            print("\n👋 프로그램을 종료합니다.")
            break
        
        print(f"\n✅ 입력된 아이디어: '{user_input}'")
        print("-"*60)
        
        # 이미지 생성 여부 확인
        generate_img = input("\n🖼️  이미지도 생성하시겠습니까? (y/n, 기본값: n): ").strip().lower()
        generate_image = generate_img in ['y', 'yes', '예', 'ㅇ']
        
        save_image = False
        if generate_image:
            save_img = input("💾 생성된 이미지를 파일로 저장하시겠습니까? (y/n, 기본값: y): ").strip().lower()
            save_image = save_img not in ['n', 'no', '아니오', 'ㄴ']
        
        # 파이프라인 실행
        try:
            run_automatic_image_pipeline(
                user_input, 
                generate_image=generate_image, 
                save_image=save_image
            )
        except KeyboardInterrupt:
            print("\n\n⚠️  사용자에 의해 중단되었습니다.")
            break
        except Exception as e:
            print(f"\n❌ 오류 발생: {e}")
            import traceback
            print(f"[상세 오류]: {traceback.format_exc()}")
        
        # 계속 진행 여부 확인
        continue_input = input("\n\n🔄 다른 아이디어를 입력하시겠습니까? (y/n, 기본값: y): ").strip().lower()
        if continue_input in ['n', 'no', '아니오', 'ㄴ']:
            print("\n👋 프로그램을 종료합니다.")
            break
        
        print("\n" + "="*60 + "\n")

