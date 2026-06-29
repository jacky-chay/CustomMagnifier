import sys
import platform
from PyQt6.QtCore import Qt, QRect, QPoint, QTimer, QSize
from PyQt6.QtGui import QPainter, QColor, QPen, QGuiApplication, QPolygon, QPixmap, QCursor
from PyQt6.QtWidgets import QWidget

# Platform-specific check for Windows API
IS_WINDOWS = platform.system() == "Windows"
if IS_WINDOWS:
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    GWL_EXSTYLE = -20
    WS_EX_TRANSPARENT = 0x00000020
    WS_EX_LAYERED = 0x00080000

class MagnifierWindow(QWidget):
    """
    The window that displays the magnified view of the selected area.
    Can be configured as a standard window or a borderless click-through overlay.
    """
    def __init__(self, parent_controller=None):
        super().__init__()
        self.controller = parent_controller
        self.source_rect = None
        self.zoom_factor = 2.0  # 200%
        self.fps = 60
        self.show_cursor = True
        self.lock_aspect_ratio = True
        self.is_click_through = False
        self.is_always_on_top = True
        self.is_frozen = False
        
        self.setWindowTitle("Magnified View")
        self.setMinimumSize(100, 100)
        
        # State variables for dragging in frameless mode
        self.drag_position = QPoint()
        self.captured_pixmap = None
        
        # Setup high-resolution refresh timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_capture)
        
        # Initialize default flags
        self.apply_window_settings()
        
    def set_source_rect(self, rect):
        """Set the target screen region to magnify."""
        self.source_rect = rect
        if rect:
            # Resize magnifier window to match source rect size scaled by zoom factor
            target_w = int(rect.width() * self.zoom_factor)
            target_h = int(rect.height() * self.zoom_factor)
            
            # Bound window dimensions to avoid filling screen accidentally
            screen_geo = QGuiApplication.primaryScreen().geometry()
            target_w = min(target_w, int(screen_geo.width() * 0.8))
            target_h = min(target_h, int(screen_geo.height() * 0.8))
            
            self.resize(target_w, target_h)
            self.move(0, 0)
            self.update_capture(force=True)

    def set_zoom(self, zoom):
        """Adjust the magnification zoom factor."""
        self.zoom_factor = zoom
        if self.source_rect and not self.is_frozen:
            # Optionally resize window if aspect ratio locked
            if self.lock_aspect_ratio:
                # Maintain width-based scaling
                w = self.width()
                aspect = self.source_rect.width() / self.source_rect.height()
                h = int(w / aspect)
                self.resize(w, h)
            self.update_capture(force=True)

    def set_fps(self, fps):
        """Set the capture framerate."""
        self.fps = fps
        if self.timer.isActive():
            self.timer.setInterval(int(1000 / self.fps))

    def set_freeze(self, freeze):
        """Freeze or resume screen updates."""
        self.is_frozen = freeze
        if freeze:
            self.timer.stop()
        else:
            self.timer.start(int(1000 / self.fps))
            self.update_capture(force=True)

    def start_capture(self):
        """Start the capture timer."""
        if not self.is_frozen:
            self.timer.start(int(1000 / self.fps))

    def stop_capture(self):
        """Stop the capture timer."""
        self.timer.stop()

    def update_capture(self, force=False):
        """Grabs the screen target and triggers repaint."""
        if self.is_frozen and not force:
            return

        if not self.source_rect:
            return

        screen = QGuiApplication.primaryScreen()
        if screen:
            # Capture the target screen region
            self.captured_pixmap = screen.grabWindow(
                0,
                self.source_rect.x(),
                self.source_rect.y(),
                self.source_rect.width(),
                self.source_rect.height()
            )
            self.update()

    def apply_window_settings(self):
        """Configure always-on-top, frameless, and click-through window styles."""
        # Save previous geometry to restore after changing flags
        old_geo = self.geometry()
        was_visible = self.isVisible()

        flags = Qt.WindowType.Window
        
        # Frameless is required for click-through
        if self.is_click_through:
            flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint
        else:
            # Standard window with min/max, close, always on top options
            flags = Qt.WindowType.Window | Qt.WindowType.WindowCloseButtonHint | Qt.WindowType.WindowMinimizeButtonHint
            if self.is_always_on_top:
                flags |= Qt.WindowType.WindowStaysOnTopHint

        self.setWindowFlags(flags)
        
        # Style sheet accent border when borderless
        if self.is_click_through:
            self.setStyleSheet("border: 2px solid #0078d4; background-color: black;")
        else:
            self.setStyleSheet("border: none; background-color: black;")

        # Re-show and restore position (changing flags hides the widget in Qt)
        if was_visible:
            self.show()
            self.setGeometry(old_geo)

        # Apply native click-through attribute on Windows
        if IS_WINDOWS:
            self.apply_windows_click_through()
            self.apply_windows_exclude_from_capture()

    def apply_windows_click_through(self):
        """Using Windows API to toggle transparent mouse event pass-through."""
        hwnd = int(self.winId())
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        
        if self.is_click_through:
            # Add transparent & layered window styles
            style |= (WS_EX_TRANSPARENT | WS_EX_LAYERED)
        else:
            # Remove transparent style
            style &= ~WS_EX_TRANSPARENT
            
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        # Force refresh window structure
        user32.SetWindowPos(
            hwnd, 0, 0, 0, 0, 0,
            0x0001 | 0x0002 | 0x0004 | 0x0020 # SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_FRAMECHANGED
        )

    def apply_windows_exclude_from_capture(self):
        """Uses Windows API to exclude this window from screen capture, preventing recursion."""
        hwnd = int(self.winId())
        # WDA_EXCLUDEFROMCAPTURE = 0x00000011 (17)
        user32.SetWindowDisplayAffinity(hwnd, 0x00000011)

    def set_click_through(self, enabled):
        """Toggle click-through mode."""
        self.is_click_through = enabled
        self.apply_window_settings()

    def set_always_on_top(self, enabled):
        """Toggle always-on-top mode."""
        self.is_always_on_top = enabled
        self.apply_window_settings()

    def resizeEvent(self, event):
        # Keep aspect ratio lock
        if self.lock_aspect_ratio and self.source_rect:
            if getattr(self, '_in_resize', False):
                super().resizeEvent(event)
                return
            self._in_resize = True
            try:
                aspect = self.source_rect.width() / self.source_rect.height()
                w = event.size().width()
                h = int(w / aspect)
                self.resize(w, h)
            finally:
                self._in_resize = False
        else:
            super().resizeEvent(event)

    def mousePressEvent(self, event):
        # Dragging support for borderless window (when click-through is off)
        if event.button() == Qt.MouseButton.LeftButton and not self.is_click_through:
            self.drag_position = event.position().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and not self.is_click_through:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # Draw black fallback background
        painter.fillRect(self.rect(), QColor("#000000"))

        if self.captured_pixmap and not self.captured_pixmap.isNull():
            # Draw the captured screen content scaled to the window size
            painter.drawPixmap(self.rect(), self.captured_pixmap)

            # Manually draw the cursor if enabled and inside the source region
            if self.show_cursor and self.source_rect:
                cursor_pos = QCursor.pos()
                if self.source_rect.contains(cursor_pos):
                    # Map cursor to relative space inside target rect
                    rel_x = cursor_pos.x() - self.source_rect.x()
                    rel_y = cursor_pos.y() - self.source_rect.y()
                    
                    # Calculate scaling
                    scale_x = self.width() / self.source_rect.width()
                    scale_y = self.height() / self.source_rect.height()
                    
                    draw_x = int(rel_x * scale_x)
                    draw_y = int(rel_y * scale_y)
                    
                    # Draw a standard cursor outline
                    painter.save()
                    painter.setBrush(Qt.GlobalColor.white)
                    painter.setPen(QPen(Qt.GlobalColor.black, 1.5))
                    
                    # Pointer polygon
                    cursor_poly = QPolygon([
                        QPoint(draw_x, draw_y),
                        QPoint(draw_x, draw_y + 15),
                        QPoint(draw_x + 4, draw_y + 11),
                        QPoint(draw_x + 8, draw_y + 15),
                        QPoint(draw_x + 10, draw_y + 13),
                        QPoint(draw_x + 6, draw_y + 9),
                        QPoint(draw_x + 10, draw_y + 9),
                    ])
                    painter.drawPolygon(cursor_poly)
                    painter.restore()
        else:
            # Draw helper info text if nothing is selected yet
            painter.setPen(QColor("#858585"))
            font = painter.font()
            font.setPointSize(10)
            painter.setFont(font)
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "No Area Selected\nUse Controller to Select Region"
            )

    def closeEvent(self, event):
        # Notify main controller when window is closed
        if self.controller:
            self.controller.on_magnifier_closed()
        super().closeEvent(event)
