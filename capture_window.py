import sys
import os
import time
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtCore import Qt, QRect, pyqtSignal, QPoint, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QPixmap


class CaptureWindow(QWidget):
    """화면 전체를 덮는 반투명 오버레이. 마우스 드래그로 영역을 선택하면 캡처 후 시그널을 보낸다."""
    capture_completed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.begin = QPoint()
        self.end = QPoint()
        self.is_capturing = False
        self._setup_window()

    # ------------------------------------------------------------------
    #  초기화
    # ------------------------------------------------------------------
    def _setup_window(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool          # 작업표시줄에 안 뜨게
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.CrossCursor)

    def showEvent(self, event):
        """표시될 때마다 현재 화면 크기를 가져와 전체 영역을 덮는다."""
        screen = QApplication.primaryScreen()
        if screen:
            geo = screen.geometry()
            self.setGeometry(geo)
        self.begin = QPoint()
        self.end = QPoint()
        self.is_capturing = False
        super().showEvent(event)

    # ------------------------------------------------------------------
    #  그리기
    # ------------------------------------------------------------------
    def paintEvent(self, event):
        painter = QPainter(self)

        # 1) 반투명 검정 배경
        painter.fillRect(self.rect(), QColor(0, 0, 0, 100))

        if self.is_capturing:
            rect = QRect(self.begin, self.end).normalized()

            # 2) 선택 영역을 투명하게 (구멍 뚫기)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            painter.fillRect(rect, Qt.GlobalColor.transparent)

            # 3) 선택 영역 테두리 — 밝은 시안 색상
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            pen = QPen(QColor(0, 210, 255), 2)
            pen.setStyle(Qt.PenStyle.SolidLine)
            painter.setPen(pen)
            painter.drawRect(rect)

            # 4) 크기 표시 라벨
            size_text = f"{rect.width()} × {rect.height()}"
            painter.setFont(QFont("Segoe UI", 10))
            painter.setPen(QColor(0, 210, 255))
            painter.drawText(rect.x(), rect.y() - 8, size_text)

        else:
            # 안내 텍스트
            painter.setPen(QColor(200, 200, 200, 180))
            painter.setFont(QFont("Segoe UI", 14))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                             "번역할 영역을 드래그하세요   |   ESC: 취소")

    # ------------------------------------------------------------------
    #  마우스 이벤트
    # ------------------------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.begin = event.position().toPoint()
            self.end = self.begin
            self.is_capturing = True
            self.update()

    def mouseMoveEvent(self, event):
        if self.is_capturing:
            self.end = event.position().toPoint()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.is_capturing:
            self.is_capturing = False
            self.end = event.position().toPoint()
            self.update()
            self._do_capture()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()

    # ------------------------------------------------------------------
    #  캡처 수행
    # ------------------------------------------------------------------
    def _do_capture(self):
        rect = QRect(self.begin, self.end).normalized()

        if rect.width() < 10 or rect.height() < 10:
            self.hide()
            return

        # 오버레이를 먼저 숨긴 뒤 캡처
        self.hide()
        QApplication.processEvents()
        # 잠깐 대기 — 오버레이가 완전히 사라진 후 캡처하기 위해
        time.sleep(0.15)

        screen = QApplication.primaryScreen()
        if screen is None:
            return

        pixmap = screen.grabWindow(0, rect.x(), rect.y(), rect.width(), rect.height())

        save_dir = os.path.dirname(os.path.abspath(__file__))
        save_path = os.path.join(save_dir, "capture_temp.png")
        pixmap.save(save_path)

        self.capture_completed.emit(save_path)
