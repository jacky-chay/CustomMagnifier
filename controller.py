import sys
from PyQt6.QtCore import Qt, QRect, QSize
from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QCheckBox, QSlider, QGroupBox, QApplication
)

from styles import DARK_THEME_QSS
from selection_overlay import SelectionOverlay
from magnifier_window import MagnifierWindow

class MainController(QMainWindow):
    """
    The main control panel for the Screen Magnifier,
    modeled after the Windows 11 Magnifier tool.
    """
    def __init__(self):
        super().__init__()
        self.setObjectName("MainController")
        self.setWindowTitle("Screen Magnifier")
        
        # State variables
        self.zoom_level = 200  # Starts at 200%
        self.target_rect = None
        self.magnifier = None
        self.overlay = None

        self.setup_ui()
        self.setStyleSheet(DARK_THEME_QSS)

    def setup_ui(self):
        # Prevent window resizing
        self.setFixedSize(QSize(360, 450))
        
        # Main widget and layout
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Header Title
        title_label = QLabel("CUSTOM MAGNIFIER", self)
        title_label.setObjectName("TitleLabel")
        main_layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignLeft)

        # Zoom Controls Section
        zoom_widget = QWidget(self)
        zoom_layout = QHBoxLayout(zoom_widget)
        zoom_layout.setContentsMargins(0, 8, 0, 8)
        zoom_layout.setSpacing(15)

        # Zoom label
        self.zoom_label = QLabel(f"{self.zoom_level}%", self)
        self.zoom_label.setObjectName("ZoomLabel")
        self.zoom_label.setMinimumWidth(80)
        self.zoom_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Zoom buttons
        self.btn_zoom_out = QPushButton("−", self)
        self.btn_zoom_out.setProperty("class", "IconButton")
        self.btn_zoom_out.setObjectName("ZoomOutButton")
        self.btn_zoom_out.setToolTip("Zoom Out (Ctrl + Alt + PageDown)")
        self.btn_zoom_out.clicked.connect(self.zoom_out)

        self.btn_zoom_in = QPushButton("+", self)
        self.btn_zoom_in.setProperty("class", "IconButton")
        self.btn_zoom_in.setObjectName("ZoomInButton")
        self.btn_zoom_in.setToolTip("Zoom In (Ctrl + Alt + PageUp)")
        self.btn_zoom_in.clicked.connect(self.zoom_in)

        zoom_layout.addWidget(self.btn_zoom_out)
        zoom_layout.addWidget(self.zoom_label)
        zoom_layout.addWidget(self.btn_zoom_in)
        main_layout.addWidget(zoom_widget, alignment=Qt.AlignmentFlag.AlignCenter)

        # Action Buttons (Select Area, Freeze View)
        action_layout = QHBoxLayout()
        action_layout.setSpacing(10)

        self.btn_select_area = QPushButton("⛶  Select Area", self)
        self.btn_select_area.setObjectName("PrimaryButton")
        self.btn_select_area.setToolTip("Select the region of the screen to magnify")
        self.btn_select_area.clicked.connect(self.start_area_selection)
        action_layout.addWidget(self.btn_select_area)

        self.btn_freeze = QPushButton("⏸  Freeze", self)
        self.btn_freeze.setCheckable(True)
        self.btn_freeze.setToolTip("Freeze the current screen snapshot")
        self.btn_freeze.clicked.connect(self.toggle_freeze)
        action_layout.addWidget(self.btn_freeze)

        main_layout.addLayout(action_layout)

        # Settings Group Box
        settings_group = QGroupBox("Configuration Options", self)
        settings_layout = QVBoxLayout(settings_group)
        settings_layout.setContentsMargins(12, 16, 12, 12)
        settings_layout.setSpacing(10)

        # Checkbox Settings
        self.chk_always_on_top = QCheckBox("Always on Top", self)
        self.chk_always_on_top.setChecked(True)
        self.chk_always_on_top.toggled.connect(self.on_always_on_top_toggled)
        settings_layout.addWidget(self.chk_always_on_top)

        self.chk_click_through = QCheckBox("Click-Through Overlay", self)
        self.chk_click_through.setChecked(False)
        self.chk_click_through.setToolTip("Enable to make the magnifier click-through.\n(Borders will be hidden, modify options here.)")
        self.chk_click_through.toggled.connect(self.on_click_through_toggled)
        settings_layout.addWidget(self.chk_click_through)

        self.chk_show_cursor = QCheckBox("Show Mouse Cursor", self)
        self.chk_show_cursor.setChecked(True)
        self.chk_show_cursor.toggled.connect(self.on_show_cursor_toggled)
        settings_layout.addWidget(self.chk_show_cursor)

        self.chk_lock_aspect = QCheckBox("Lock Aspect Ratio on Resize", self)
        self.chk_lock_aspect.setChecked(True)
        self.chk_lock_aspect.toggled.connect(self.on_lock_aspect_toggled)
        settings_layout.addWidget(self.chk_lock_aspect)

        # Slider for refresh rate
        fps_label_layout = QHBoxLayout()
        self.lbl_fps = QLabel("Framerate Limit: 60 FPS", self)
        self.lbl_fps.setStyleSheet("color: #a0a0a0; font-size: 11px;")
        fps_label_layout.addWidget(self.lbl_fps)
        settings_layout.addLayout(fps_label_layout)

        self.slider_fps = QSlider(Qt.Orientation.Horizontal, self)
        self.slider_fps.setRange(5, 60)
        self.slider_fps.setValue(60)
        self.slider_fps.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.slider_fps.setTickInterval(10)
        self.slider_fps.valueChanged.connect(self.on_fps_changed)
        settings_layout.addWidget(self.slider_fps)

        main_layout.addWidget(settings_group)
        
        # Footer Credits
        footer_label = QLabel("Developed by Jacky Chay (jackychay@live.com)", self)
        footer_label.setStyleSheet("color: #656565; font-size: 10px; margin-top: 6px;")
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(footer_label)
        
        # Initial state setup
        self.update_ui_state()

    def zoom_in(self):
        if self.zoom_level < 1000:
            self.zoom_level += 50
            self.update_zoom()

    def zoom_out(self):
        if self.zoom_level > 100:
            self.zoom_level -= 50
            self.update_zoom()

    def update_zoom(self):
        self.zoom_label.setText(f"{self.zoom_level}%")
        if self.magnifier:
            self.magnifier.set_zoom(self.zoom_level / 100.0)

    def start_area_selection(self):
        """Hides the control panel and triggers full-screen selection overlay."""
        self.hide()
        
        # Stop magnifier updates during selection to save cycles
        if self.magnifier:
            self.magnifier.stop_capture()
            
        self.overlay = SelectionOverlay()
        self.overlay.area_selected.connect(self.on_area_selected)
        self.overlay.cancelled.connect(self.on_selection_cancelled)
        self.overlay.show()

    def on_area_selected(self, rect):
        """Callback when region selection finishes."""
        self.target_rect = rect
        self.show()
        
        if not self.magnifier:
            self.magnifier = MagnifierWindow(self)
            
        # Re-apply setting configurations to window
        self.apply_all_settings()
        self.magnifier.set_source_rect(self.target_rect)
        self.magnifier.show()
        self.magnifier.start_capture()
        self.update_ui_state()

    def on_selection_cancelled(self):
        """Callback if selection cancelled (ESC / click without drag)."""
        self.show()
        if self.magnifier and self.target_rect:
            self.magnifier.start_capture()
        self.update_ui_state()

    def toggle_freeze(self, checked):
        if checked:
            self.btn_freeze.setText("▶  Resume")
            self.btn_freeze.setStyleSheet("background-color: #0078d4;")
        else:
            self.btn_freeze.setText("⏸  Freeze")
            self.btn_freeze.setStyleSheet("")
            
        if self.magnifier:
            self.magnifier.set_freeze(checked)

    def on_always_on_top_toggled(self, checked):
        if self.magnifier:
            self.magnifier.set_always_on_top(checked)

    def on_click_through_toggled(self, checked):
        if self.magnifier:
            self.magnifier.set_click_through(checked)

    def on_show_cursor_toggled(self, checked):
        if self.magnifier:
            self.magnifier.show_cursor = checked
            self.magnifier.update()

    def on_lock_aspect_toggled(self, checked):
        if self.magnifier:
            self.magnifier.lock_aspect_ratio = checked
            if checked and self.target_rect:
                self.magnifier.set_source_rect(self.target_rect)

    def on_fps_changed(self, val):
        self.lbl_fps.setText(f"Framerate Limit: {val} FPS")
        if self.magnifier:
            self.magnifier.set_fps(val)

    def apply_all_settings(self):
        """Pass current controller settings down to the magnifier window."""
        if not self.magnifier:
            return
        self.magnifier.set_zoom(self.zoom_level / 100.0)
        self.magnifier.set_fps(self.slider_fps.value())
        self.magnifier.set_always_on_top(self.chk_always_on_top.isChecked())
        self.magnifier.set_click_through(self.chk_click_through.isChecked())
        self.magnifier.show_cursor = self.chk_show_cursor.isChecked()
        self.magnifier.lock_aspect_ratio = self.chk_lock_aspect.isChecked()
        self.magnifier.set_freeze(self.btn_freeze.isChecked())

    def update_ui_state(self):
        """Disable or enable buttons based on selection state."""
        has_area = self.target_rect is not None
        self.btn_freeze.setEnabled(has_area)
        self.chk_always_on_top.setEnabled(has_area)
        self.chk_click_through.setEnabled(has_area)
        self.chk_show_cursor.setEnabled(has_area)
        self.chk_lock_aspect.setEnabled(has_area)
        self.slider_fps.setEnabled(has_area)

    def on_magnifier_closed(self):
        """Called when user closes the magnifier window directly."""
        self.target_rect = None
        self.magnifier = None
        self.btn_freeze.setChecked(False)
        self.btn_freeze.setText("⏸  Freeze")
        self.btn_freeze.setStyleSheet("")
        self.update_ui_state()

    def closeEvent(self, event):
        # Shut down magnifier child window when controller closes
        if self.magnifier:
            self.magnifier.close()
        event.accept()
        QApplication.quit()
