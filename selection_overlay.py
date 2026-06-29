import sys
from PyQt6.QtCore import Qt, QRect, QPoint, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QGuiApplication, QFont, QCursor
from PyQt6.QtWidgets import QWidget

class SelectionOverlay(QWidget):
    """
    A full-screen transparent overlay that lets the user click and drag
    to select a rectangular region of the screen.
    """
    area_selected = pyqtSignal(QRect)
    cancelled = pyqtSignal()

    def __init__(self):
        super().__init__()
        
        # Enable frameless, always-on-top, tool window (doesn't show in taskbar)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        
        # Enable transparent background
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setCursor(QCursor(Qt.CursorShape.CrossCursor))
        
        self.start_pos = QPoint()
        self.current_pos = QPoint()
        self.is_selecting = False

        # Geometery covering all monitors
        self.reset_to_virtual_geometry()

    def reset_to_virtual_geometry(self):
        """Spans the widget over the entire virtual desktop space (all screens)."""
        screen_geometry = QRect()
        for screen in QGuiApplication.screens():
            screen_geometry = screen_geometry.united(screen.geometry())
        self.setGeometry(screen_geometry)

    def showEvent(self, event):
        super().showEvent(event)
        self.reset_to_virtual_geometry()
        self.activateWindow()
        self.raise_()
        self.setFocus()

    def keyPressEvent(self, event):
        # Allow cancellation via Escape key
        if event.key() == Qt.Key.Key_Escape:
            self.cancelled.emit()
            self.close()
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.position().toPoint()
            self.current_pos = self.start_pos
            self.is_selecting = True
            self.update()

    def mouseMoveEvent(self, event):
        if self.is_selecting:
            self.current_pos = event.position().toPoint()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.is_selecting:
            self.is_selecting = False
            self.current_pos = event.position().toPoint()
            
            # Normalize the rectangle (handles dragging in any direction)
            selection_rect = QRect(self.start_pos, self.current_pos).normalized()
            
            # Prevent zero-size selections
            if selection_rect.width() > 5 and selection_rect.height() > 5:
                # Convert coordinates to absolute screen space
                global_rect = QRect(
                    self.mapToGlobal(selection_rect.topLeft()),
                    self.mapToGlobal(selection_rect.bottomRight())
                )
                self.area_selected.emit(global_rect)
            else:
                self.cancelled.emit()
                
            self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw semi-transparent dark mask over the screen
        mask_color = QColor(0, 0, 0, 140) # Darken screen by ~55%
        painter.fillRect(self.rect(), mask_color)

        if self.is_selecting:
            selection_rect = QRect(self.start_pos, self.current_pos).normalized()

            # "Cut out" the selection rect so it appears fully bright
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            painter.fillRect(selection_rect, Qt.GlobalColor.transparent)

            # Restore normal blending for overlay/borders
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            
            # Draw beautiful border: 1px inner white border, 2px outer blue accent border
            outer_pen = QPen(QColor("#0078d4"), 2, Qt.PenStyle.SolidLine)
            painter.setPen(outer_pen)
            painter.drawRect(selection_rect)
            
            inner_pen = QPen(QColor("#ffffff"), 1, Qt.PenStyle.DashLine)
            painter.setPen(inner_pen)
            painter.drawRect(selection_rect)

            # Draw size text box near mouse position
            size_text = f"{selection_rect.width()} x {selection_rect.height()}"
            font = QFont("Segoe UI", 10, QFont.Weight.Bold)
            painter.setFont(font)
            
            # Draw text with dark background pill
            text_rect = painter.fontMetrics().boundingRect(size_text)
            text_rect.adjust(-6, -4, 6, 4) # Add padding
            
            # Position box slightly offset from mouse cursor
            text_pos = self.current_pos + QPoint(15, 15)
            text_rect.moveTo(text_pos)
            
            # Ensure text fits on screen
            if text_rect.right() > self.rect().right():
                text_rect.moveRight(self.current_pos.x() - 15)
            if text_rect.bottom() > self.rect().bottom():
                text_rect.moveBottom(self.current_pos.y() - 15)
                
            painter.setBrush(QColor("#1e1e1e"))
            painter.setPen(QPen(QColor("#3d3d3d"), 1))
            painter.drawRoundedRect(text_rect, 4, 4)
            
            painter.setPen(QColor("#ffffff"))
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, size_text)
        else:
            # Draw brief instruction text in center of screen
            font = QFont("Segoe UI", 16, QFont.Weight.Medium)
            painter.setFont(font)
            instruction = "Click and drag to select magnification area\nPress ESC to cancel"
            
            # Shadow
            painter.setPen(QColor(0, 0, 0, 180))
            painter.drawText(self.rect().adjusted(2, 2, 2, 2), Qt.AlignmentFlag.AlignCenter, instruction)
            
            # Main white text
            painter.setPen(QColor("#ffffff"))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, instruction)
