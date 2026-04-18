---
description: Extraer un libro de Kindle Cloud Reader a Markdown limpio usando captura de pantalla + OCR
---

# 📚 Kindle Cloud Reader → Markdown

Pipeline completo para extraer libros del Kindle Cloud Reader de Amazon y convertirlos en documentos Markdown limpios y estructurados.

## Requisitos Previos

### Dependencias Python
```bash
pip install pytesseract Pillow mss pyautogui
```

### Dependencias del Sistema
```bash
# Tesseract OCR engine
sudo apt install tesseract-ocr tesseract-ocr-eng  # English
sudo apt install tesseract-ocr-spa                  # Spanish (si aplica)
```

### Preparación del Kindle
1. Abrir el libro en **Kindle Cloud Reader** (`read.amazon.com`) en el navegador
2. Poner el navegador en **pantalla completa** (F11)
3. Ajustar el **zoom** para que el texto sea legible pero la página entera sea visible
4. Navegar a la **primera página** del libro (o donde quieras empezar la captura)

---

## Fase 1: Captura de Pantalla (`capture_book.py`)

### Qué hace
Toma screenshots automáticos de cada página del Kindle, avanzando con tecla derecha. Incluye:
- **Countdown de 15 segundos** para que te posiciones en la ventana del Kindle
- **Auto-stop inteligente** que detecta cuando la pantalla no cambia (fin del libro)
- **Espera de 0.8s** entre páginas para que cargue la animación

### Configuración
Editar las variables en `capture_book.py`:

```python
# Carpeta donde se guardan las capturas
output_folder = "/ruta/al/proyecto/raw_pages"

# Número máximo de páginas (se detendrá antes si detecta el fin)
num_pages = 1000
```

### Ejecución
```bash
python3 capture_book.py
```

### Flujo
1. El script espera que presiones **ENTER** en la terminal
2. Inicia una **cuenta regresiva de 15 segundos** → cambiar a la ventana de Kindle
3. Captura automáticamente cada página
4. Se detiene solo cuando detecta que la pantalla no cambió (duplicado = fin del libro)

### Output
```
raw_pages/
├── page_0001.png
├── page_0002.png
├── ...
└── page_NNNN.png
```

> [!WARNING]
> **NO mover el mouse ni tocar el teclado** durante la captura.
> El navegador debe estar en pantalla completa y el Kindle debe ser la ventana activa.

---

## Fase 2: OCR (`process_ocr.py`)

### Qué hace
Procesa todas las capturas PNG con Tesseract OCR y genera un archivo de texto plano con todo el contenido del libro.

### Configuración
Editar las variables en `process_ocr.py`:

```python
input_folder = "/ruta/al/proyecto/raw_pages"
output_file = "/ruta/al/proyecto/full_book.txt"
```

### Ejecución
```bash
python3 process_ocr.py
```

### Output
- `full_book.txt` — texto crudo con separadores `--- Page N ---` entre cada página

> [!NOTE]
> Este paso puede tardar varios minutos dependiendo de la cantidad de páginas.
> Un libro de 200 páginas tarda ~3-5 minutos.

---

## Fase 3: Limpieza Automática (`clean_to_md.py`)

### Qué hace
Parsea `full_book.txt` y genera un Markdown estructurado, limpiando:

- ❌ Headers del navegador (URLs, "Kindle Library", "EB Kindle", etc.)
- ❌ Números de página sueltos
- ❌ Artefactos OCR de 1-2 caracteres ("Cc", "Ra", "Or", etc.)
- ❌ Comillas sueltas al inicio de línea (artefacto de Kindle)
- ❌ Símbolos OCR como `#`, `«`, `(e)`, `(@)` convertidos/removidos
- ✅ Chapters detectados y formateados como `# Chapter N: Título`
- ✅ Parts del libro formateados como `# Part N: Título`
- ✅ Secciones ALL-CAPS convertidas a `## Heading`
- ✅ Bullet points normalizados (`+`, `¢`, `#` → `-`)
- ✅ Listas numeradas preservadas

### Configuración — IMPORTANTE para cada libro nuevo
Editar estas variables en `clean_to_md.py`:

```python
# 1. Rutas de entrada/salida
INPUT = "/ruta/al/proyecto/full_book.txt"
OUTPUT = "/ruta/al/proyecto/nombre_del_libro.md"

# 2. Título que se repite en cada página (header/footer)
title_line = "TÍTULO DEL LIBRO EN MAYÚSCULAS COMO APARECE EN EL KINDLE"

# 3. Tabla de capítulos (número → título)
CHAPTER_TITLES = {
    1: "Primer Capítulo",
    2: "Segundo Capítulo",
    # ... completar con la tabla de contenido del libro
}

# 4. Tabla de partes (si el libro tiene partes)
PART_TITLES = {
    1: "Primera Parte",
    2: "Segunda Parte",
}

# 5. Header del documento final
header = """# Título del Libro
## Subtítulo
### By Autor

---

"""
```

