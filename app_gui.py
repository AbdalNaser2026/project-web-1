import sys
from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtWebEngineWidgets import QWebEngineView
from youtubesearchpython import VideosSearch
from urllib.request import urlopen

class YouTubeDesktop(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("بحث وتشغيل يوتيوب - سطح المكتب")
        self.resize(1000, 650)
        self.setup_ui()

    def setup_ui(self):
        layout = QtWidgets.QHBoxLayout(self)
        left = QtWidgets.QVBoxLayout()
        right = QtWidgets.QVBoxLayout()

        # شريط البحث
        h = QtWidgets.QHBoxLayout()
        self.input = QtWidgets.QLineEdit()
        self.input.setPlaceholderText("ابحث عن فيديو (مثال: شيلات)")
        self.btn = QtWidgets.QPushButton("بحث")
        self.btn.clicked.connect(self.do_search)
        self.input.returnPressed.connect(self.do_search)
        h.addWidget(self.input)
        h.addWidget(self.btn)
        left.addLayout(h)

        # زر حفظ مفضلات بسيط
        self.save_btn = QtWidgets.QPushButton("حفظ المحدد للمفضلات")
        self.save_btn.clicked.connect(self.save_selected)
        left.addWidget(self.save_btn)

        # قائمة النتائج
        self.list_widget = QtWidgets.QListWidget()
        self.list_widget.setIconSize(QtCore.QSize(160, 90))
        self.list_widget.itemClicked.connect(self.play_selected)
        left.addWidget(self.list_widget)

        # مشغّل الفيديو
        self.webview = QWebEngineView()
        right.addWidget(self.webview)

        # معلومات الفيديو
        self.title_label = QtWidgets.QLabel("")
        self.title_label.setWordWrap(True)
        right.addWidget(self.title_label)

        layout.addLayout(left, 1)
        layout.addLayout(right, 2)

    def do_search(self):
        query = self.input.text().strip()
        if not query:
            QtWidgets.QMessageBox.information(self, "تنبيه", "أدخل نص البحث")
            return
        self.list_widget.clear()
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            vs = VideosSearch(query, limit=18)
            results = vs.result().get("result", [])
            for it in results:
                vid_id = it.get("id") or (it.get("link") or "").split("watch?v=")[-1].split("&")[0]
                title = it.get("title") or "بدون عنوان"
                thumb = (it.get("thumbnails") or [{}])[0].get("url", "")
                item = QtWidgets.QListWidgetItem(title)
                item.setData(QtCore.Qt.UserRole, {"id": vid_id, "title": title, "link": it.get("link")})
                if thumb:
                    pix = self.fetch_qpixmap(thumb)
                    if pix:
                        item.setIcon(QtGui.QIcon(pix))
                self.list_widget.addItem(item)
            if not results:
                QtWidgets.QMessageBox.information(self, "نتيجة", "لم تُعثر على نتائج.")
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "خطأ", f"فشل البحث: {e}")
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()

    def fetch_qpixmap(self, url):
        try:
            data = urlopen(url, timeout=6).read()
            pix = QtGui.QPixmap()
            pix.loadFromData(data)
            return pix
        except Exception:
            return None

    def play_selected(self, item):
        info = item.data(QtCore.Qt.UserRole)
        vid_id = info.get("id")
        title = info.get("title")
        if not vid_id:
            return
        # تعديل معلمات التشغيل هنا؛ مثال: autoplay و mute
        embed = f"https://www.youtube.com/embed/{vid_id}?rel=0&autoplay=1&mute=0"
        self.webview.load(QtCore.QUrl(embed))
        self.title_label.setText(title)

    def save_selected(self):
        item = self.list_widget.currentItem()
        if not item:
            QtWidgets.QMessageBox.information(self, "تنبيه", "اختر فيديو أولاً")
            return
        info = item.data(QtCore.Qt.UserRole)
        # حفظ بسيط في ملف نصي محلي
        try:
            with open("favorites.txt", "a", encoding="utf-8") as f:
                f.write(f"{info.get('title')} | {info.get('link')}\n")
            QtWidgets.QMessageBox.information(self, "تم", "تم حفظ الفيديو في favorites.txt")
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "خطأ", f"فشل الحفظ: {e}")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = YouTubeDesktop()
    win.show()
    sys.exit(app.exec_())