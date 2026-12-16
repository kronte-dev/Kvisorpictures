#!/usr/bin/env python3
"""
Kvisorpictures - Visor de imágenes (PyQt5)

Formatos: JPG/JPEG, PNG, WebP, GIF (primer fotograma), BMP, SVG.
Uso:
    python main.py                      -> abre el visor vacío
    python main.py foto.jpg              -> abre esa foto (y navega su carpeta)
    python main.py C:\\Mis\\Fotos          -> abre esa carpeta

Instalación:  pip install PyQt5
"""

import os
import sys
import subprocess

from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PyQt5.QtGui import QPixmap, QKeySequence
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QScrollArea, QPushButton,
                             QFileDialog, QMessageBox, QAction, QDialog, QRubberBand)
from PyQt5.QtCore import QEvent, QRect, QSize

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
        menu_file.addAction(make("Recortar imagen", "Ctrl+R", self.crop_image))
        menu_file.addAction(make("Guardar como...", "Ctrl+S", self.save_as))
        menu_file.addSeparator()
        menu_file.addAction(make("Establecer como papel tapiz", "Ctrl+W", self.set_as_wallpaper))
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

        menu_info = self.menuBar().addMenu("&Info")
        menu_info.addAction(make("Acerca de Kvisorpictures", "", self.show_about))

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

    # ------------------------------------------------------------------
    # Papel tapiz
    # ------------------------------------------------------------------
    def set_as_wallpaper(self):
        """Establece la imagen actual como papel tapiz de escritorio en Windows."""
        if self.original_pixmap is None:
            QMessageBox.information(self, "Información",
                                    "No hay ninguna imagen cargada para establecer como papel tapiz.")
            return

        if sys.platform != "win32":
            QMessageBox.information(
                self, "Información",
                "La función de papel tapiz está implementada para Windows.")
            return

        path = self.image_list[self.current_index]
        self._set_windows_wallpaper(path)

    def _set_windows_wallpaper(self, image_path):
        """Establece el fondo de escritorio usando ctypes en Windows."""
        try:
            import ctypes
            import winreg

            # 1. Establecer la imagen usando la API de Windows
            # SPI_SETDESKWALLPAPER = 20
            # SPIF_UPDATEINIFILE | SPIF_SENDCHANGE = 3
            result = ctypes.windll.user32.SystemParametersInfoW(20, 0, image_path, 3)
            if not result:
                raise OSError("La API de Windows no pudo establecer el papel tapiz.")

            # 2. Actualizar el registro de Windows para persistencia
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Control Panel\Desktop",
                    0,
                    winreg.KEY_SET_VALUE
                )
                winreg.SetValueEx(key, "Wallpaper", 0, winreg.REG_SZ, image_path)
                winreg.CloseKey(key)
            except Exception:
                pass  # No crítico; SystemParametersInfo ya lo aplicó

            self.statusBar().showMessage("Papel tapiz establecido correctamente")
            QMessageBox.information(
                self, "Éxito",
                "La imagen se ha establecido como papel tapiz del escritorio.")

        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"No se pudo establecer el papel tapiz:\n{str(e)}")

    # ------------------------------------------------------------------
    # Información
    # ------------------------------------------------------------------
    def show_about(self):
        """Muestra la ventana de información sobre Kvisorpictures."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Acerca de Kvisorpictures")
        dialog.setFixedSize(450, 200)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Texto informativo
        label = QLabel(
            "Kvisorpictures es una aplicación simple, ligera y portable "
            "para ver imágenes con licencia gratuita y el código original está en:\n\n"
            "https://github.com/kronte-dev/Kvisorpictures.git"
        )
        label.setWordWrap(True)
        label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        layout.addWidget(label)
        
        # Botón Aceptar
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_ok = QPushButton("Aceptar")
        btn_ok.setFixedWidth(100)
        btn_ok.clicked.connect(dialog.accept)
        btn_layout.addWidget(btn_ok)
        layout.addLayout(btn_layout)
        
        dialog.exec_()

    # ------------------------------------------------------------------
    # Recorte y Guardar
    # ------------------------------------------------------------------
    def crop_image(self):
        """Permite al usuario seleccionar un área de la imagen para recortarla."""
        if self.original_pixmap is None:
            QMessageBox.warning(self, "Advertencia", "No hay ninguna imagen cargada.")
            return

        # Mostrar la imagen en tamaño real para permitir selección precisa
        self.fit_mode = False
        self.zoom_level = 1.0
        self.update_display()
        self.statusBar().showMessage("Selecciona el área a recortar y presiona ESPACIO para confirmar")

        # Crear overlay para selección
        self.crop_rubber_band = QRubberBand(QRubberBand.Rectangle, self.scroll_area.viewport())
        self.crop_rubber_band.setGeometry(0, 0, 0, 0)
        self.crop_origin = None
        self.crop_selection = None

        # Conectar eventos de ratón
        self.scroll_area.viewport().installEventFilter(self)
        self.scroll_area.viewport().setCursor(Qt.CrossCursor)

    def eventFilter(self, obj, event):
        """Captura eventos de ratón para el recorte de imagen."""
        if hasattr(self, 'crop_rubber_band') and obj == self.scroll_area.viewport():
            if event.type() == QEvent.MouseButtonPress:
                if event.button() == Qt.LeftButton:
                    self.crop_origin = event.pos()
                    self.crop_rubber_band.setGeometry(QRect(self.crop_origin, QSize()))
                    self.crop_rubber_band.show()
                    return True
            elif event.type() == QEvent.MouseMove:
                if self.crop_origin is not None:
                    self.crop_rubber_band.setGeometry(
                        QRect(self.crop_origin, event.pos()).normalized()
                    )
                    return True
            elif event.type() == QEvent.MouseButtonRelease:
                if event.button() == Qt.LeftButton:
                    self.crop_selection = self.crop_rubber_band.geometry()
                    self.crop_rubber_band.hide()
                    self.scroll_area.viewport().unsetCursor()
                    self.statusBar().showMessage("Presiona ESPACIO para aplicar el recorte")
                    return True
        return super().eventFilter(obj, event)

    def keyPressEvent(self, event):
        """Captura tecla ESPACIO para confirmar el recorte."""
        if hasattr(self, 'crop_selection') and event.key() == Qt.Key_Space:
            self.apply_crop()
        else:
            super().keyPressEvent(event)

    def apply_crop(self):
        """Aplica el recorte a la imagen actual."""
        # Guardar la selección antes de limpiar
        selection = getattr(self, 'crop_selection', None)
        
        try:
            # Limpiar eventos del filtro y estado
            self.scroll_area.viewport().removeEventFilter(self)
            if hasattr(self, 'crop_rubber_band'):
                delattr(self, 'crop_rubber_band')
            self.crop_selection = None
            self.scroll_area.viewport().unsetCursor()
            
            # Validar que hay una imagen y una selección válida
            if self.original_pixmap is None or selection is None or selection.isEmpty():
                return

            img_width = self.original_pixmap.width()
            img_height = self.original_pixmap.height()

            # Calcular el área de recorte en coordenadas de la imagen
            h_scroll = self.scroll_area.horizontalScrollBar().value()
            v_scroll = self.scroll_area.verticalScrollBar().value()

            # Mapear coordenadas de pantalla a coordenadas de imagen
            scale = self.zoom_level if self.zoom_level > 0 else 1.0
            x1 = int(selection.left() / scale) + h_scroll
            y1 = int(selection.top() / scale) + v_scroll
            x2 = int(selection.right() / scale) + h_scroll
            y2 = int(selection.bottom() / scale) + v_scroll

            # Asegurar que las coordenadas estén dentro de los límites
            x1 = max(0, min(x1, img_width))
            y1 = max(0, min(y1, img_height))
            x2 = max(0, min(x2, img_width))
            y2 = max(0, min(y2, img_height))

            if x1 >= x2 or y1 >= y2:
                self.statusBar().showMessage("Área de recorte inválida")
                return

            # Aplicar el recorte
            cropped = self.original_pixmap.copy(x1, y1, x2 - x1, y2 - y1)
            self.original_pixmap = cropped
            self.fit_to_window()
            self.statusBar().showMessage("Imagen recortada. Usa 'Guardar como...' para salvarla.")
            
        except Exception as e:
            self.statusBar().showMessage(f"Error al recortar: {str(e)}")
            import traceback
            traceback.print_exc()

    def save_as(self):
        """Guarda la imagen actual (recortada o no) con un nuevo nombre."""
        if self.original_pixmap is None:
            QMessageBox.warning(self, "Advertencia", "No hay ninguna imagen cargada.")
            return

        current_path = self.image_list[self.current_index] if self.image_list else ""
        suggested_name = os.path.splitext(os.path.basename(current_path))[0] if current_path else "imagen"
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar imagen como...",
            suggested_name,
            "Imágenes (*.png *.jpg *.jpeg *.webp *.bmp *.gif);;Todos los archivos (*)"
        )

        if not file_path:
            return

        # Determinar formato basado en la extensión
        ext = os.path.splitext(file_path)[1].lower()
        format_map = {
            '.png': 'PNG',
            '.jpg': 'JPEG',
            '.jpeg': 'JPEG',
            '.webp': 'WEBP',
            '.bmp': 'BMP',
            '.gif': 'GIF'
        }
        
        format_name = format_map.get(ext, 'PNG')
        
        if self.original_pixmap.save(file_path, format_name):
            self.statusBar().showMessage(f"Imagen guardada en: {file_path}")
            QMessageBox.information(self, "Éxito", "La imagen se guardó correctamente.")
        else:
            QMessageBox.critical(self, "Error", "No se pudo guardar la imagen.")


def main():
    app = QApplication(sys.argv)
    # Windows pasa la ruta del archivo como argumento cuando "Abrir con" usa este programa
    start_path = sys.argv[1] if len(sys.argv) > 1 else None
    window = ImageViewer(start_path)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()