### Adaptaciones por libro
Cada libro puede tener artefactos OCR diferentes. Revisar:

1. **`skip_patterns`**: Agregar nuevos patrones de basura específicos del libro
2. **`subheader_patterns`**: Agregar patrones de sub-headers que el libro use
3. **Chapter detection**: Si el libro no usa "CHAPTER N", adaptar el regex `r'^CHAPTER\s+(\d+)'`
4. **Part detection**: Si el libro no usa "(e) PART. N", adaptar el regex de detección de partes

### Ejecución
```bash
python3 clean_to_md.py
```

### Verificación automática
El script reporta estadísticas al terminar:
```
✅ Limpieza completa!
   Partes detectadas: 3
   Capítulos detectados: 34
   Secciones detectadas: 217
   Palabras totales: 109,382
```

---

## Fase 4: Corrección Manual (con IA o manual)

### Problemas que requieren corrección manual

Estos problemas son **inherentes al OCR** y no se pueden resolver automáticamente:

#### 1. Párrafos decorativos de apertura de capítulo
Los libros usan tipografía decorativa (drop caps, small caps) en la primera línea de cada capítulo. El OCR no puede leerla correctamente.

**Cómo detectar:**
```bash
# Ver la primera línea de cada capítulo
for ch in $(seq 1 34); do
  line=$(grep -n "^# Chapter $ch:" ARCHIVO.md | head -1 | cut -d: -f1)
  next=$((line+2))
  echo -n "CH$ch: "
  sed -n "${next}p" ARCHIVO.md | head -c 80
  echo
done
```

**Cómo corregir:** Reescribir manualmente (o con ayuda de IA) la primera oración de cada capítulo.

#### 2. Typos típicos de OCR
Estos son errores de reconocimiento esparcidos en todo el texto:
- `itis` → `it is`
- `Ihave` → `I have`
- `zelationship` → `relationship`
- `thelr` → `their`
- `moze` → `more`
- `cizcle` → `circle`

#### 3. Residuos de portada interior
Pueden quedar líneas sueltas del título del libro que estaban en la portada interior. Buscar y eliminar.

#### 4. Headers con comillas sueltas
```bash
# Buscar headers con comillas raras
grep -n "^## .*'" ARCHIVO.md
```

### Checklist de verificación final
```bash
# Estructura correcta
grep -c "^# Part" ARCHIVO.md      # Debe dar N partes
grep -c "^# Chapter" ARCHIVO.md   # Debe dar N capítulos
grep -c "^## " ARCHIVO.md         # Secciones

# Residuos = 0
grep -c "^eee\|^(e)\|^(@)\|^«\|^Cc$\|^a DOM$\|Kindle" ARCHIVO.md

# Comillas sueltas al inicio = 0
grep -c "^'" ARCHIVO.md

# Estadísticas
wc -l ARCHIVO.md   # Líneas
wc -w ARCHIVO.md   # Palabras
```

---

## Estructura del Proyecto

```
proyecto-libro/
├── .agent/workflows/
│   └── kindle-to-markdown.md    ← este archivo
├── capture_book.py               ← Fase 1: capturas
├── process_ocr.py                ← Fase 2: OCR
├── clean_to_md.py                ← Fase 3: limpieza (ADAPTAR POR LIBRO)
├── raw_pages/                    ← capturas PNG
│   ├── page_0001.png
│   └── ...
├── full_book.txt                 ← texto crudo OCR
└── nombre_del_libro.md           ← resultado final
```

---

## Tips y Lecciones Aprendidas

> [!TIP]
> **Separar las fases** es clave. Si algo falla en la limpieza, no necesitás recapturar el libro.

> [!TIP]
> **El zoom del Kindle importa.** Un zoom más grande = mejor OCR, pero menos texto por página = más capturas.

> [!TIP]
> **Tesseract funciona mejor con texto limpio y grande.** Si el OCR tiene muchos errores, probar con un zoom mayor en el Kindle.

> [!WARNING]
> **No mover el mouse durante la captura.** El script usa pyautogui para presionar la tecla derecha. Cualquier interacción puede romper el flujo.

> [!WARNING]
> **El script `clean_to_md.py` es específico por libro.** Los patrones de limpieza, los títulos de capítulos, y la detección de partes deben adaptarse para cada libro nuevo.

> [!IMPORTANT]
> **Los párrafos decorativos de apertura de capítulo siempre van a necesitar corrección manual.** Es un límite inherente del OCR con tipografía decorativa. Tenerlo en cuenta como un paso obligatorio.

> [!NOTE]
> **El auto-stop funciona comparando frames consecutivos.** Si la última página del libro es igual a la anterior (por ejemplo, una página en blanco), se detendrá correctamente. Si hay animaciones o cambios menores entre frames, puede fallar — ajustar el `time.sleep(0.8)` si es necesario.
