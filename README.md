# 🏥 Analizador de Community Managers - Hospital

## 📋 Descripción
Script para analizar y comparar el rendimiento entre dos períodos de gestión de redes sociales:
- **CM 1 Sola** (Feb-Mayo 2024)
- **Ambas CMs** (Junio 2024-Septiembre 2025)

## 📁 Estructura del Proyecto
```
/home/lovecraft/proyectos/hospital_analytics/
├── hospital_cm_analyzer.py     # Script principal
├── requirements.txt            # Dependencias
├── setup_project.sh           # Script de configuración
├── README.md                  # Documentación
├── data/                      # Archivos CSV de entrada
│   ├── Feb-01-2024_Apr-30-2024_24910619378529589.csv
│   ├── May-01-2024_Jul-31-2024_751216384380231.csv
│   ├── Aug-01-2024_Oct-31-2024_1850229632227326.csv
│   ├── Nov-01-2024_Jan-31-2025_1118965529661238.csv
│   ├── Feb-01-2025_Apr-30-2025_1087447270232009.csv
│   ├── May-01-2025_Jul-31-2025_24665469019772171.csv
│   ├── Aug-01-2025_Sep-05-2025_1211844287625082.csv
│   └── Seguidores.csv
└── output/                    # Reportes generados
    └── reporte_cm_hospital.html
```

## 🚀 Instalación y Uso (VSCode + WSL)

### Setup Rápido (Recomendado)
```bash
# 1. Crear y navegar al directorio del proyecto
mkdir -p /home/lovecraft/proyectos/hospital_analytics
cd /home/lovecraft/proyectos/hospital_analytics

# 2. Colocar archivos del proyecto aquí:
#    - hospital_cm_analyzer.py
#    - requirements.txt  
#    - setup_project.sh
#    - README.md

# 3. Ejecutar setup automático
chmod +x setup_project.sh
./setup_project.sh
```

### ¿Qué hace el setup automático?
1. **Verifica** que estés en el directorio correcto
2. **Crea** subdirectorios `data/` y `output/` 
3. **Instala** Python y dependencias necesarias
4. **Busca** archivos CSV primero en `data/`, luego en Downloads/Desktop si no los encuentra
5. **Verifica** que tengas todos los archivos necesarios
6. **Configura** alias útil para navegación rápida

### Setup Manual

### 1. Crear estructura del proyecto
```bash
# Crear directorios
mkdir -p /home/lovecraft/proyectos/hospital_analytics/{data,output}
cd /home/lovecraft/proyectos/hospital_analytics

# Verificar estructura
tree . || ls -la
```

### 2. Preparar entorno WSL
```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python y pip si no están
sudo apt install python3 python3-pip -y

# Verificar instalación
python3 --version
pip3 --version
```

### 3. Instalar dependencias
```bash
pip3 install -r requirements.txt
```

### 4. Colocar archivos CSV en data/
```bash
# Opción A: Copiar desde Downloads
cp /mnt/c/Users/lovecraft/Downloads/*.csv ./data/

# Opción B: Copiar desde Desktop  
cp /mnt/c/Users/lovecraft/Desktop/*.csv ./data/

# Opción C: Copiar desde ubicación específica
cp /mnt/c/path/to/your/files/*.csv ./data/

# Verificar archivos
ls -la data/*.csv
```

**Archivos necesarios en data/:**
- `Feb-01-2024_Apr-30-2024_24910619378529589.csv`
- `May-01-2024_Jul-31-2024_751216384380231.csv`
- `Aug-01-2024_Oct-31-2024_1850229632227326.csv`
- `Nov-01-2024_Jan-31-2025_1118965529661238.csv`
- `Feb-01-2025_Apr-30-2025_1087447270232009.csv`
- `May-01-2025_Jul-31-2025_24665469019772171.csv`
- `Aug-01-2025_Sep-05-2025_1211844287625082.csv`
- `Seguidores.csv`

### 5. Ejecutar análisis
```bash
# Asegurarse de estar en el directorio del proyecto
cd /home/lovecraft/proyectos/hospital_analytics

# Ejecutar el script
python3 hospital_cm_analyzer.py
```

### 6. Ver resultados
```bash
# El reporte se genera en output/
ls -la output/reporte_cm_hospital.html

# Abrir desde WSL
explorer.exe output/reporte_cm_hospital.html

# O copiar a Desktop
cp output/reporte_cm_hospital.html /mnt/c/Users/lovecraft/Desktop/
```

