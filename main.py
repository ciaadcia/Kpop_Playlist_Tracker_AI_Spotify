import sys
from PyQt5.QtWidgets import QApplication
from ui.recommendation import RecommendationPage

app = QApplication(sys.argv)
window = RecommendationPage()
window.setWindowTitle("K-POP FINDER")
window.resize(900, 700)
window.show()
sys.exit(app.exec_())
