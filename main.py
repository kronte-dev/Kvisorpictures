#!/usr/bin/env python3
"""
Kvisorpictures - Visor de Imágenes para Windows
Soporta: JPG/JPEG, PNG, WebP, SVG, GIF, RAW (con OpenCV)
"""

import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QLabel, QScrollArea, QFrame, QFileDialog, QMessageBox, QFont)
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
        prev_button = QPushButton("< Anterior")
        next_button = QPushButton("Siguiente >")
        zoom_in_button = QPushButton("Zoom +")
        zoom_out_button = QPushButton("Zoom -")
        
        # Configurar fuentes para los botones
        font = QFont("Arial", 12)
        prev_button.setFont(font)
        next_button.setFont(font)
        zoom_in_button.setFont(font)
        zoom_out_button.setFont(font)
        
        # Estilos de los botones
        style = """
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: 2px solid #4CAF50;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b45;
            }
        """
        prev_button.setStyleSheet(style)
        next_button.setStyleSheet(style)
        zoom_in_button.setStyleSheet(style)
        zoom_out_button.setStyleSheet(style)
        
        nav_layout.addWidget(prev_button)
        nav_layout.addWidget(next_button)
        nav_layout.addSpacing(10)
        nav_layout.addWidget(zoom_in_button)
        nav_layout.addWidget(zoom_out_button)
        layout.addLayout(nav_layout)
        
        # Área de scroll para las imágenes
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { background-color: white; }")
        layout.addWidget(scroll_area)
        
        # Conectar señales y slots
        prev_button.clicked.connect(lambda: self.navigate(-1))
        next_button.clicked.connect(lambda: self.navigate(1))
        zoom_in_button.clicked.connect(self.zoom_in)
        zoom_out_button.clicked.connect(self.zoom_out)
    
    def navigate(self, direction):
        """Navegar entre imágenes"""
        if not self.image_list:
            return
        
        new_index = self.current_image_index + direction
        
        # Loop infinito: si llegamos al final, volver al inicio y viceversa
        while new_index >= len(self.image_list):
            new_index = 0
        while new_index < 0:
            new_index = len(self.image_list) - 1
        
        self.current_image_index = new_index
        self.load_image()
    
    def load_image(self):
        """Cargar la imagen actual"""
        if not self.image_list:
            return
        
        image_path = self.image_list[self.current_image_index]
        
        try:
            # Intentar cargar con Pillow primero (mejor calidad)
            pil_image = Image.open(image_path)
            
            # Convertir a RGB si es necesario (para manejar imágenes con transparencia)
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Convertir a QPixmap
            format = QImage.Format_RGB888
            qimage = QImage(pil_image.tobytes(), pil_image.width, pil_image.height, format)
            pixmap = QPixmap.fromImage(qimage)
            
            # Aplicar zoom
            scaled_pixmap = pixmap.scaled(
                scroll_area.viewport().width() - 20,
                scroll_area.viewport().height() - 20,
                Qt.KeepAspectRatioByExpanding
            )
            
            # Crear etiqueta para mostrar la imagen
            image_label = QLabel()
            image_label.setPixmap(scaled_pixmap)
            layout.replaceWidget(scroll_area, image_label)
            scroll_area.removeWidget(image_label)
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Al cargar la imagen: {e}")
    
    def zoom_in(self):
        """Aumentar el zoom"""
        if self.zoom_level < MAX_ZOOM:
            self.zoom_level *= 1.2
            self.load_image()
    
    def zoom_out(self):
        """Disminuir el zoom"""
        if self.zoom_level > MIN_ZOOM:
            self.zoom_level /= 1.2
            self.load_image()


def main():
    app = QApplication(sys.argv)
    window = ImageViewer()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
