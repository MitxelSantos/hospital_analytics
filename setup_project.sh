#!/bin/bash
# Setup script para el analizador de CM Hospital
# Ejecutar desde: /home/lovecraft/proyectos/hospital_analytics/

echo "🏥 Setup del Analizador de Community Managers - Hospital"
echo "======================================================="

# Verificar que estamos en el directorio correcto
CURRENT_DIR=$(pwd)
EXPECTED_DIR="/home/lovecraft/proyectos/hospital_analytics"

if [[ "$CURRENT_DIR" != "$EXPECTED_DIR" ]]; then
    echo "❌ Error: Este script debe ejecutarse desde $EXPECTED_DIR"
    echo "   Directorio actual: $CURRENT_DIR"
    echo "   Ejecuta: cd $EXPECTED_DIR && ./setup_project.sh"
    exit 1
fi

echo "✅ Directorio correcto: $CURRENT_DIR"

# Crear subdirectorios si no existen
echo "📁 Verificando estructura de directorios..."
mkdir -p data
mkdir -p output

echo "✅ Estructura verificada:"
echo "   $(pwd)/"
echo "   ├── data/"
echo "   └── output/"

# Verificar Python y pip
echo "🐍 Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 no encontrado. Instalando..."
    sudo apt update
    sudo apt install python3 python3-pip -y
else
    echo "✅ Python3 encontrado: $(python3 --version)"
fi

echo "📦 Verificando pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 no encontrado. Instalando..."
    sudo apt install python3-pip -y
else
    echo "✅ pip3 encontrado: $(pip3 --version)"
fi

# Crear requirements.txt si no existe
if [[ ! -f "requirements.txt" ]]; then
    echo "📝 Creando requirements.txt..."
    cat > requirements.txt << 'EOF'
pandas>=1.5.0
plotly>=5.15.0
numpy>=1.21.0
EOF
else
    echo "✅ requirements.txt ya existe"
fi

# Instalar dependencias
echo "📥 Instalando dependencias..."
pip3 install -r requirements.txt

# Verificar archivos CSV existentes en data/
echo "🔍 Verificando archivos CSV en data/..."
if ls data/*.csv 1> /dev/null 2>&1; then
    echo "✅ Archivos CSV encontrados en data/:"
    ls -la data/*.csv
    CSV_IN_DATA=true
else
    echo "❌ No se encontraron archivos CSV en data/"
    CSV_IN_DATA=false
fi

# Si no hay archivos en data/, buscar en Windows
if [[ "$CSV_IN_DATA" == false ]]; then
    echo "🔍 Buscando archivos CSV en Windows..."
    DOWNLOADS_PATH="/mnt/c/Users/lovecraft/Downloads"
    DESKTOP_PATH="/mnt/c/Users/lovecraft/Desktop"
    DOCUMENTS_PATH="/mnt/c/Users/lovecraft/Documents"

    # Función para copiar archivos CSV
    copy_csv_files() {
        local source_path="$1"
        local source_name="$2"
        
        if [ -d "$source_path" ]; then
            CSV_COUNT=$(find "$source_path" -maxdepth 1 -name "*.csv" | wc -l)
            echo "   Encontrados $CSV_COUNT archivos CSV en $source_name"
            
            if [ $CSV_COUNT -gt 0 ]; then
                echo "¿Copiar archivos CSV desde $source_name a data/? (y/n)"
                read -r response
                if [[ "$response" =~ ^[Yy]$ ]]; then
                    cp "$source_path"/*.csv ./data/ 2>/dev/null || echo "   Algunos archivos no se pudieron copiar"
                    echo "   ✅ Archivos copiados a data/"
                    return 0
                fi
            fi
        fi
        return 1
    }

    # Buscar en diferentes ubicaciones
    copy_csv_files "$DOWNLOADS_PATH" "Downloads" || \
    copy_csv_files "$DESKTOP_PATH" "Desktop" || \
    copy_csv_files "$DOCUMENTS_PATH" "Documents"
fi

# Verificar archivos específicos necesarios
echo ""
echo "🔍 Verificando archivos necesarios en data/:"
REQUIRED_FILES=(
    "Feb-01-2024_Apr-30-2024_24910619378529589.csv"
    "May-01-2024_Jul-31-2024_751216384380231.csv"
    "Aug-01-2024_Oct-31-2024_1850229632227326.csv"
    "Nov-01-2024_Jan-31-2025_1118965529661238.csv"
    "Feb-01-2025_Apr-30-2025_1087447270232009.csv"
    "May-01-2025_Jul-31-2025_24665469019772171.csv"
    "Aug-01-2025_Sep-05-2025_1211844287625082.csv"
    "Seguidores.csv"
)

FOUND_COUNT=0
for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "data/$file" ]; then
        echo "   ✅ $file"
        ((FOUND_COUNT++))
    else
        echo "   ❌ $file"
    fi
done

echo ""
echo "📊 Archivos encontrados: $FOUND_COUNT/${#REQUIRED_FILES[@]}"

if [[ $FOUND_COUNT -eq 0 ]]; then
    echo ""
    echo "⚠️  No se encontraron archivos necesarios en data/"
    echo "💡 Opciones:"
    echo "   1. Copia manualmente: cp /mnt/c/Users/lovecraft/Downloads/*.csv ./data/"
    echo "   2. O coloca los archivos en data/ y vuelve a ejecutar este script"
fi

# Configurar alias útil
echo "🔧 Configurando alias..."
ALIAS_LINE="alias hospital='cd /home/lovecraft/proyectos/hospital_analytics'"
if ! grep -q "$ALIAS_LINE" ~/.bashrc; then
    echo "$ALIAS_LINE" >> ~/.bashrc
    echo "   ✅ Alias 'hospital' agregado a ~/.bashrc"
else
    echo "   ✅ Alias 'hospital' ya existe"
fi

# Verificar script principal
if [ ! -f "hospital_cm_analyzer.py" ]; then
    echo ""
    echo "⚠️  Script principal no encontrado."
    echo "   Coloca 'hospital_cm_analyzer.py' en este directorio"
else
    echo ""
    echo "✅ Script principal encontrado"
fi

echo ""
echo "✅ Setup completado!"
echo "📍 Directorio del proyecto: $(pwd)"
echo ""

if [[ $FOUND_COUNT -ge 7 ]]; then
    echo "🚀 ¡Listo para ejecutar!"
    echo "   python3 hospital_cm_analyzer.py"
else
    echo "🚀 Próximos pasos:"
    echo "   1. Coloca todos los archivos CSV en data/"
    echo "   2. Ejecuta: python3 hospital_cm_analyzer.py"
fi

echo ""
echo "💡 Comandos útiles:"
echo "   hospital                    # Ir al directorio del proyecto (después de source ~/.bashrc)"
echo "   code .                      # Abrir en VSCode"
echo "   ls -la data/                # Ver archivos en data/"
echo "   ls -la output/              # Ver reportes generados"
echo ""
echo "🔄 Para aplicar el alias ahora: source ~/.bashrc"