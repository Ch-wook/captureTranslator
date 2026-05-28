import asyncio
import os
import threading
from deep_translator import GoogleTranslator
from PIL import Image, ImageEnhance

def _upscale_and_enhance(input_path):
    """OCR 인식률 극대화를 위해 이미지를 업스케일링 및 대비/선명도 조정"""
    try:
        img = Image.open(input_path)
        
        # 1. 해상도 3배 뻥튀기 (LANCZOS 필터링을 사용하여 깨짐 방지)
        new_size = (img.width * 3, img.height * 3)
        img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # 2. 대비(Contrast) 증가시켜 글자를 뚜렷하게 만듦
        contrast_enhancer = ImageEnhance.Contrast(img)
        img = contrast_enhancer.enhance(1.5)
        
        # 3. 선명도(Sharpness) 증가
        sharpness_enhancer = ImageEnhance.Sharpness(img)
        img = sharpness_enhancer.enhance(2.0)
        
        output_path = os.path.join(os.path.dirname(input_path), "capture_upscaled.png")
        img.save(output_path)
        return output_path
    except Exception as e:
        print(f"[업스케일링 오류] {e}")
        return input_path  # 실패 시 원본 그대로 사용

def _run_winrt_ocr(abs_path):
    """별도 스레드에서 새 이벤트 루프를 만들어 WinRT OCR을 수행한다."""
    async def _ocr():
        from winrt.windows.storage import StorageFile
        from winrt.windows.graphics.imaging import BitmapDecoder
        from winrt.windows.media.ocr import OcrEngine
        from winrt.windows.globalization import Language

        file = await StorageFile.get_file_from_path_async(abs_path)
        stream = await file.open_async(0)  # FileAccessMode.Read
        decoder = await BitmapDecoder.create_async(stream)
        bitmap = await decoder.get_software_bitmap_async()

        # ko-KR 엔진은 영어를 포함하여 매우 훌륭한 범용 인식을 제공함
        lang = Language("ko-KR")
        engine = OcrEngine.try_create_from_language(lang)
        if engine is None:
            return "[오류] Windows OCR 엔진 초기화 실패\nko-KR 언어 팩이 설치되어 있는지 확인하세요."
        
        result = await engine.recognize_async(bitmap)
        return result.text

    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_ocr())
    finally:
        loop.close()

def extract_text_from_image(file_path):
    """이미지에서 텍스트를 추출한다. (동기 호출)"""
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path):
        return "[오류] 캡처 파일을 찾을 수 없습니다."

    try:
        result = [None]
        error = [None]
        
        def worker():
            try:
                # 1. OCR 전처리: 이미지 업스케일링 적용
                enhanced_path = _upscale_and_enhance(abs_path)
                
                # 2. OCR 수행
                result[0] = _run_winrt_ocr(enhanced_path)
                
                # 3. 임시 생성된 업스케일링 파일 삭제 (선택 사항)
                if enhanced_path != abs_path and os.path.exists(enhanced_path):
                    try:
                        os.remove(enhanced_path)
                    except:
                        pass
                        
            except Exception as e:
                error[0] = str(e)
        
        t = threading.Thread(target=worker)
        t.start()
        t.join(timeout=15)  # 최대 15초 대기
        
        if error[0]:
            return f"[OCR 오류] {error[0]}"
        if result[0] is None:
            return "[오류] OCR 처리 시간이 초과되었습니다."
        return result[0]
    except Exception as e:
        return f"[OCR 오류] {str(e)}"

def translate_en_to_ko(text):
    """deep-translator를 사용하여 영어를 한국어로 번역"""
    if not text or not text.strip():
        return ""
    # 오류 메시지는 번역하지 않음
    if text.startswith("[오류]") or text.startswith("[OCR 오류]"):
        return text
    try:
        translated = GoogleTranslator(source='en', target='ko').translate(text)
        return translated if translated else "[번역 결과 없음]"
    except Exception as e:
        return f"[번역 오류] {str(e)}"

def process_image(file_path):
    """캡처된 이미지를 OCR + 번역하여 (원문, 번역) 튜플을 반환"""
    extracted_text = extract_text_from_image(file_path)

    if not extracted_text or not extracted_text.strip():
        return "인식된 텍스트가 없습니다.", "캡처 영역에서 텍스트를 찾지 못했습니다.\n다시 시도해 주세요."

    korean_text = translate_en_to_ko(extracted_text)
    return extracted_text, korean_text
