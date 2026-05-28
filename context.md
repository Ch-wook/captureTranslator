# CaptureTranslator Context

## Project Overview
화면의 특정 영역을 캡처하여 이미지 내의 텍스트를 추출(OCR)하고, 이를 한국어로 번역해주는 Windows 기반 데스크톱 애플리케이션입니다. 

## Architecture
- **Language/Environment**: Python 3.x, Windows
- **GUI Framework**: PyQt6
- **OCR Engine**: Tesseract (pytesseract)
- **Translation Engine**: Google Gemini API (google-genai)

## Core Files
- `main.py`: 애플리케이션 진입점 및 시스템 트레이 아이콘 구현. 사용자가 트레이 아이콘을 통해 설정 및 캡처 기능을 호출합니다.
- `capture_window.py`: 사용자가 화면 영역을 선택할 수 있게 해주는 투명 오버레이 윈도우. 반투명한 화면에서 마우스 드래그로 영역을 지정합니다.
- `ocr_translator.py`: 캡처된 이미지를 Tesseract로 인식하고, 인식된 텍스트를 Gemini API에 전달하여 번역 결과를 반환하는 핵심 비즈니스 로직.
- `config.json`: 애플리케이션 설정 파일. Gemini API Key, Tesseract 설치 경로 등이 저장됩니다.
- `run.bat`: 파이썬 스크립트를 편리하게 실행하기 위한 배치 파일.
- `build_exe.bat`: PyInstaller를 사용하여 사용자가 파이썬 환경 없이 바로가기로 실행할 수 있도록 `.exe` 단일 프로그램으로 빌드하는 스크립트.

## Current Status
- 기본 기능(화면 캡처, OCR, Gemini 번역) 연동 완료.
- 트레이 아이콘을 통한 백그라운드 상주 및 메뉴 동작 구현.
- 사용자가 사이트(Github Release)에서 다운로드하여 별도 설치 없이 바로가기 형태로 편하게 쓸 수 있도록 PyInstaller 빌드 환경 구성 완료.
