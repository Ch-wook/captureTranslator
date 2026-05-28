import sys
import json
import os
import keyboard
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QSlider, QTextEdit, QGraphicsDropShadowEffect,
    QInputDialog, QMessageBox, QScrollArea, QFrame
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, pyqtSlot, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QColor, QIcon, QFontDatabase, QPalette, QLinearGradient, QPainter

from capture_window import CaptureWindow
from ocr_translator import process_image

# ──────────────────────────────────────────────────────────────────
#  상수 & 설정
# ──────────────────────────────────────────────────────────────────
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
DEFAULT_HOTKEY = "ctrl+shift+t"

# ──────────────────────────────────────────────────────────────────
#  다크 테마 QSS (글래스모피즘 + 그라데이션)
# ──────────────────────────────────────────────────────────────────
DARK_STYLE = """
* {
    font-family: 'Segoe UI', 'Malgun Gothic', sans-serif;
}
QMainWindow, QWidget#centralWidget, QWidget#resultRoot {
    background: #0f0f1e;
}
QLabel {
    color: #dcdce5;
    background: transparent;
}
QLabel#titleLabel {
    font-size: 22px;
    font-weight: 700;
    color: #a78bfa;
}
QLabel#subtitleLabel {
    font-size: 12px;
    color: #7e7e99;
    margin-bottom: 6px;
}
QLabel#hotkeyBadge {
    font-size: 18px;
    font-weight: 700;
    color: #ffffff;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6c5ce7, stop:1 #00cec9);
    border-radius: 10px;
    padding: 10px 24px;
}
QLabel#sectionHeader {
    font-size: 11px;
    font-weight: 700;
    color: #a78bfa;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 4px;
}

/* ── 카드 스타일 ── */
QFrame#card {
    background: #181830;
    border: 1px solid #2a2a4a;
    border-radius: 12px;
    padding: 16px;
}

/* ── 버튼 ── */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6c5ce7, stop:1 #a855f7);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #7c6cf7, stop:1 #b865ff);
}
QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #5c4cd7, stop:1 #9845e7);
}
QPushButton#secondaryBtn {
    background: #1e1e3a;
    border: 1px solid #33335a;
    color: #ccccdd;
}
QPushButton#secondaryBtn:hover {
    background: #28284a;
    border: 1px solid #44447a;
}
QPushButton#captureBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00b894, stop:1 #00cec9);
    font-size: 14px;
    padding: 12px 28px;
    border-radius: 10px;
}
QPushButton#captureBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00d8a4, stop:1 #00ded9);
}
QPushButton#fontBtn {
    background: #1e1e3a;
    border: 1px solid #33335a;
    color: #ccccdd;
    padding: 6px 14px;
    font-size: 13px;
    border-radius: 6px;
    min-width: 36px;
}
QPushButton#fontBtn:hover {
    background: #28284a;
}

/* ── 텍스트 에어리어 ── */
QTextEdit {
    background: #1a1a32;
    border: 1px solid #2e2e50;
    border-radius: 8px;
    color: #c8c8d8;
    padding: 12px;
    font-size: 14px;
    line-height: 1.6;
    selection-background-color: #6c5ce7;
}
QTextEdit#koreanText {
    background: #1a1a32;
    color: #f0f0ff;
    font-weight: 500;
    font-size: 17px;
}

/* ── 슬라이더 ── */
QSlider::groove:horizontal {
    height: 4px;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #7a5cff;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6c5ce7, stop:1 #a855f7);
    border-radius: 2px;
}

/* ── 스크롤바 ── */
QScrollBar:vertical {
    background: transparent;
    width: 6px;
}
QScrollBar::handle:vertical {
    background: rgba(255, 255, 255, 0.15);
    border-radius: 3px;
    min-height: 30px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
"""


# ──────────────────────────────────────────────────────────────────
#  단축키 감지 스레드
# ──────────────────────────────────────────────────────────────────
class HotkeyThread(QThread):
    hotkey_pressed = pyqtSignal()

    def __init__(self, hotkey_str):
        super().__init__()
        self.hotkey_str = hotkey_str

    def run(self):
        try:
            keyboard.add_hotkey(self.hotkey_str, self._on_hotkey)
            keyboard.wait()
        except Exception as e:
            print(f"[HotkeyThread] {e}")

    def _on_hotkey(self):
        self.hotkey_pressed.emit()

    def stop(self):
        try:
            keyboard.unhook_all()
        except:
            pass
        self.terminate()


# ──────────────────────────────────────────────────────────────────
#  OCR + 번역 워커 스레드
# ──────────────────────────────────────────────────────────────────
class TranslateWorker(QThread):
    finished = pyqtSignal(str, str)   # (en_text, ko_text)

    def __init__(self, image_path):
        super().__init__()
        self.image_path = image_path

    def run(self):
        en, ko = process_image(self.image_path)
        self.finished.emit(en, ko)


