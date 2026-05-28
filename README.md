# CaptureTranslator

CaptureTranslator는 화면의 특정 영역을 캡처하여 이미지 내 텍스트를 인식(OCR)하고, 이를 한국어로 번역하여 보여주는 Windows 데스크톱 애플리케이션입니다. 번역 엔진으로는 최신 Google Gemini API를 활용합니다.

## ✨ 주요 기능
- **화면 캡처**: 반투명 오버레이를 통해 원하는 화면 영역을 드래그하여 손쉽게 캡처.
- **강력한 OCR**: Tesseract OCR을 기반으로 이미지에서 텍스트를 정확하게 추출.
- **AI 번역**: Google Gemini API를 사용하여 문맥에 맞는 자연스러운 한국어 번역 결과 제공.
- **백그라운드 실행**: 시스템 트레이에 상주하여 언제든 단축키(예정)나 클릭 한 번으로 빠르게 호출.

## 🚀 다운로드 및 설치 (일반 사용자)
Python 환경을 설정할 필요 없이 바로 사용하고 싶으시다면, 아래 방법을 따라주세요. (포터블 방식)

1. [Releases] 페이지에서 최신 버전의 `CaptureTranslator.zip` 압축 파일을 다운로드합니다. (준비 중)
2. 다운로드한 파일의 압축을 해제합니다.
3. 압축 해제된 폴더 안의 `CaptureTranslator.exe` 파일을 우클릭하여 **[보내기] -> [바탕 화면에 바로 가기 만들기]**를 클릭합니다.
4. 바탕화면에 생성된 바로가기 아이콘을 더블클릭하여 바로 프로그램을 실행합니다! 🎉

*(초기 실행 시 시스템 트레이 아이콘을 우클릭하여 `설정` 메뉴에서 **Gemini API Key**와 **Tesseract 경로**를 반드시 입력해주세요.)*

## 💻 직접 빌드 및 개발 (개발자)

### 사전 요구사항
- Python 3.9 이상
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) 설치 (Windows 용)

### 설치 방법
```bash
git clone https://github.com/yourusername/CaptureTranslator.git
cd CaptureTranslator
pip install -r requirements.txt
```

### 실행
```bash
python main.py
```
또는 동봉된 `run.bat` 파일을 실행하세요.

### `.exe` 단일 파일로 패키징하기 (빌드)
이 프로젝트를 직접 `exe` 파일로 만들어서 다른 컴퓨터에서 바로 실행되게 만들고 싶다면, 동봉된 빌드 스크립트를 사용하세요.

```bash
# 빌드 스크립트 실행
build_exe.bat
```
빌드가 완료되면 `dist/CaptureTranslator` 폴더 내에 `.exe` 프로그램이 생성됩니다!

## ⚙️ 설정 가이드
최초 실행 시 트레이 아이콘을 우클릭하고 **[설정]** 메뉴를 열어 아래 정보를 입력하고 저장해야 정상 동작합니다.
1. **Gemini API Key**: [Google AI Studio](https://aistudio.google.com/)에서 무료로 발급받은 API 키를 입력.
2. **Tesseract Path**: Tesseract OCR이 설치된 `tesseract.exe` 경로 입력. (예: `C:\Program Files\Tesseract-OCR\tesseract.exe`)

---
**License**: MIT License
