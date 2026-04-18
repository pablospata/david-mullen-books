#!/bin/bash
# Compila los capítulos del libro traducido en un solo libro-completo.md

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"
ES_DIR="$BASE_DIR/es"
OUTPUT="$ES_DIR/libro-completo.md"

# Lista explícita de archivos en orden
BOOK_FILES=(
    "00-titulo-y-agradecimientos.md"
    "00-introduccion.md"
    "01-el-concepto-detras-del-proceso.md"
    "02-motivacion.md"
    "03-los-numeros-que-necesitas.md"
    "04-marketing-de-nicho.md"
    "05-consiguiendo-la-cita.md"
    "06-la-cita.md"
    "07-convirtiendo-prospectos-en-clientes.md"
    "08-gestion-del-tiempo-para-asesores-nuevos.md"
    "09-equilibrando-clientes-y-prospectos.md"
    "00-introduccion-parte2.md"
    "10-gestion-patrimonial.md"
    "11-activos-externos.md"
    "12-apalancando-clientes.md"
    "13-ampliando-la-relacion-con-el-cliente.md"
    "14-tu-mercado-natural.md"
    "15-retencion-de-clientes.md"
    "16-gestion-del-tiempo-y-asistente.md"
    "17-equipos.md"
    "18-el-mercado-del-millonario.md"
    "19-mas-alla-de-un-millon.md"
    "00-introduccion-parte3.md"
    "20-seminarios.md"
    "21-marketing-de-eventos.md"
    "22-marketing-en-redes-sociales.md"
    "23-networking.md"
    "24-experiencia-pasada-y-contactos.md"
    "25-adopta-un-pueblo.md"
    "26-duenos-de-negocios.md"
    "27-agentes-inmobiliarios.md"
    "28-ejecutivos.md"
    "29-influenciadores.md"
    "30-marketing-de-exalumnos.md"
    "31-planes-de-jubilacion.md"
    "32-jubilados.md"
    "33-dinero-en-movimiento.md"
    "34-organizaciones-sin-fines-de-lucro.md"
)

# Limpiar archivo de salida
> "$OUTPUT"

echo "📖 Compilando libro completo..."

first=true
for basename in "${BOOK_FILES[@]}"; do
    f="$ES_DIR/$basename"
    if [ ! -f "$f" ]; then
        echo "  ⚠ No encontrado: $basename"
        continue
    fi

    # Insertar separador entre capítulos
    if [ "$first" = true ]; then
        first=false
    else
        echo -e "\n---\n" >> "$OUTPUT"
    fi

    cat "$f" >> "$OUTPUT"
    echo "  ✅ $basename"
done

total_chars=$(wc -c < "$OUTPUT")
total_lines=$(wc -l < "$OUTPUT")
echo ""
echo "📊 Libro compilado: $total_lines líneas, $total_chars caracteres"
echo "📁 Guardado en: $OUTPUT"
