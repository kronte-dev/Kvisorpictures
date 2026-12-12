#!/usr/bin/env python3
"""
Kvisorpictures - Visor de imágenes (PyQt5)

Formatos: JPG/JPEG, PNG, WebP, GIF (primer fotograma), BMP, SVG.
Uso:
    python kvisorpictures.py                  -> abre el visor vacío
    python kvisorpictures.py foto.jpg         -> abre esa foto (y navega su carpeta)
    python kvisorpictures.py C:\\Mis\\Fotos    -> abre esa carpeta

Instalación:  pip install PyQt5
"""

import os
import sys

from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PyQt5.QtGui import QPixmap, QKeySequence
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QScrollArea, QPushButton,
                             QFileDialog, QMessageBox, QAction)

# ----------------------------------------------------------------------
# Configuración
# ----------------------------------------------------------------------
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".svg"}
ZOOM_FACTOR = 1.1   # Cuánto cambia el zoom en cada paso (10 %)
MIN_ZOOM = 0.1      # Zoom mínimo (10 %)
MAX_ZOOM = 8.0      # Zoom máximo (800 %)


class ZoomScrollArea(QScrollArea):
    """QScrollArea que, en vez de desplazarse con la rueda, avisa que se quiere hacer zoom."""

    zoomRequested = pyqtSignal(float)  # emite el factor por el que multiplicar el zoom

    def wheelEvent(self, event):
        if event.angleDelta().y() > 0:
            self.zoomRequested.emit(ZOOM_FACTOR)
        elif event.angleDelta().y() < 0:
            self.zoomRequested.emit(1 / ZOOM_FACTOR)
        event.accept()


