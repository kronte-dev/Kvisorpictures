# Kvisorpictures - Visor de Imágenes

Una aplicación simple y ligera para ver imágenes con zoom y navegación entre fotos.

## Características

- ✅ **Visor completo** con soporte para múltiples formatos: JPG/JPEG, PNG, WebP, SVG, GIF, RAW
- ✅ **Zoom con rueda del ratón** - Aumenta/disminuye el zoom al hacer scroll en la rueda
- ✅ **Navegación entre imágenes** - Flechas izquierda/derecha para cambiar entre fotos
- ✅ **Establecer como papel tapiz** - Cambia el fondo de escritorio directamente desde la aplicación (Ctrl+W)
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

## Compilar a ejecutable (.exe)

En Windows, haz doble clic en `build.bat` o ejecuta en la carpeta del proyecto:

```bat
build.bat
```

El ejecutable queda en `dist\Kvisorpictures.exe`.

## Formatos soportados

- JPG/JPEG - Estándar para fotos y redes sociales
- PNG - Con transparencia
- WebP - Formato moderno de Google
- SVG - Gráficos vectoriales
- GIF - Animaciones simples
- RAW - Formatos crudos (dependiendo del driver)


## Próximas mejoras (TODO)

- [ ] Edición básica (recortar, filtros)
- [ ] Exportar con diferentes tamaños
- [ ] Modo oscuro/claro

## Créditos

Desarrollado por Kronte - Diciembre 2026
