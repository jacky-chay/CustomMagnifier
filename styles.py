"""
Styles and theme configuration for the Windows 11 style screen magnifier.
"""

DARK_THEME_QSS = """
QMainWindow {
    background-color: #1e1e1e;
    color: #ffffff;
    font-family: "Segoe UI Variable", "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
}

/* Main Control Panel */
#MainController {
    background-color: #202020;
    border: 1px solid #2d2d2d;
    border-radius: 8px;
}

/* Custom Tooltips */
QToolTip {
    background-color: #2d2d2d;
    color: #ffffff;
    border: 1px solid #3d3d3d;
    border-radius: 4px;
    padding: 5px;
    font-size: 11px;
}

/* Labels */
QLabel {
    color: #ffffff;
    font-size: 12px;
}

#ZoomLabel {
    font-size: 16px;
    font-weight: 600;
    color: #ffffff;
}

#TitleLabel {
    font-size: 11px;
    font-weight: bold;
    color: #858585;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* Push Buttons */
QPushButton {
    background-color: #2d2d2d;
    border: 1px solid #3d3d3d;
    border-radius: 6px;
    color: #ffffff;
    padding: 6px 12px;
    font-size: 13px;
    font-weight: 500;
    min-height: 24px;
}

QPushButton:hover {
    background-color: #353535;
    border-color: #4d4d4d;
}

QPushButton:pressed {
    background-color: #252525;
    border-color: #2d2d2d;
}

QPushButton:disabled {
    background-color: #1a1a1a;
    border-color: #252525;
    color: #555555;
}

/* Primary / Accent Button (e.g. Select Area) */
QPushButton#PrimaryButton {
    background-color: #0078d4;
    border: 1px solid #1084d9;
    font-weight: 600;
}

QPushButton#PrimaryButton:hover {
    background-color: #1084d9;
}

QPushButton#PrimaryButton:pressed {
    background-color: #006cc1;
}

/* Icon Buttons (Zoom controls, etc.) */
QPushButton.IconButton {
    border-radius: 6px;
    padding: 0px;
    min-width: 32px;
    max-width: 32px;
    min-height: 32px;
    max-height: 32px;
    font-size: 16px;
}

QPushButton#ZoomInButton, QPushButton#ZoomOutButton {
    font-size: 18px;
    font-weight: bold;
}

/* Toggle Buttons */
QPushButton:checked {
    background-color: #0078d4;
    border-color: #1084d9;
}

/* Group Boxes / Panels */
QGroupBox {
    border: 1px solid #2d2d2d;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 12px;
    font-weight: 600;
    color: #a0a0a0;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 8px;
    padding: 0 5px;
}

/* Slider Controls */
QSlider::groove:horizontal {
    border: 1px solid #333333;
    height: 4px;
    background: #3d3d3d;
    margin: 0px;
    border-radius: 2px;
}

QSlider::sub-page:horizontal {
    background: #0078d4;
    border-radius: 2px;
}

QSlider::handle:horizontal {
    background: #ffffff;
    border: 2px solid #0078d4;
    width: 14px;
    height: 14px;
    margin-top: -6px;
    margin-bottom: -6px;
    border-radius: 8px;
}

QSlider::handle:horizontal:hover {
    background: #0078d4;
    border-color: #ffffff;
}

/* Combo Box (Dropdowns) */
QComboBox {
    background-color: #2d2d2d;
    border: 1px solid #3d3d3d;
    border-radius: 6px;
    padding: 4px 8px;
    color: #ffffff;
    min-height: 24px;
}

QComboBox:hover {
    background-color: #353535;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 20px;
    border-left-width: 0px;
}

QComboBox QAbstractItemView {
    background-color: #2d2d2d;
    border: 1px solid #3d3d3d;
    color: #ffffff;
    selection-background-color: #0078d4;
    selection-color: #ffffff;
}

/* Checkboxes */
QCheckBox {
    spacing: 8px;
    color: #e3e3e3;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #555555;
    border-radius: 3px;
    background-color: #2d2d2d;
}

QCheckBox::indicator:hover {
    border-color: #0078d4;
}

QCheckBox::indicator:checked {
    background-color: #0078d4;
    border-color: #0078d4;
    image: url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxwb2x5bGluZSBwb2ludHM9IjIwIDYgOSAxNyA0IDEyIj48L3BvbHlsaW5lPjwvc3ZnPg==);
}

QCheckBox::indicator:disabled {
    border-color: #333333;
    background-color: #1a1a1a;
}
"""

# Windows-style accent colors helper
ACCENT_BLUE = "#0078d4"
ACCENT_LIGHT_BLUE = "#60cdff"
BG_DARK = "#202020"
BG_CARD = "#2d2d2d"
BORDER_DARK = "#2f2f2f"
TEXT_WHITE = "#ffffff"
TEXT_GREY = "#858585"
