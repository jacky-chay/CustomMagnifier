# Custom Screen Magnifier

A modern, Windows 11 Fluent UI-inspired desktop screen magnifier built with Python and PyQt6. Unlike the default Windows Magnifier which follows your mouse cursor, this tool allows you to select a **static screen region** and project its live feed into a floating, resizable viewport window.

This is particularly useful for magnifying game minimaps, monitoring specific application indicators, or keeping references visible in high detail.

---

## Key Features

- **Static Region Selection**: Drag a boundary box over any area of the screen (supports multi-monitor setups) to target it for magnification.
- **Recursion-Free Capture**: Uses native Windows DWM APIs (`SetWindowDisplayAffinity`) to exclude the magnifier window from capture, preventing the "hall of mirrors" recursion effect even if you overlap the magnifier window on top of the source area.
- **Modern Fluent Dark Design**: Custom Qt stylesheets matching Windows 11 theme colors, rounded corners, clean buttons, and slider styling.
- **Click-Through Overlay Mode**: Turn off borders and let mouse clicks pass directly through the magnifier window to interactive elements underneath.
- **60 FPS Support**: Smooth, high-performance real-time rendering.
- **Window Controls**: Built-in support for Always-on-Top, aspect-ratio locking, and standard titlebar minimize buttons for easy Alt-Tabbing.

---

## Project Structure

```text
CustomMagnifier/
├── main.py              # Application entry point
├── controller.py        # Windows 11 style control panel
├── magnifier_window.py  # Magnification viewport & Windows native API interactions
├── selection_overlay.py # Screen-spanning drag-and-drop selector overlay
└── styles.py            # Stylesheet (QSS) design tokens
```

---

## Installation & Setup

### Prerequisites
- Python 3.10 or higher
- Windows 10/11 (fully supports capture exclusion and click-through)

### Steps

1. **Clone or navigate to the directory**:
   ```bash
   cd c:\0JackyBackup\dev\CustomMagnifier
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**:
   - On Windows (PowerShell):
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - On Windows (CMD):
     ```cmd
     .venv\Scripts\activate.bat
     ```

4. **Install dependencies**:
   ```bash
   pip install PyQt6
   ```

---

## How to Use

1. Run the application:
   ```bash
   python main.py
   ```
2. Click **Select Area** on the control panel. The screen will dim.
3. Draw a selection box over the target area (e.g. your game's minimap) and release the mouse.
4. The magnifier window will appear at the **top-left corner** of the screen showing your magnified feed.
5. Use the control panel to:
   - Adjust zoom scale (from 100% up to 1000% in 50% steps).
   - Change Framerate Limit (up to 60 FPS).
   - Toggle **Always on Top** or **Click-Through** overlay behavior.
   - Freeze the screen snapshot using the **Freeze/Resume** buttons.

---

## Credits

Developed by **Jacky Chay** ([jackychay@live.com](mailto:jackychay@live.com)).
