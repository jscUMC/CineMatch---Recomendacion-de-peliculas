import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtCore import Qt

from config import DARK_BG, CARD_BG, TEXT_PRIMARY
from main_window import VentanaPrincipal

def build_palette() -> QPalette:
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window,     QColor(DARK_BG))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(TEXT_PRIMARY))
    palette.setColor(QPalette.ColorRole.Base,       QColor(CARD_BG))
    palette.setColor(QPalette.ColorRole.Text,       QColor(TEXT_PRIMARY))
    return palette


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setPalette(build_palette())

    win = VentanaPrincipal()
    win.show()
    sys.exit(app.exec())