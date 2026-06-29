import sys
from PyQt6.QtWidgets import QApplication
from controller import MainController

def main():
    # Set high-DPI scaling attributes if using older Qt bindings, 
    # but in PyQt6 it is enabled by default.
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    app.setApplicationName("CustomMagnifier")
    app.setApplicationDisplayName("Custom Screen Magnifier")
    
    # Create the Windows 11 style control panel
    controller = MainController()
    controller.show()
    
    # Run the Qt application loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