class ImageViewer(QMainWindow):
    """Ventana principal del visor de imágenes."""

    def __init__(self, start_path=None):
        super().__init__()
        self.setWindowTitle("Kvisorpictures - Visor de Imágenes")
        self.resize(900, 650)

        self.image_list = []          # rutas de las imágenes de la carpeta actual
        self.current_index = 0
        self.original_pixmap = None   # imagen original, SIN escalar
        self.zoom_level = 1.0
        self.fit_mode = True          # True = ajustar a la ventana

        self.setup_ui()
        self.setup_actions()

        if start_path:
            self.open_path(start_path)

    # ------------------------------------------------------------------
    # Interfaz
    # ------------------------------------------------------------------
    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 6)

        # Etiqueta donde se dibuja la imagen, dentro de un área con scroll
        self.image_label = QLabel("Abre una imagen (Ctrl+O) o una carpeta (Ctrl+Shift+O)")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background-color: #2b2b2b; color: #cccccc;")

        self.scroll_area = ZoomScrollArea()
        self.scroll_area.setWidget(self.image_label)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { background-color: #2b2b2b; border: none; }")
        self.scroll_area.setFocusPolicy(Qt.NoFocus)  # para que las flechas las reciba la ventana
        self.scroll_area.zoomRequested.connect(self.change_zoom)
        layout.addWidget(self.scroll_area)

        # Botones de navegación (horizontales, debajo de la imagen)
        nav_layout = QHBoxLayout()
        nav_layout.addStretch()

        self.btn_prev = QPushButton("◀  Anterior")
        self.btn_prev.setFixedHeight(36)
        self.btn_prev.setFocusPolicy(Qt.NoFocus)
        self.btn_prev.clicked.connect(self.prev_image)
        nav_layout.addWidget(self.btn_prev)

        self.btn_next = QPushButton("Siguiente  ▶")
        self.btn_next.setFixedHeight(36)
        self.btn_next.setFocusPolicy(Qt.NoFocus)
        self.btn_next.clicked.connect(self.next_image)
        nav_layout.addWidget(self.btn_next)

        nav_layout.addStretch()
        layout.addLayout(nav_layout)

        self.statusBar().showMessage("Listo")

    def setup_actions(self):
        """Menús con atajos de teclado."""
        def make(text, shortcuts, slot):
            action = QAction(text, self)
            if not isinstance(shortcuts, list):
                shortcuts = [shortcuts]
            action.setShortcuts([QKeySequence(s) for s in shortcuts])
            action.triggered.connect(slot)
            return action

        menu_file = self.menuBar().addMenu("&Archivo")
        menu_file.addAction(make("Abrir imagen...", "Ctrl+O", self.open_file_dialog))
        menu_file.addAction(make("Abrir carpeta...", "Ctrl+Shift+O", self.open_folder_dialog))
        menu_file.addSeparator()
        menu_file.addAction(make("Salir", "Ctrl+Q", self.close))

        menu_view = self.menuBar().addMenu("&Ver")
        menu_view.addAction(make("Siguiente", ["Right", "PgDown"], self.next_image))
        menu_view.addAction(make("Anterior", ["Left", "PgUp"], self.prev_image))
        menu_view.addSeparator()
        menu_view.addAction(make("Acercar", ["Ctrl++", "Ctrl+=", "+"], self.zoom_in))
        menu_view.addAction(make("Alejar", ["Ctrl+-", "-"], self.zoom_out))
        menu_view.addAction(make("Ajustar a la ventana", "Ctrl+0", self.fit_to_window))
        menu_view.addAction(make("Tamaño real (100 %)", "Ctrl+1", self.actual_size))

    # ------------------------------------------------------------------
    # Abrir archivos y carpetas
    # ------------------------------------------------------------------
    def open_file_dialog(self):
        filtro = "Imágenes (*.jpg *.jpeg *.png *.webp *.gif *.bmp *.svg);;Todos (*.*)"
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir imagen", os.path.expanduser("~/Pictures"), filtro)
        if path:
            self.open_path(path)

    def open_folder_dialog(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Selecciona carpeta con imágenes", os.path.expanduser("~/Pictures"))
        if folder:
            self.open_path(folder)

    @staticmethod
    def list_images(folder):
        """Devuelve las imágenes de UNA carpeta, ordenadas por nombre."""
        result = []
        for name in sorted(os.listdir(folder), key=str.lower):
            full_path = os.path.join(folder, name)
            ext = os.path.splitext(name)[1].lower()
            if os.path.isfile(full_path) and ext in EXTENSIONS:
                result.append(full_path)
        return result

    def open_path(self, path):
        """Abre un archivo (y toda su carpeta) o una carpeta completa."""
        path = os.path.abspath(path)
        if os.path.isdir(path):
            folder, selected = path, None
        elif os.path.isfile(path):
            folder, selected = os.path.dirname(path), path
        else:
            QMessageBox.warning(self, "Error", f"No existe la ruta:\n{path}")
            return

        self.image_list = self.list_images(folder)
        if not self.image_list:
            QMessageBox.information(self, "Información",
                                    "No se encontraron imágenes en la carpeta.")
            return

        # Si abrieron un archivo concreto, empezamos en él
        index = 0
        if selected:
            for i, p in enumerate(self.image_list):
                if os.path.normcase(p) == os.path.normcase(selected):
                    index = i
                    break

        self.load_image(index)

    # ------------------------------------------------------------------
    # Mostrar imagen
    # ------------------------------------------------------------------
    def load_image(self, index):
        """Carga la imagen número `index` de la lista."""
        if not self.image_list:
            return

        self.current_index = index
        path = self.image_list[index]
        pixmap = QPixmap(path)   # Qt ya sabe leer JPG, PNG, WebP, GIF, SVG...

        if pixmap.isNull():
            self.original_pixmap = None
            self.image_label.setPixmap(QPixmap())
            self.image_label.setText(f"No se pudo abrir:\n{os.path.basename(path)}")
            self.statusBar().showMessage(f"Error al cargar {os.path.basename(path)}")
            return

        self.original_pixmap = pixmap
        self.fit_mode = True     # cada imagen nueva se ajusta a la ventana
        self.update_display()

    def update_display(self):
        """Dibuja la imagen original escalada según el zoom actual."""
        if self.original_pixmap is None:
            return

        ow, oh = self.original_pixmap.width(), self.original_pixmap.height()

        if self.fit_mode:
            viewport = self.scroll_area.viewport().size()
            scale_w = (viewport.width() - 2) / ow
            scale_h = (viewport.height() - 2) / oh
            # min(..., 1.0): no agrandar imágenes pequeñas más de su tamaño real
            self.zoom_level = max(MIN_ZOOM, min(scale_w, scale_h, 1.0))

        new_size = QSize(max(1, int(ow * self.zoom_level)),
                         max(1, int(oh * self.zoom_level)))
        scaled = self.original_pixmap.scaled(
            new_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.image_label.setPixmap(scaled)
        self.update_status()

    def update_status(self):
        name = os.path.basename(self.image_list[self.current_index])
        ow, oh = self.original_pixmap.width(), self.original_pixmap.height()
        self.statusBar().showMessage(
            f"{name}   |   {self.current_index + 1} de {len(self.image_list)}"
            f"   |   {ow}×{oh}   |   Zoom: {self.zoom_level * 100:.0f} %")

    # ------------------------------------------------------------------
    # Navegación
    # ------------------------------------------------------------------
    def next_image(self):
        if self.image_list:
            self.load_image((self.current_index + 1) % len(self.image_list))

    def prev_image(self):
        if self.image_list:
            self.load_image((self.current_index - 1) % len(self.image_list))

    # ------------------------------------------------------------------
    # Zoom
    # ------------------------------------------------------------------
    def change_zoom(self, factor):
        if self.original_pixmap is None:
            return
        self.fit_mode = False
        self.zoom_level = max(MIN_ZOOM, min(MAX_ZOOM, self.zoom_level * factor))
        self.update_display()

    def zoom_in(self):
        self.change_zoom(ZOOM_FACTOR)

    def zoom_out(self):
        self.change_zoom(1 / ZOOM_FACTOR)

    def fit_to_window(self):
        self.fit_mode = True
        self.update_display()

    def actual_size(self):
        if self.original_pixmap is None:
            return
        self.fit_mode = False
        self.zoom_level = 1.0
        self.update_display()

    def resizeEvent(self, event):
        """Si estamos en modo 'ajustar', re-ajusta al cambiar el tamaño de la ventana."""
        super().resizeEvent(event)
        if self.fit_mode:
            self.update_display()


def main():
    app = QApplication(sys.argv)
    # Windows pasa la ruta del archivo como argumento cuando "Abrir con" usa este programa
    start_path = sys.argv[1] if len(sys.argv) > 1 else None
    window = ImageViewer(start_path)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
