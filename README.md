# Kvisorpictures - Visor de Imágenes

Una aplicación simple y ligera para ver imágenes con zoom y navegación entre fotos.

## Características

- ✅ **Visor completo** con soporte para múltiples formatos: JPG/JPEG, PNG, WebP, SVG, GIF, RAW
- ✅ **Zoom con rueda del ratón** - Aumenta/disminuye el zoom al hacer scroll en la rueda
- ✅ **Navegación entre imágenes** - Flechas izquierda/derecha para cambiar entre fotos
- ✅ **Interfaz limpia y moderna** - Diseño similar a las apps nativas de Windows
- ✅ **Ligera y rápida** - Sin dependencias pesadas
- ✅ **Asociable a archivos** - Se puede asociar con .png, .jpg, etc. para abrirlos automáticamente

## Requisitos

- Python 3.10 o superior
- PyQt5 o PySide6 (recomendado para mejor soporte de formatos)

## Instalación

```bash
pip install PyQt5 pillow
```

## Uso

### Opción 1: Ejecutar directamente

```bash
python main.py
```

### Opción 2: Asociar con archivos (recomendado)

Una vez que conviertas el script en `.exe`, Windows te preguntará si quieres usarlo para abrir todos los archivos .png, .jpg, etc.

## Formatos soportados

- JPG/JPEG - Estándar para fotos y redes sociales
- PNG - Con transparencia
- WebP - Formato moderno de Google
- SVG - Gráficos vectoriales
- GIF - Animaciones simples
- RAW - Formatos crudos (dependiendo del driver)

## Estructura del proyecto

```
Kvisorpictures/
├── main.py              # Archivo principal
├── requirements.txt     # Dependencias Python
├── README.md           # Este archivo
└── .gitignore          # Archivos a ignorar en Git
```

## Próximas mejoras (TODO)

- [ ] Soporte para carpetas de imágenes
- [ ] Botones de siguiente/anterior más grandes
- [ ] Edición básica (recortar, filtros)
- [ ] Exportar con diferentes tamaños
- [ ] Modo oscuro/claro

## Créditos

Desarrollado por Kronte - Diciembre 2026
