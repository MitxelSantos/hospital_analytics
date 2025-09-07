#!/usr/bin/env python3
"""
Analizador Comparativo de Community Managers - Hospital
Análisis dual de rendimiento con períodos balanceados
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo
from datetime import datetime, timedelta
import numpy as np
from pathlib import Path
import os
import warnings
warnings.filterwarnings('ignore')

class HospitalCMAnalyzer:
    def __init__(self):
        """Inicializar el analizador de Community Managers."""
        self.df_contenido = pd.DataFrame()
        self.df_seguidores = pd.DataFrame()
        
    def cargar_archivos_contenido(self, archivos_csv):
        """Cargar y consolidar todos los archivos CSV de contenido."""
        dataframes = []
        
        for archivo in archivos_csv:
            try:
                print(f"📂 Cargando: {Path(archivo).name}")
                df = pd.read_csv(archivo, encoding='utf-8')
                
                # Limpiar y estandarizar columnas
                df = self._limpiar_dataframe_contenido(df)
                dataframes.append(df)
                
            except Exception as e:
                print(f"❌ Error cargando {archivo}: {e}")
                continue
        
        if dataframes:
            self.df_contenido = pd.concat(dataframes, ignore_index=True)
            self._procesar_fechas_contenido()
            print(f"✅ Cargados {len(self.df_contenido)} registros de contenido")
        else:
            raise ValueError("No se pudo cargar ningún archivo de contenido")
    
    def cargar_archivo_seguidores(self, archivo_seguidores):
        """Cargar archivo de seguidores."""
        try:
            print(f"📂 Cargando seguidores: {Path(archivo_seguidores).name}")
            
            # Leer con encoding especial para manejar problemas
            with open(archivo_seguidores, 'r', encoding='utf-8-sig') as f:
                content = f.read()
            
            # Limpiar caracteres problemáticos
            content = content.replace('\u0000', '').replace('sep=,\n', '')
            
            # Procesar líneas manualmente
            lines = content.strip().split('\n')
            data = []
            
            for line in lines[2:]:  # Saltar headers
                if '"' in line:
                    parts = line.replace('"', '').split(',')
                    if len(parts) >= 2:
                        try:
                            fecha = parts[0]
                            seguidores = int(parts[1])
                            data.append({'Fecha': fecha, 'Nuevos_Seguidores': seguidores})
                        except:
                            continue
            
            self.df_seguidores = pd.DataFrame(data)
            self._procesar_fechas_seguidores()
            print(f"✅ Cargados {len(self.df_seguidores)} días de datos de seguidores")
            
        except Exception as e:
            print(f"❌ Error cargando seguidores: {e}")
    
    def _limpiar_dataframe_contenido(self, df):
        """Limpiar y estandarizar DataFrame de contenido."""
        # Mapear columnas comunes
        columnas_map = {
            'Hora de publicación': 'fecha_publicacion',
            'Tipo de publicación': 'tipo_publicacion',
            'Alcance': 'alcance',
            'Reacciones': 'reacciones',
            'Comentarios': 'comentarios',
            'Veces que se compartió': 'shares',
            'Total de clics': 'total_clics'
        }
        
        # Renombrar columnas existentes
        for old_col, new_col in columnas_map.items():
            if old_col in df.columns:
                df = df.rename(columns={old_col: new_col})
        
        # Llenar valores nulos con 0 para métricas numéricas
        metricas_numericas = ['alcance', 'reacciones', 'comentarios', 'shares', 'total_clics']
        for metrica in metricas_numericas:
            if metrica in df.columns:
                df[metrica] = pd.to_numeric(df[metrica], errors='coerce').fillna(0)
        
        return df
    
    def _procesar_fechas_contenido(self):
        """Procesar fechas en el DataFrame de contenido."""
        if 'fecha_publicacion' in self.df_contenido.columns:
            self.df_contenido['fecha_publicacion'] = pd.to_datetime(
                self.df_contenido['fecha_publicacion'], errors='coerce'
            )
            self.df_contenido = self.df_contenido.dropna(subset=['fecha_publicacion'])
            self.df_contenido = self.df_contenido.sort_values('fecha_publicacion')
            
            # Crear columnas auxiliares
            self.df_contenido['año_mes'] = self.df_contenido['fecha_publicacion'].dt.to_period('M')
            self.df_contenido['fecha'] = self.df_contenido['fecha_publicacion'].dt.date
    
    def _procesar_fechas_seguidores(self):
        """Procesar fechas en el DataFrame de seguidores."""
        if not self.df_seguidores.empty:
            self.df_seguidores['Fecha'] = pd.to_datetime(
                self.df_seguidores['Fecha'], errors='coerce'
            )
            self.df_seguidores = self.df_seguidores.dropna(subset=['Fecha'])
            self.df_seguidores = self.df_seguidores.sort_values('Fecha')
            self.df_seguidores['año_mes'] = self.df_seguidores['Fecha'].dt.to_period('M')
    
    def dividir_periodos(self):
        """Dividir datos en períodos para ambos análisis."""
        
        # ANÁLISIS 1: Misma estacionalidad (Feb-Mayo)
        fecha_inicio_2024 = datetime(2024, 2, 1)
        fecha_fin_2024 = datetime(2024, 5, 31)
        fecha_inicio_2025 = datetime(2025, 2, 1)
        fecha_fin_2025 = datetime(2025, 5, 31)
        
        mask_feb_may_2024 = (
            (self.df_contenido['fecha_publicacion'] >= fecha_inicio_2024) &
            (self.df_contenido['fecha_publicacion'] <= fecha_fin_2024)
        )
        mask_feb_may_2025 = (
            (self.df_contenido['fecha_publicacion'] >= fecha_inicio_2025) &
            (self.df_contenido['fecha_publicacion'] <= fecha_fin_2025)
        )
        
        self.periodo_feb_may_2024 = self.df_contenido[mask_feb_may_2024].copy()
        self.periodo_feb_may_2025 = self.df_contenido[mask_feb_may_2025].copy()
        
        # ANÁLISIS 2: CM 1 completo vs primeros 4 meses Ambas CMs
        fecha_corte_cm = datetime(2024, 6, 1)
        fecha_inicio_ambas = datetime(2024, 6, 1)
        fecha_fin_ambas_4m = datetime(2024, 9, 30)
        
        mask_cm1_completo = self.df_contenido['fecha_publicacion'] < fecha_corte_cm
        mask_ambas_4m = (
            (self.df_contenido['fecha_publicacion'] >= fecha_inicio_ambas) &
            (self.df_contenido['fecha_publicacion'] <= fecha_fin_ambas_4m)
        )
        
        self.periodo_cm1_completo = self.df_contenido[mask_cm1_completo].copy()
        self.periodo_ambas_4m = self.df_contenido[mask_ambas_4m].copy()
        
        # Dividir seguidores si existen
        if not self.df_seguidores.empty:
            # Para análisis 1
            mask_seg_2024 = (
                (self.df_seguidores['Fecha'] >= fecha_inicio_2024) &
                (self.df_seguidores['Fecha'] <= fecha_fin_2024)
            )
            mask_seg_2025 = (
                (self.df_seguidores['Fecha'] >= fecha_inicio_2025) &
                (self.df_seguidores['Fecha'] <= fecha_fin_2025)
            )
            self.seguidores_feb_may_2024 = self.df_seguidores[mask_seg_2024].copy()
            self.seguidores_feb_may_2025 = self.df_seguidores[mask_seg_2025].copy()
            
            # Para análisis 2
            mask_seg_cm1 = self.df_seguidores['Fecha'] < fecha_corte_cm
            mask_seg_ambas_4m = (
                (self.df_seguidores['Fecha'] >= fecha_inicio_ambas) &
                (self.df_seguidores['Fecha'] <= fecha_fin_ambas_4m)
            )
            self.seguidores_cm1_completo = self.df_seguidores[mask_seg_cm1].copy()
            self.seguidores_ambas_4m = self.df_seguidores[mask_seg_ambas_4m].copy()
        
        print(f"📊 ANÁLISIS 1 - Misma Estacionalidad:")
        print(f"   Feb-Mayo 2024 (CM 1): {len(self.periodo_feb_may_2024)} publicaciones")
        print(f"   Feb-Mayo 2025 (Ambas): {len(self.periodo_feb_may_2025)} publicaciones")
        print(f"📊 ANÁLISIS 2 - Períodos Balanceados:")
        print(f"   CM 1 completo: {len(self.periodo_cm1_completo)} publicaciones")
        print(f"   Ambas CMs (4 meses): {len(self.periodo_ambas_4m)} publicaciones")
    
    def calcular_metricas_periodo(self, df_periodo, df_seguidores_periodo, nombre_periodo):
        """Calcular métricas para un período específico."""
        if df_periodo.empty:
            return {}
        
        # Fechas del período
        fecha_inicio = df_periodo['fecha_publicacion'].min()
        fecha_fin = df_periodo['fecha_publicacion'].max()
        dias_periodo = (fecha_fin - fecha_inicio).days + 1
        meses_periodo = dias_periodo / 30.44  # Promedio de días por mes
        
        # Métricas de productividad
        total_posts = len(df_periodo)
        posts_por_mes = total_posts / meses_periodo if meses_periodo > 0 else 0
        
        # Métricas de engagement
        total_alcance = df_periodo['alcance'].sum()
        total_reacciones = df_periodo['reacciones'].sum()
        total_comentarios = df_periodo['comentarios'].sum()
        total_shares = df_periodo['shares'].sum()
        total_interacciones = total_reacciones + total_comentarios + total_shares
        
        alcance_promedio = df_periodo['alcance'].mean()
        engagement_rate = (total_interacciones / total_alcance * 100) if total_alcance > 0 else 0
        
        # Tipos de contenido
        tipos_contenido = df_periodo['tipo_publicacion'].value_counts().to_dict()
        
        # Métricas de seguidores
        if not df_seguidores_periodo.empty:
            nuevos_seguidores_total = df_seguidores_periodo['Nuevos_Seguidores'].sum()
            seguidores_por_dia = df_seguidores_periodo['Nuevos_Seguidores'].mean()
        else:
            nuevos_seguidores_total = 0
            seguidores_por_dia = 0
        
        return {
            'nombre': nombre_periodo,
            'fecha_inicio': fecha_inicio,
            'fecha_fin': fecha_fin,
            'dias_periodo': dias_periodo,
            'meses_periodo': round(meses_periodo, 1),
            'total_posts': total_posts,
            'posts_por_mes': round(posts_por_mes, 1),
            'total_alcance': total_alcance,
            'alcance_promedio': round(alcance_promedio, 0),
            'total_interacciones': total_interacciones,
            'engagement_rate': round(engagement_rate, 2),
            'tipos_contenido': tipos_contenido,
            'nuevos_seguidores_total': nuevos_seguidores_total,
            'seguidores_por_dia': round(seguidores_por_dia, 1)
        }
    
    def generar_analisis_completo(self):
        """Generar análisis completo comparativo con ambos enfoques."""
        # Dividir períodos
        self.dividir_periodos()
        
        # ANÁLISIS 1: Misma estacionalidad (Feb-Mayo)
        metricas_feb_may_2024 = self.calcular_metricas_periodo(
            self.periodo_feb_may_2024, 
            self.seguidores_feb_may_2024 if hasattr(self, 'seguidores_feb_may_2024') else pd.DataFrame(),
            "Feb-Mayo 2024 (CM 1 Sola)"
        )
        
        metricas_feb_may_2025 = self.calcular_metricas_periodo(
            self.periodo_feb_may_2025,
            self.seguidores_feb_may_2025 if hasattr(self, 'seguidores_feb_may_2025') else pd.DataFrame(), 
            "Feb-Mayo 2025 (Ambas CMs)"
        )
        
        # ANÁLISIS 2: Períodos balanceados
        metricas_cm1_completo = self.calcular_metricas_periodo(
            self.periodo_cm1_completo, 
            self.seguidores_cm1_completo if hasattr(self, 'seguidores_cm1_completo') else pd.DataFrame(),
            "CM 1 Completo (Feb-May 2024)"
        )
        
        metricas_ambas_4m = self.calcular_metricas_periodo(
            self.periodo_ambas_4m,
            self.seguidores_ambas_4m if hasattr(self, 'seguidores_ambas_4m') else pd.DataFrame(), 
            "Ambas CMs (Jun-Sep 2024)"
        )
        
        return {
            'analisis_1': (metricas_feb_may_2024, metricas_feb_may_2025),
            'analisis_2': (metricas_cm1_completo, metricas_ambas_4m)
        }
    
    def crear_visualizaciones(self, analisis_resultados):
        """Crear todas las visualizaciones del reporte con análisis dual."""
        figs = {}
        
        # Análisis 1: Misma estacionalidad
        metricas1_a, metricas1_b = analisis_resultados['analisis_1']
        figs['productividad_1'] = self._grafico_productividad_mejorado(
            metricas1_a, metricas1_b, "📊 Análisis Principal: Misma Estacionalidad (Feb-Mayo)"
        )
        
        # Análisis 2: Períodos balanceados  
        metricas2_a, metricas2_b = analisis_resultados['analisis_2']
        figs['productividad_2'] = self._grafico_productividad_mejorado(
            metricas2_a, metricas2_b, "📊 Análisis Secundario: Períodos Balanceados (4 meses c/u)"
        )
        
        # Gráfico de tipos de contenido (solo análisis principal)
        figs['tipos_contenido'] = self._grafico_tipos_contenido_mejorado(metricas1_a, metricas1_b)
        
        # Gráfico de crecimiento de seguidores (si hay datos)
        if not self.df_seguidores.empty:
            figs['seguidores'] = self._grafico_seguidores_mejorado()
        
        return figs
    
    def _grafico_productividad_mejorado(self, metricas_a, metricas_b, titulo):
        """Gráfico de comparación de productividad mejorado estéticamente."""
        periodos = [metricas_a['nombre'], metricas_b['nombre']]
        posts_mes = [metricas_a['posts_por_mes'], metricas_b['posts_por_mes']]
        total_posts = [metricas_a['total_posts'], metricas_b['total_posts']]
        
        # Colores más atractivos
        colores = ['#2E86C1', '#E74C3C']  # Azul y rojo vibrantes
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('📈 Posts por Mes', '📊 Total de Posts'),
            specs=[[{'secondary_y': False}, {'secondary_y': False}]],
            horizontal_spacing=0.15
        )
        
        # Posts por mes con valores en las barras
        fig.add_trace(
            go.Bar(
                x=periodos, 
                y=posts_mes, 
                name='Posts/Mes',
                marker_color=colores,
                text=[f"{x:.1f}" for x in posts_mes],
                textposition='outside',
                textfont=dict(size=14, color='black', family='Arial Black'),
                marker=dict(
                    line=dict(color='white', width=2),
                    pattern_fillmode="overlay"
                )
            ),
            row=1, col=1
        )
        
        # Total posts con valores en las barras
        fig.add_trace(
            go.Bar(
                x=periodos, 
                y=total_posts, 
                name='Total Posts',
                marker_color=colores,
                showlegend=False,
                text=total_posts,
                textposition='outside',
                textfont=dict(size=14, color='black', family='Arial Black'),
                marker=dict(
                    line=dict(color='white', width=2)
                )
            ),
            row=1, col=2
        )
        
        # Calcular cambio porcentual
        cambio_posts_mes = ((posts_mes[1] - posts_mes[0]) / posts_mes[0] * 100)
        cambio_total = ((total_posts[1] - total_posts[0]) / total_posts[0] * 100)
        
        fig.update_layout(
            title=dict(
                text=f"{titulo}<br><sub>Cambio: {cambio_posts_mes:+.1f}% posts/mes | {cambio_total:+.1f}% total</sub>",
                x=0.5,
                font=dict(size=16, family='Arial Black')
            ),
            font=dict(family="Arial", size=12),
            plot_bgcolor='white',
            paper_bgcolor='#f8f9fa',
            height=450,
            showlegend=False,
            margin=dict(t=100, b=50, l=50, r=50)
        )
        
        # Mejorar ejes
        fig.update_xaxes(
            tickfont=dict(size=12, family='Arial Black'),
            showgrid=False
        )
        fig.update_yaxes(
            tickfont=dict(size=11),
            showgrid=True,
            gridcolor='#e8e8e8',
            gridwidth=1
        )
        
        return fig
    
    def _grafico_tipos_contenido_mejorado(self, metricas_a, metricas_b):
        """Gráfico de tipos de contenido mejorado."""
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "pie"}, {"type": "pie"}]],
            subplot_titles=[
                f"🔵 {metricas_a['nombre']}<br>{metricas_a['total_posts']} posts",
                f"🔴 {metricas_b['nombre']}<br>{metricas_b['total_posts']} posts"
            ]
        )
        
        # Colores consistentes para tipos de contenido
        colores_contenido = {
            'Fotos': '#3498db',
            'Videos': '#e74c3c', 
            'Reels': '#f39c12',
            'Carrusel': '#9b59b6',
            'Texto': '#2ecc71'
        }
        
        # Primer período
        tipos_a = metricas_a['tipos_contenido']
        colores_a = [colores_contenido.get(tipo, '#95a5a6') for tipo in tipos_a.keys()]
        
        fig.add_trace(
            go.Pie(
                labels=list(tipos_a.keys()), 
                values=list(tipos_a.values()),
                name=metricas_a['nombre'],
                marker_colors=colores_a,
                textinfo='label+percent+value',
                textfont=dict(size=11, family='Arial'),
                hole=0.3
            ),
            row=1, col=1
        )
        
        # Segundo período
        tipos_b = metricas_b['tipos_contenido']
        colores_b = [colores_contenido.get(tipo, '#95a5a6') for tipo in tipos_b.keys()]
        
        fig.add_trace(
            go.Pie(
                labels=list(tipos_b.keys()), 
                values=list(tipos_b.values()),
                name=metricas_b['nombre'],
                marker_colors=colores_b,
                textinfo='label+percent+value',
                textfont=dict(size=11, family='Arial'),
                hole=0.3
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            title=dict(
                text="🎯 Distribución de Tipos de Contenido",
                x=0.5,
                font=dict(size=16, family='Arial Black')
            ),
            height=400,
            paper_bgcolor='#f8f9fa',
            margin=dict(t=80, b=20, l=20, r=20)
        )
        
        return fig
    
    def _grafico_seguidores_mejorado(self):
        """Gráfico de evolución de seguidores con rango correcto."""
        if self.df_seguidores.empty:
            return go.Figure().add_annotation(text="No hay datos de seguidores disponibles")
        
        # Filtrar datos desde 2024
        df_filtered = self.df_seguidores[
            self.df_seguidores['Fecha'] >= datetime(2024, 1, 1)
        ].copy()
        
        if df_filtered.empty:
            return go.Figure().add_annotation(text="No hay datos de seguidores para 2024-2025")
        
        # Agrupar por mes
        seguidores_mensuales = df_filtered.groupby('año_mes')['Nuevos_Seguidores'].sum().reset_index()
        seguidores_mensuales['mes_str'] = seguidores_mensuales['año_mes'].astype(str)
        
        # Crear colores según período (antes/después de junio 2024)
        fecha_corte = pd.Period('2024-06')
        colores = []
        for mes in seguidores_mensuales['año_mes']:
            if mes < fecha_corte:
                colores.append('#2E86C1')  # Azul para CM 1
            else:
                colores.append('#E74C3C')  # Rojo para Ambas CMs
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=seguidores_mensuales['mes_str'],
            y=seguidores_mensuales['Nuevos_Seguidores'],
            mode='lines+markers+text',
            marker=dict(
                color=colores, 
                size=10,
                line=dict(color='white', width=2)
            ),
            line=dict(width=4),
            text=seguidores_mensuales['Nuevos_Seguidores'],
            textposition='top center',
            textfont=dict(size=11, family='Arial Black'),
            name='Nuevos Seguidores'
        ))
        
        # Añadir línea de separación
        fig.add_vline(
            x=4.5, 
            line_dash="dash", 
            line_color="black",
            line_width=2,
            annotation_text="Inicio CM 2",
            annotation_position="top"
        )
        
        fig.update_layout(
            title=dict(
                text="👥 Evolución de Nuevos Seguidores por Mes",
                x=0.5,
                font=dict(size=16, family='Arial Black')
            ),
            xaxis_title="Mes",
            yaxis_title="Nuevos Seguidores",
            plot_bgcolor='white',
            paper_bgcolor='#f8f9fa',
            height=400,
            font=dict(family="Arial", size=12),
            margin=dict(t=80, b=50, l=60, r=50)
        )
        
        # Mejorar ejes
        fig.update_xaxes(
            tickfont=dict(size=11),
            showgrid=True,
            gridcolor='#e8e8e8'
        )
        fig.update_yaxes(
            tickfont=dict(size=11),
            showgrid=True,
            gridcolor='#e8e8e8'
        )
        
        return fig
    
    def generar_reporte_html(self, analisis_resultados, figuras):
        """Generar reporte completo en HTML con ambos análisis."""
        
        # Extraer métricas de ambos análisis
        metricas1_a, metricas1_b = analisis_resultados['analisis_1']
        metricas2_a, metricas2_b = analisis_resultados['analisis_2']
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Reporte Comparativo - Community Managers Hospital</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
            <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    margin: 0;
                    padding: 20px;
                    background-color: #f5f6fa;
                }}
                .container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background: white;
                    padding: 40px;
                    border-radius: 15px;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                }}
                .header {{
                    text-align: center;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 50px;
                    margin: -40px -40px 40px -40px;
                    border-radius: 15px 15px 0 0;
                }}
                .metrics-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 20px;
                    margin: 30px 0;
                }}
                .metric-card {{
                    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                    padding: 25px;
                    border-radius: 12px;
                    border-left: 5px solid #2E86C1;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.08);
                    transition: transform 0.2s;
                }}
                .metric-card:hover {{
                    transform: translateY(-2px);
                }}
                .metric-card.period2 {{
                    border-left-color: #E74C3C;
                }}
                .metric-value {{
                    font-size: 2.2em;
                    font-weight: bold;
                    color: #2c3e50;
                    margin-bottom: 5px;
                }}
                .metric-label {{
                    color: #6c757d;
                    font-size: 0.95em;
                    font-weight: 500;
                }}
                .chart-container {{
                    margin: 40px 0;
                    padding: 25px;
                    background: white;
                    border-radius: 12px;
                    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
                }}
                .insights {{
                    background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
                    padding: 25px;
                    border-radius: 12px;
                    margin: 30px 0;
                    border-left: 5px solid #2196f3;
                }}
                .data-info {{
                    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
                    padding: 25px;
                    border-radius: 12px;
                    margin: 30px 0;
                    border-left: 5px solid #0ea5e9;
                }}
                h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
                h2 {{ 
                    color: #2c3e50; 
                    border-bottom: 3px solid #ecf0f1; 
                    padding-bottom: 10px;
                    font-size: 1.8em;
                }}
                h3 {{ color: #34495e; font-size: 1.4em; }}
                .comparison {{
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 30px;
                    margin: 30px 0;
                }}
                .analysis-section {{
                    background: linear-gradient(135deg, #fafafa 0%, #f0f0f0 100%);
                    padding: 20px;
                    border-radius: 12px;
                    margin: 20px 0;
                    border: 2px solid #e0e0e0;
                }}
                .download-btn {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 12px 24px;
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    font-size: 16px;
                    margin: 10px 5px;
                    transition: all 0.3s;
                }}
                .download-btn:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
                }}
                @media (max-width: 768px) {{
                    .comparison {{ grid-template-columns: 1fr; }}
                    .container {{ padding: 20px; margin: 10px; }}
                }}
            </style>
        </head>
        <body>
            <div class="container" id="reportContent">
                <div class="header">
                    <h1>📊 Análisis Comparativo Community Managers</h1>
                    <p style="font-size: 1.2em;">Hospital - Reporte Ejecutivo</p>
                    <p>Generado el {datetime.now().strftime('%d de %B de %Y')}</p>
                    <div style="margin-top: 20px;">
                        <button class="download-btn" onclick="downloadPDF()">📄 Descargar PDF</button>
                        <button class="download-btn" onclick="window.print()">🖨️ Imprimir</button>
                    </div>
                </div>
                
                <div class="data-info">
                    <h3>📋 Información de los Datos</h3>
                    <p><strong>Fuente:</strong> Meta Business Suite - Exportación de datos de contenido y seguidores</p>
                    <p><strong>Archivos procesados:</strong> {len(self.df_contenido)} publicaciones totales y datos diarios de seguidores</p>
                    <p><strong>Métricas analizadas:</strong> Cantidad de publicaciones, tipos de contenido, frecuencia de posts</p>
                    <p><strong>Enfoque principal:</strong> Comparación de PRODUCTIVIDAD entre períodos de gestión</p>
                </div>

                <div class="analysis-section">
                    <h2>🎯 ANÁLISIS PRINCIPAL: Misma Estacionalidad</h2>
                    <p><strong>Metodología:</strong> Comparación Feb-Mayo 2024 vs Feb-Mayo 2025 (mismo período estacional)</p>
                    
                    <div class="comparison">
                        <div class="metric-card">
                            <h3>🔵 {metricas1_a['nombre']}</h3>
                            <p><strong>Período:</strong> {metricas1_a['fecha_inicio'].strftime('%b %Y')} - {metricas1_a['fecha_fin'].strftime('%b %Y')} ({metricas1_a['meses_periodo']} meses)</p>
                            <div class="metric-value">{metricas1_a['total_posts']}</div>
                            <div class="metric-label">Publicaciones totales</div>
                            <div class="metric-value">{metricas1_a['posts_por_mes']}</div>
                            <div class="metric-label">Posts por mes</div>
                        </div>
                        
                        <div class="metric-card period2">
                            <h3>🔴 {metricas1_b['nombre']}</h3>
                            <p><strong>Período:</strong> {metricas1_b['fecha_inicio'].strftime('%b %Y')} - {metricas1_b['fecha_fin'].strftime('%b %Y')} ({metricas1_b['meses_periodo']} meses)</p>
                            <div class="metric-value">{metricas1_b['total_posts']}</div>
                            <div class="metric-label">Publicaciones totales</div>
                            <div class="metric-value">{metricas1_b['posts_por_mes']}</div>
                            <div class="metric-label">Posts por mes</div>
                        </div>
                    </div>
                </div>

                <div class="analysis-section">
                    <h2>📊 ANÁLISIS SECUNDARIO: Períodos Balanceados</h2>
                    <p><strong>Metodología:</strong> Comparación de primeros 4 meses de cada período de gestión</p>
                    
                    <div class="comparison">
                        <div class="metric-card">
                            <h3>🔵 {metricas2_a['nombre']}</h3>
                            <p><strong>Período:</strong> {metricas2_a['fecha_inicio'].strftime('%b %Y')} - {metricas2_a['fecha_fin'].strftime('%b %Y')} ({metricas2_a['meses_periodo']} meses)</p>
                            <div class="metric-value">{metricas2_a['total_posts']}</div>
                            <div class="metric-label">Publicaciones totales</div>
                            <div class="metric-value">{metricas2_a['posts_por_mes']}</div>
                            <div class="metric-label">Posts por mes</div>
                        </div>
                        
                        <div class="metric-card period2">
                            <h3>🔴 {metricas2_b['nombre']}</h3>
                            <p><strong>Período:</strong> {metricas2_b['fecha_inicio'].strftime('%b %Y')} - {metricas2_b['fecha_fin'].strftime('%b %Y')} ({metricas2_b['meses_periodo']} meses)</p>
                            <div class="metric-value">{metricas2_b['total_posts']}</div>
                            <div class="metric-label">Publicaciones totales</div>
                            <div class="metric-value">{metricas2_b['posts_por_mes']}</div>
                            <div class="metric-label">Posts por mes</div>
                        </div>
                    </div>
                </div>

                <div class="insights">
                    <h3>💡 Conclusiones Principales</h3>
                    <h4>📈 Análisis Principal (Misma Estacionalidad):</h4>
                    <ul>
                        <li><strong>Productividad:</strong> Cambio de {metricas1_a['posts_por_mes']} a {metricas1_b['posts_por_mes']} posts/mes ({((metricas1_b['posts_por_mes'] - metricas1_a['posts_por_mes']) / metricas1_a['posts_por_mes'] * 100):+.1f}%)</li>
                        <li><strong>Volumen total:</strong> De {metricas1_a['total_posts']} a {metricas1_b['total_posts']} publicaciones ({((metricas1_b['total_posts'] - metricas1_a['total_posts']) / metricas1_a['total_posts'] * 100):+.1f}%)</li>
                    </ul>
                    <h4>📊 Análisis Secundario (Períodos Balanceados):</h4>
                    <ul>
                        <li><strong>Productividad inicial:</strong> Cambio de {metricas2_a['posts_por_mes']} a {metricas2_b['posts_por_mes']} posts/mes ({((metricas2_b['posts_por_mes'] - metricas2_a['posts_por_mes']) / metricas2_a['posts_por_mes'] * 100):+.1f}%)</li>
                        <li><strong>Impacto inmediato:</strong> De {metricas2_a['total_posts']} a {metricas2_b['total_posts']} publicaciones en primeros 4 meses</li>
                    </ul>
                </div>
        """
        
        # Agregar gráficos
        for nombre, fig in figuras.items():
            html_content += f"""
                <div class="chart-container">
                    <div id="{nombre}"></div>
                </div>
            """
        
        # Script para renderizar gráficos y PDF
        html_content += """
                <script>
                    // Renderizar gráficos
        """
        
        for nombre, fig in figuras.items():
            html_content += f"""
                    Plotly.newPlot('{nombre}', {fig.to_json()});
            """
        
        html_content += """
                    
                    // Función para generar PDF
                    function downloadPDF() {
                        const { jsPDF } = window.jspdf;
                        const element = document.getElementById('reportContent');
                        
                        html2canvas(element, {
                            scale: 2,
                            useCORS: true,
                            allowTaint: true
                        }).then(canvas => {
                            const imgData = canvas.toDataURL('image/png');
                            const pdf = new jsPDF('p', 'mm', 'a4');
                            const imgWidth = 210;
                            const pageHeight = 295;
                            const imgHeight = (canvas.height * imgWidth) / canvas.width;
                            let heightLeft = imgHeight;
                            let position = 0;
                            
                            pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight);
                            heightLeft -= pageHeight;
                            
                            while (heightLeft >= 0) {
                                position = heightLeft - imgHeight;
                                pdf.addPage();
                                pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight);
                                heightLeft -= pageHeight;
                            }
                            
                            pdf.save('reporte_cm_hospital.pdf');
                        });
                    }
                </script>
            </div>
        </body>
        </html>
        """
        
        return html_content

