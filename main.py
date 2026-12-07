import sys
import os
from datetime import datetime
from PyQt5.QtCore import QUrl, QObject, QTimer
from PyQt5.QtWidgets import QApplication
from PyQt5.QtQml import QQmlApplicationEngine
from PyQt5.QtQuick import QQuickItem


class Interface(QObject):
    def __init__(self):
        super().__init__()
        self._engine = None
        self._save_dir = "saves"
        self._grab_result = None

        if not os.path.exists(self._save_dir):
            os.makedirs(self._save_dir)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.save_canvas)

    def set_engine(self, engine):
        self._engine = engine
        self._timer.start(5000)

    def save_canvas(self):
        if self._engine is None:
            return

        if self._grab_result is not None:
            return

        root_objects = self._engine.rootObjects()
        if not root_objects:
            return

        root = root_objects[0]
        canvas = root.findChild(QQuickItem, "canvas")
        if canvas is None:
            print("Canvas не найден!")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = os.path.join(self._save_dir, f"canvas_{timestamp}.png")

        self._grab_result = canvas.grabToImage()
        if self._grab_result is None:
            print("Не удалось захватить изображение")
            return

        def on_ready():
            if self._grab_result.saveToFile(filename):
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Сохранено: {filename}")
            else:
                print(f"Ошибка сохранения: {filename}")
            
            try:
                self._grab_result.ready.disconnect(on_ready)
            except TypeError:
                pass
            
            self._grab_result = None

        self._grab_result.ready.connect(on_ready)


if __name__ == '__main__':
    app = QApplication(sys.argv)

    interface = Interface()

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("_backend", interface)
    engine.load("mainWindow.qml")

    if not engine.rootObjects():
        print("Ошибка: Не удалось загрузить QML файл!")
        sys.exit(-1)

    interface.set_engine(engine)

    sys.exit(app.exec())