# ──────────────────────────────────────────────────────────────────
#  결과 팝업 창 (프리미엄 다크 UI)
# ──────────────────────────────────────────────────────────────────
class ResultWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.en_font_size = 13
        self.ko_font_size = 17
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle("⚡ 번역 결과")
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)
        self.setObjectName("resultRoot")
        self.resize(500, 420)
        self.setMinimumSize(340, 280)
        self.setStyleSheet(DARK_STYLE)
        # 불투명 배경 보장 — 비치는 현상 완전 차단
        self.setAutoFillBackground(True)
        pal = self.palette()
        pal.setColor(QPalette.ColorRole.Window, QColor(15, 15, 30))
        self.setPalette(pal)

        root = QVBoxLayout()
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(10)

        # ── 상단 바: 타이틀 + 글자 크기 ──
        top_bar = QHBoxLayout()
        title = QLabel("번역 결과")
        title.setObjectName("titleLabel")
        title.setStyleSheet("font-size: 16px;")
        top_bar.addWidget(title)
        top_bar.addStretch()

        btn_minus = QPushButton("A-")
        btn_minus.setObjectName("fontBtn")
        btn_minus.clicked.connect(self._font_down)
        btn_plus = QPushButton("A+")
        btn_plus.setObjectName("fontBtn")
        btn_plus.clicked.connect(self._font_up)
        top_bar.addWidget(btn_minus)
        top_bar.addWidget(btn_plus)
        root.addLayout(top_bar)

        # ── 원문 섹션 ──
        lbl_en_header = QLabel("ORIGINAL")
        lbl_en_header.setObjectName("sectionHeader")
        root.addWidget(lbl_en_header)

        self.txt_english = QTextEdit()
        self.txt_english.setReadOnly(True)
        self.txt_english.setPlaceholderText("캡처 후 원문이 여기에 표시됩니다...")
        self.txt_english.setMaximumHeight(120)
        root.addWidget(self.txt_english)

        # ── 번역 섹션 ──
        lbl_ko_header = QLabel("TRANSLATION")
        lbl_ko_header.setObjectName("sectionHeader")
        root.addWidget(lbl_ko_header)

        self.txt_korean = QTextEdit()
        self.txt_korean.setReadOnly(True)
        self.txt_korean.setObjectName("koreanText")
        self.txt_korean.setPlaceholderText("한국어 번역이 여기에 표시됩니다...")
        root.addWidget(self.txt_korean, 1)

        # ── 상태 바 ──
        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet("font-size: 11px; color: #666677;")
        root.addWidget(self.lbl_status)

        self.setLayout(root)
        self._apply_fonts()

    def _apply_fonts(self):
        self.txt_english.setStyleSheet(
            f"font-size: {self.en_font_size}px; "
            f"color: #b0b0c8; background: #1a1a32; "
            f"border: 1px solid #2e2e50; border-radius: 8px; padding: 12px;")
        self.txt_korean.setStyleSheet(
            f"font-size: {self.ko_font_size}px; "
            f"color: #f0f0ff; font-weight: 600; background: #1a1a32; "
            f"border: 1px solid #2e2e50; border-radius: 8px; padding: 12px;")

    def _font_up(self):
        self.en_font_size = min(32, self.en_font_size + 2)
        self.ko_font_size = min(42, self.ko_font_size + 2)
        self._apply_fonts()

    def _font_down(self):
        self.en_font_size = max(9, self.en_font_size - 2)
        self.ko_font_size = max(11, self.ko_font_size - 2)
        self._apply_fonts()

    def show_loading(self):
        self.txt_english.setText("")
        self.txt_korean.setText("")
        self.lbl_status.setText("⏳  텍스트를 인식하고 번역하는 중...")
        self.lbl_status.setStyleSheet("font-size: 11px; color: #00cec9;")
        self.show()
        self.raise_()
        self.activateWindow()

    def show_result(self, en_text, ko_text):
        self.txt_english.setText(en_text)
        self.txt_korean.setText(ko_text)
        self.lbl_status.setText("✅  번역 완료")
        self.lbl_status.setStyleSheet("font-size: 11px; color: #00b894;")
        self.show()
        self.raise_()
        self.activateWindow()


