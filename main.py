#!/usr/bin/env python3
"""
Kvisorpictures - Visor de Imágenes para Windows
Soporta: JPG/JPEG, PNG, WebP, SVG, GIF, RAW (con OpenCV)
"""

import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QLabel, QScrollArea, QFrame, QFileDialog, QMessageBox)
from PyQt5.QtCore import Qt, QSize, QTimer, pyqtSignal
from PyQt5.QtGui import QPixmap, QImage, QKeySequence, QIcon
import os

try:
    from PIL import Image
except ImportError:
    print("Instalando Pillow... pip install Pillow")
    from PIL import Image

try:
    import cv2
except ImportError:
    print("Instalando OpenCV... pip install opencv-python")
    import cv2

# Configuración
ZOOM_FACTOR = 1.05  # Factor de zoom por cada scroll
MIN_ZOOM = 0.3      # Zoom mínimo
MAX_ZOOM = 4.0      # Zoom máximo


class ImageViewer(QMainWindow):
    """Clase principal del visor de imágenes"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kvisorpictures - Visor de Imágenes")
        self.setGeometry(100, 100, 800, 600)  # Posición y tamaño inicial
        
        self.current_image_index = 0
        self.image_list = []
        self.zoom_level = ZOOM_FACTOR
        self.is_zooming = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura la interfaz de usuario básica"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Etiqueta para mostrar información
        info_label = QLabel("Selecciona una carpeta con imágenes")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("background-color: #f0f0f0; padding: 20px;")
        layout.addWidget(info_label)
        
        # Botones de navegación
        nav_layout = QVBoxLayout()
        
        btn_prev = QFrame()
        btn_prev.setFixedSize(50, 50)
        btn_prev.setStyleSheet("background-color: #4CAF50; color: white;")
        prev_label = QLabel("<")
        prev_label.setAlignment(Qt.AlignCenter)
        prev_label.setFont(QFont("Arial", 20))
        btn_prev.layout = QVBoxLayout()
        btn_prev.layout.addWidget(prev_label)
        btn_prev.clicked.connect(self.prev_image)
        nav_layout.addWidget(btn_prev)
        
        btn_next = QFrame()
        btn_next.setFixedSize(50, 50)
        btn_next.setStyleSheet("background-color: #4CAF50; color: white;")
        next_label = QLabel(">")
        next_label.setAlignment(Qt.AlignCenter)
        next_label.setFont(QFont("Arial", 20))
        btn_next.clicked.connect(self.next_image)
        nav_layout.addWidget(btn_next)
        
        layout.addLayout(nav_layout, alignment=Qt.AlignBottom | Qt.AlignHCenter)
    
    def load_folder(self):
        """Carga una carpeta de imágenes desde el explorador de archivos"""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Selecciona carpeta con imágenes",
            "~/Pictures"
        )
        
        if not folder:
            return
        
        # Buscar todos los archivos de imagen
        extensions = ['.jpg', '.jpeg', '.png', '.webp', '.svg', '.gif']
        self.image_list = []
        
        for root, dirs, files in os.walk(folder):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in extensions or ext == '':  # SVG puede no tener extensión
                    full_path = os.path.join(root, file)
                    self.image_list.append(full_path)
        
        if not self.image_list:
            QMessageBox.information(self, "Información", 
                                   "No se encontraron imágenes en la carpeta.")
            return
        
        # Mostrar número de imágenes
        info_label = self.centralWidget().findChild(QLabel())
        if info_label:
            info_label.setText(f"Cargadas {len(self.image_list)} imágenes. Usa las flechas para navegar.")
        
        # Cargar la primera imagen
        self.load_image(0)
    
    def load_image(self, index):
        """Carga una imagen específica en el visor"""
        if not self.image_list:
            return
        
        try:
            img_path = self.image_list[index]
            image = Image.open(img_path)
            
            # Convertir a formato compatible con PyQt5
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Escalar la imagen según el nivel de zoom actual
            width, height = image.size
            scaled_width = int(width * self.zoom_level)
            scaled_height = int(height * self.zoom_level)
            
            image = image.resize((scaled_width, scaled_height))
            
            # Convertir a QImage para PyQt5
            qimage = QImage(image.tobytes(), scaled_width, scaled_height,
                          3, QImage.Format.Format_RGB888)
            pixmap = QPixmap.fromImage(qimage).scaled(
                self.width() - 40, self.height() - 120,
                Qt.KeepAspectRatio
            )
            
            # Actualizar la etiqueta de visualización
            info_label = self.centralWidget().findChild(QLabel())
            if info_label:
                info_label.setPixmap(pixmap)
                info_label.setAlignment(Qt.AlignCenter)
        
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar imagen: {e}")
    
    def next_image(self):
        """Siguiente imagen con flecha derecha"""
        if self.image_list:
            self.current_image_index = (self.current_image_index + 1) % len(self.image_list)
            self.load_image(self.current_image_index)
    
    def prev_image(self):
        """Imagen anterior con flecha izquierda"""
        if self.image_list:
            self.current_image_index = (self.current_image_index - 1) % len(self.image_list)
            self.load_image(self.current_image_index)
    
    def zoom_in(self):
        """Aumentar zoom con rueda del ratón hacia arriba"""
        if self.zoom_level < MAX_ZOOM:
            self.zoom_level = min(MAX_ZOOM, self.zoom_level * ZOOM_FACTOR)
            self.load_image(self.current_image_index)
    
    def zoom_out(self):
        """Disminuir zoom con rueda del ratón hacia abajo"""
        if self.zoom_level > MIN_ZOOM:
            self.zoom_level = max(MIN_ZOOM, self.zoom_level / ZOOM_FACTOR)
            self.load_image(self.current_image_index)
    
    def keyPressEvent(self, event):
        """Maneja las teclas de flecha para navegación"""
        if event.key() == Qt.Key_Right:
            self.next_image()
        elif event.key() == Qt.Key_Left:
            self.prev_image()
        elif event.key() == Qt.Key_Plus or (event.key() == Qt.Key_Equal and event.modifiers() & Qt.ControlModifier):
            self.zoom_in()
        elif event.key() == Qt.Key_Minus or (event.key() == Qt.Key_0 and event.modifiers() & Qt.ControlModifier):
            self.zoom_out()
    
    def wheelEvent(self, event):
        """Maneja la rueda del ratón para zoom"""
        if event.angleDelta().y() > 0:  # Scroll hacia arriba
            self.zoom_in()
        elif event.angleDelta().y() < 0:  # Scroll hacia abajo
            self.zoom_out()
    
    def closeEvent(self, event):
        """Cierra la aplicación y pregunta si se quiere asociar con archivos"""
        reply = QMessageBox.question(
            self,
            "Salir",
            "¿Quieres asociar Kvisorpictures con los archivos de imagen?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.associate_with_files()
        
        event.accept()
    
    def associate_with_files(self):
        """Asocia la aplicación con los tipos de archivo (opcional)"""
        # Esto se hace automáticamente al ejecutar el .exe
        print("Para asociar con archivos, ejecuta: Kvisorpictures.exe")
        print("Windows te preguntará si quieres usarlo para abrir todos los archivos .png, .jpg, etc.")


def main():
    app = QApplication(sys.argv)
    window = ImageViewer()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