def main():
    """Función principal para ejecutar el análisis."""
    print("🏥 Iniciando análisis de Community Managers del Hospital")
    print("=" * 60)
    
    # Verificar entorno virtual
    if 'VIRTUAL_ENV' in os.environ:
        venv_name = os.path.basename(os.environ['VIRTUAL_ENV'])
        print(f"🐍 Entorno virtual activo: {venv_name}")
    else:
        print("⚠️  No se detectó entorno virtual activo")
        print("💡 Activa el entorno virtual: source hospital_env/bin/activate")
        print("💡 O ejecuta el setup: ./setup_project.sh")
    
    # Definir estructura de directorios
    project_dir = Path("/home/lovecraft/proyectos/hospital_analytics")
    data_dir = project_dir / "data"
    output_dir = project_dir / "output"
    
    # Crear directorios si no existen
    output_dir.mkdir(exist_ok=True)
    
    print(f"📁 Directorio del proyecto: {project_dir}")
    print(f"📂 Directorio de datos: {data_dir}")
    print(f"📊 Directorio de salida: {output_dir}")
    
    # Verificar que el directorio de datos existe
    if not data_dir.exists():
        print(f"❌ Directorio de datos no encontrado: {data_dir}")
        print("💡 Crea el directorio y coloca los archivos CSV:")
        print(f"   mkdir -p {data_dir}")
        print(f"   cp /mnt/c/path/to/your/files/*.csv {data_dir}/")
        return
    
    # Inicializar analizador
    analyzer = HospitalCMAnalyzer()
    
    # Buscar archivos automáticamente en el directorio de datos
    archivos_contenido = []
    posibles_archivos = [
        "Feb-01-2024_Apr-30-2024_24910619378529589.csv",
        "May-01-2024_Jul-31-2024_751216384380231.csv", 
        "Aug-01-2024_Oct-31-2024_1850229632227326.csv",
        "Nov-01-2024_Jan-31-2025_1118965529661238.csv",
        "Feb-01-2025_Apr-30-2025_1087447270232009.csv",
        "May-01-2025_Jul-31-2025_24665469019772171.csv",
        "Aug-01-2025_Sep-05-2025_1211844287625082.csv"
    ]
    
    # Verificar qué archivos existen en data/
    for archivo in posibles_archivos:
        archivo_path = data_dir / archivo
        if archivo_path.exists():
            archivos_contenido.append(str(archivo_path))
            print(f"✅ Encontrado: {archivo}")
        else:
            print(f"⚠️  No encontrado: {archivo}")
    
    archivo_seguidores = data_dir / "Seguidores.csv"
    
    # Verificar archivo de seguidores
    if not archivo_seguidores.exists():
        print(f"⚠️  No encontrado: Seguidores.csv")
        print("📋 Archivos disponibles en data/:")
        for archivo in data_dir.glob("*.csv"):
            print(f"   - {archivo.name}")
    
    if not archivos_contenido:
        print("❌ No se encontraron archivos de contenido necesarios.")
        print(f"💡 Coloca los archivos CSV en: {data_dir}")
        print("💡 Comandos de ejemplo:")
        print(f"   cp /mnt/c/Users/lovecraft/Downloads/*.csv {data_dir}/")
        print(f"   # O ejecuta el setup: ./setup_project.sh")
        return
    
    try:
        # Cargar datos
        analyzer.cargar_archivos_contenido(archivos_contenido)
        
        if archivo_seguidores.exists():
            analyzer.cargar_archivo_seguidores(str(archivo_seguidores))
        else:
            print("⚠️  Continuando sin datos de seguidores...")
        
        # Generar análisis
        print("\n📊 Generando análisis comparativo...")
        analisis_resultados = analyzer.generar_analisis_completo()
        
        # Verificar estructura de resultados
        print("🔍 Verificando estructura de análisis...")
        if 'analisis_1' not in analisis_resultados or 'analisis_2' not in analisis_resultados:
            raise ValueError("Error en estructura de análisis")
        
        # Crear visualizaciones
        print("📈 Creando visualizaciones...")
        figuras = analyzer.crear_visualizaciones(analisis_resultados)
        
        # Generar reporte HTML
        print("📄 Generando reporte HTML...")
        html_content = analyzer.generar_reporte_html(analisis_resultados, figuras)
        
        # Guardar reporte en directorio output
        archivo_reporte = output_dir / "reporte_cm_hospital.html"
        with open(archivo_reporte, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print(f"✅ Reporte generado exitosamente: {archivo_reporte}")
        
        # Mostrar resultados de ambos análisis
        metricas1_a, metricas1_b = analisis_resultados['analisis_1']
        metricas2_a, metricas2_b = analisis_resultados['analisis_2']
        
        print("\n📋 RESUMEN DE RESULTADOS:")
        print("=" * 60)
        print("🎯 ANÁLISIS PRINCIPAL (Misma Estacionalidad):")
        print(f"   {metricas1_a['nombre']}: {metricas1_a['total_posts']} posts ({metricas1_a['posts_por_mes']} posts/mes)")
        print(f"   {metricas1_b['nombre']}: {metricas1_b['total_posts']} posts ({metricas1_b['posts_por_mes']} posts/mes)")
        
        cambio_principal = ((metricas1_b['posts_por_mes'] - metricas1_a['posts_por_mes']) / metricas1_a['posts_por_mes'] * 100)
        print(f"   Cambio en productividad: {cambio_principal:+.1f}%")
        
        print("\n📊 ANÁLISIS SECUNDARIO (Períodos Balanceados):")
        print(f"   {metricas2_a['nombre']}: {metricas2_a['total_posts']} posts ({metricas2_a['posts_por_mes']} posts/mes)")
        print(f"   {metricas2_b['nombre']}: {metricas2_b['total_posts']} posts ({metricas2_b['posts_por_mes']} posts/mes)")
        
        cambio_secundario = ((metricas2_b['posts_por_mes'] - metricas2_a['posts_por_mes']) / metricas2_a['posts_por_mes'] * 100)
        print(f"   Cambio en productividad: {cambio_secundario:+.1f}%")
        
        print(f"\n🌐 Para abrir el reporte:")
        print(f"   - Desde WSL: explorer.exe {archivo_reporte}")
        print(f"   - O desde VSCode: code {archivo_reporte}")
        print(f"   - O copia a Desktop: cp {archivo_reporte} /mnt/c/Users/lovecraft/Desktop/")
        
    except Exception as e:
        print(f"❌ Error durante el análisis: {e}")
        print("🔧 Posibles soluciones:")
        print(f"   - Verifica que los archivos CSV estén en: {data_dir}")
        print("   - Ejecuta el setup: ./setup_project.sh")
        print("   - Verifica permisos: ls -la data/*.csv")
        print("   - Copia archivos manualmente: cp /mnt/c/Users/lovecraft/Downloads/*.csv data/")
        print("\n🐛 Información técnica del error:")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()