# ──────────────────────────────────────────────────────────────────
#  메인 설정 윈도우
# ──────────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    trigger_capture = pyqtSignal()   # 스레드 → GUI 안전 호출용

    def __init__(self):
        super().__init__()
        self.config = self._load_config()
        self.current_hotkey = self.config.get("hotkey", DEFAULT_HOTKEY)

        # 위젯 준비
        self.capture_window = CaptureWindow()
        self.capture_window.capture_completed.connect(self._on_capture_done)

        self.result_window = ResultWindow()
        self.worker = None

        # 스레드 안전 시그널
        self.trigger_capture.connect(self._start_capture)

        # 단축키
        self.hotkey_thread = None
        self._start_hotkey()

        self._build_ui()

    # ── config I/O ──
    def _load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {"hotkey": DEFAULT_HOTKEY}

    def _save_config(self):
        self.config["hotkey"] = self.current_hotkey
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False)

    # ── 단축키 ──
    def _start_hotkey(self):
        if self.hotkey_thread:
            self.hotkey_thread.stop()
        self.hotkey_thread = HotkeyThread(self.current_hotkey)
        self.hotkey_thread.hotkey_pressed.connect(lambda: self.trigger_capture.emit())
        self.hotkey_thread.start()

    # ── UI 구성 ──
    def _build_ui(self):
        self.setWindowTitle("Capture Translator")
        self.setFixedSize(420, 480)
        self.setStyleSheet(DARK_STYLE)

        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        central = QWidget()
        central.setObjectName("centralWidget")
        root = QVBoxLayout()
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(8)

        # ── 타이틀 ──
        title = QLabel("Capture Translator")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        subtitle = QLabel("화면을 캡처하여 즉시 번역합니다")
        subtitle.setObjectName("subtitleLabel")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(subtitle)

        root.addSpacing(10)

        # ── 단축키 카드 ──
        hotkey_card = QFrame()
        hotkey_card.setObjectName("card")
        hk_layout = QVBoxLayout()
        hk_layout.setSpacing(12)

        hk_header = QLabel("⌨️  단축키")
        hk_header.setObjectName("sectionHeader")
        hk_layout.addWidget(hk_header)

        self.lbl_hotkey = QLabel(self.current_hotkey.upper().replace("+", " + "))
        self.lbl_hotkey.setObjectName("hotkeyBadge")
        self.lbl_hotkey.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hk_layout.addWidget(self.lbl_hotkey)

        btn_change = QPushButton("단축키 변경")
        btn_change.setObjectName("secondaryBtn")
        btn_change.clicked.connect(self._change_hotkey)
        hk_layout.addWidget(btn_change)

        hotkey_card.setLayout(hk_layout)
        root.addWidget(hotkey_card)

        root.addSpacing(6)

        # ── 사용법 카드 ──
        guide_card = QFrame()
        guide_card.setObjectName("card")
        g_layout = QVBoxLayout()
        g_layout.setSpacing(6)

        g_header = QLabel("📖  사용 방법")
        g_header.setObjectName("sectionHeader")
        g_layout.addWidget(g_header)

        steps = [
            "1.  단축키를 누르면 화면이 어두워집니다",
            "2.  번역할 영역을 마우스로 드래그합니다",
            "3.  자동으로 텍스트를 인식 + 번역합니다",
            "4.  결과 창에서 글자 크기를 조절할 수 있습니다",
        ]
        for s in steps:
            lbl = QLabel(s)
            lbl.setStyleSheet("font-size: 12px; color: #9999aa; padding: 2px 0;")
            g_layout.addWidget(lbl)

        guide_card.setLayout(g_layout)
        root.addWidget(guide_card)

        root.addStretch()

        # ── 캡처 버튼 ──
        btn_capture = QPushButton("📸  캡처 번역 시작")
        btn_capture.setObjectName("captureBtn")
        btn_capture.clicked.connect(self._start_capture)
        root.addWidget(btn_capture)

        # ── 하단 ──
        footer = QLabel("Capture Translator v1.0")
        footer.setStyleSheet("font-size: 10px; color: #444455;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(footer)

        central.setLayout(root)
        self.setCentralWidget(central)

    # ── 이벤트 핸들러 ──
    def _change_hotkey(self):
        new_hotkey, ok = QInputDialog.getText(
            self, '단축키 설정',
            '새 단축키를 입력하세요\n(예: ctrl+shift+t, alt+x):')
        if ok and new_hotkey.strip():
            new_hotkey = new_hotkey.strip().lower()
            try:
                keyboard.parse_hotkey(new_hotkey)
                self.current_hotkey = new_hotkey
                self.lbl_hotkey.setText(new_hotkey.upper().replace("+", " + "))
                self._save_config()
                self._start_hotkey()
                QMessageBox.information(self, "성공",
                                        f"단축키가  {new_hotkey.upper()}  로 변경되었습니다.")
            except Exception as e:
                QMessageBox.warning(self, "오류", f"잘못된 단축키입니다:\n{e}")

    @pyqtSlot()
    def _start_capture(self):
        if not self.capture_window.isVisible():
            self.capture_window.show()

    def _on_capture_done(self, image_path):
        """캡처 완료 → 별도 스레드에서 OCR + 번역 수행"""
        self.result_window.show_loading()

        self.worker = TranslateWorker(image_path)
        self.worker.finished.connect(self._on_translate_done)
        self.worker.start()

    def _on_translate_done(self, en_text, ko_text):
        self.result_window.show_result(en_text, ko_text)

    def closeEvent(self, event):
        if self.hotkey_thread:
            self.hotkey_thread.stop()
        super().closeEvent(event)


# ──────────────────────────────────────────────────────────────────
#  엔트리 포인트
# ──────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle("Fusion")   # Fusion 스타일 → 다크 테마 적용에 적합

    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    win = MainWindow()
    win.show()
    sys.exit(app.exec())