## 💡 Tips para VSCode + WSL

### Abrir proyecto en VSCode
```bash
# Desde WSL, abrir proyecto en VSCode
cd /home/lovecraft/proyectos/hospital_analytics
code .
```

### Ejecutar desde VSCode
1. **Terminal integrado:** `Ctrl+`` (backtick)
2. **Ejecutar:** `python3 hospital_cm_analyzer.py`
3. **Ver output:** Navega a `output/` en el explorador

### Acceso rápido a archivos
```bash
# Ver estructura del proyecto
tree /home/lovecraft/proyectos/hospital_analytics

# Navegar rápidamente
alias hospital='cd /home/lovecraft/proyectos/hospital_analytics'
# Agregar al .bashrc para hacerlo permanente
echo "alias hospital='cd /home/lovecraft/proyectos/hospital_analytics'" >> ~/.bashrc
```

## 📊 Métricas Analizadas

### Productividad
- Total de publicaciones por período
- Publicaciones por mes
- Distribución de tipos de contenido
- Evolución temporal

### Engagement
- Alcance total y promedio
- Interacciones (reacciones + comentarios + shares)
- Engagement rate
- Calidad del contenido

### Crecimiento
- Nuevos seguidores por día/mes
- Tendencias de crecimiento
- Impacto de los cambios

## 🎯 Resultados Esperados

El script generará:
- **Gráficos interactivos** comparando ambos períodos
- **Métricas clave** en formato visual
- **Insights automáticos** sobre el impacto de los cambios
- **Reporte profesional** listo para presentar

## 🔧 Análisis Adicionales Posibles

Con los mismos datos se podrían realizar:
- Análisis de horarios óptimos de publicación
- Rendimiento por tipo de contenido específico
- Correlación entre frecuencia y engagement
- Análisis de días de la semana más efectivos
- Estacionalidad en el engagement
- Análisis de sentimientos en comentarios
- Rendimiento por dispositivo de acceso

## 🐛 Resolución de Problemas (WSL)

### Error de archivos no encontrados
```bash
# Verificar estructura del proyecto
tree /home/lovecraft/proyectos/hospital_analytics
# o
ls -la /home/lovecraft/proyectos/hospital_analytics/data/

# Si faltan archivos, buscarlos
find /mnt/c -name "*.csv" -path "*/Downloads/*" 2>/dev/null | head -10
```

### Error de permisos
```bash
# Dar permisos al script
chmod +x /home/lovecraft/proyectos/hospital_analytics/hospital_cm_analyzer.py

# Verificar permisos de los directorios
ls -la /home/lovecraft/proyectos/hospital_analytics/
```

### Error "módulo no encontrado"
```bash
# Verificar instalación de dependencias
cd /home/lovecraft/proyectos/hospital_analytics
pip3 list | grep -E "(pandas|plotly|numpy)"

# Reinstalar si es necesario
pip3 install -r requirements.txt --force-reinstall
```

### Problemas con el directorio
```bash
# Verificar que estás en el lugar correcto
pwd
# Debería mostrar: /home/lovecraft/proyectos/hospital_analytics

# Si no, navegar ahí
cd /home/lovecraft/proyectos/hospital_analytics
# o usar el alias
hospital
```

### VSCode no encuentra archivos
```bash
# Abrir VSCode en el directorio correcto
cd /home/lovecraft/proyectos/hospital_analytics
code .

# Verificar que Remote-WSL está activo
# (debería aparecer "WSL: Ubuntu" en la esquina inferior izquierda)
```

### Error de encoding en archivos CSV
```bash
# Verificar encoding de los archivos
file data/*.csv

# Si hay problemas, convertir encoding
for file in data/*.csv; do
    iconv -f utf-8 -t utf-8 "$file" > "${file}.tmp" && mv "${file}.tmp" "$file"
done
```

## 📝 Notas Técnicas

- **Fecha de corte:** 1 de Junio 2024 (separación entre períodos)
- **Fuente:** Meta Business Suite
- **Encoding:** UTF-8 con limpieza automática de caracteres problemáticos
- **Compatibilidad:** Python 3.7+

## 👥 Contacto
Para modificaciones o análisis adicionales, contacta al equipo de desarrollo.