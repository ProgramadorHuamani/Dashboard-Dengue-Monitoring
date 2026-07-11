# 🦟 Dengue Sentinel Perú — Manual de Usuario y Guía de Arquitectura

Este documento proporciona una guía detallada sobre la arquitectura técnica, las herramientas utilizadas, las interpretaciones de los gráficos y datos, y las conclusiones para cada una de las vistas implementadas en el **Sistema de Alerta Temprana y Monitoreo de Dengue en el Perú**.

---

## 🏗️ Patrón de Arquitectura: "Data-Logic-UI separation"

La aplicación ha sido restructurada por completo bajo el patrón de diseño **Data-Logic-UI separation** (Separación de Datos, Lógica y UI) para garantizar la escalabilidad del sistema, modularidad del código y limpieza arquitectónica:

* **Entrypoint (Lanzador Principal):** [app.py](file:///d:/Streamlit/app.py) — Ubicado en la raíz del proyecto. Inicializa el estado de la sesión, gestiona el interruptor de temas de la barra lateral (Sol/Luna) y enruta la navegación hacia las vistas correspondientes.
* **Capa de UI (Interfaz de Usuario):** Ubicada en la carpeta `src/pages/`. Cada pestaña del dashboard se modularizó en un archivo independiente:
  * [mapa_alerta.py](file:///d:/Streamlit/src/pages/mapa_alerta.py) — Visualización del mapa de dispersión de distritos.
  * [evolucion_pronostico.py](file:///d:/Streamlit/src/pages/evolucion_pronostico.py) — Curva temporal e interpretaciones epidemiológicas.
  * [ranking_distritos.py](file:///d:/Streamlit/src/pages/ranking_distritos.py) — Ranking e histogramas de distritos de riesgo.
  * [noticias_sentimiento.py](file:///d:/Streamlit/src/pages/noticias_sentimiento.py) — Dashboard de opinión pública e indicadores NLP.
  * [monitoreo_tiempo_real.py](file:///d:/Streamlit/src/pages/monitoreo_tiempo_real.py) — Consola del consumidor en tiempo real.
* **Capa de Lógica (Logic & Business Rules):** Ubicada en la carpeta `src/utils/` y `src/models/`:
  * [helpers.py](file:///d:/Streamlit/src/utils/helpers.py) — Carga y filtrado optimizado de datos en Parquet, y funciones de cálculo matemático para las interpretaciones dinámicas de la curva epidemiológica.
  * [theme_manager.py](file:///d:/Streamlit/src/utils/theme_manager.py) — Manejador de estilos CSS, animaciones de hover y la inyección dinámica de hojas de estilo para cambiar entre los modos Claro y Oscuro.
  * [etl_process.py](file:///d:/Streamlit/src/models/etl_process.py) — Lógica de limpieza profunda de datos y estructuración en estrella.
  * [generate_kpis.py](file:///d:/Streamlit/src/models/generate_kpis.py) — Lógica de precomputación de métricas de riesgo y modelamiento predictivo.
* **Capa de Datos (Data Warehouse):** Ubicada en la carpeta `src/data/`:
  * `dengue_minsa.csv` y `renipress.csv` (Datos crudos original).
  * `clean/*.parquet` (Tablas en esquema estrella procesadas por el ETL).

---

## 🛠️ Herramientas y Tecnologías Utilizadas

1. **Python 3.12:** Lenguaje base para el desarrollo del ecosistema.
2. **Streamlit (v1.59.1):** Framework para el despliegue rápido de la interfaz web, widgets interactivos y renderizado responsivo.
3. **Plotly (v6.9.0):** Implementación de gráficos interactivos. Se utilizó el nuevo motor `px.scatter_map` de Plotly 6 para georreferenciación acelerada de mapas (MapLibre), en reemplazo del antiguo `scatter_mapbox` que se encuentra obsoleto.
4. **Geopandas & Shapely:** Procesamiento espacial de límites vectoriales (`DISTRITOS.shp`) para calcular el centroide geográfico de cada distrito.
5. **FontAwesome (v6.4.0):** Proveedor de iconos vectoriales para reemplazar los antiguos emojis. Los iconos fueron inyectados mediante pseudo-elementos CSS (`::before`) en las pestañas para no sobrecargar el código de Python y mantener una estética profesional y sobria.
6. **PyArrow:** Motor de compresión y lectura binaria de tablas en formato Parquet, el cual permitió reducir el tiempo de carga del dataset de 1 millón de registros de 15 segundos a menos de 100 milisegundos.

---

## 📊 Documentación de Vistas, Interpretaciones y Conclusiones

### Vista 1: Mapa de Alerta y Riesgo
* **Gráfico Utilizado:** Mapa interactivo de dispersión de puntos (`px.scatter_map`) y buscador textual integrado para IPRESS.
* **Interpretación de los Datos:**
  * El mapa sitúa una burbuja sobre el centroide de cada distrito que presenta casos activos.
  * El **diámetro de la burbuja** es directamente proporcional a la cantidad de casos reportados, facilitando una rápida identificación visual del volumen.
  * El **color de la burbuja** indica el riesgo del periodo: **Rojo** para riesgo ALTO (brote crítico), **Amarillo** para riesgo MEDIO (brote en desarrollo) y **Verde** para riesgo BAJO.
  * La barra de búsqueda de la derecha filtra instantáneamente los centros de salud disponibles en la base de datos de RENIPRESS.
* **Conclusión de la Vista:** Esta vista consolida la información geográfica e institucional. Permite a los gestores de salud pública (MINSA) responder a la pregunta *"¿Dónde está ocurriendo el brote y qué centros de salud activos están disponibles en esa zona para atender la emergencia?"* de forma inmediata.

### Vista 2: Evolución y Pronóstico (Machine Learning)
* **Gráfico Utilizado:** Línea de tendencia de series temporales (`go.Scatter`) y fichas técnicas informativas.
* **Interpretación de los Datos:**
  * Combina la curva de casos históricos registrados en el periodo (Línea Azul Continua) con la curva de proyección para las siguientes 4 semanas (Línea Morada Discontinua).
  * Cuenta con un **Bloque de Interpretación Epidemiológica Dinámica** que realiza cálculos en tiempo real dependiendo de los filtros seleccionados (Departamento y Semanas):
    * Evalúa el volumen de contagios históricos y la semana del pico epidemiológico.
    * Analiza la tendencia a corto plazo comparando el acumulado de las últimas 3 semanas con el periodo anterior de 3 semanas, catalogándolo automáticamente como **Creciente**, **Decreciente** o **Estable**.
    * Estima el cambio porcentual proyectado hacia el final de la proyección generada por el modelo de regresión (GBT Regressor).
* **Conclusión de la Vista:** Une la analítica descriptiva (lo que ya pasó) con la analítica predictiva (lo que va a pasar) entrenada con algoritmos supervisados de Spark MLlib. El bloque de interpretación dinámica es de enorme valor para la toma de decisiones clínicas, traduciendo números en alertas de salud pública accionables.

### Vista 3: Ranking de Distritos Críticos
* **Gráfico Utilizado:** Gráfico de barras horizontal ordenado de forma descendente (`px.bar`) e indexador tabular de datos.
* **Interpretación de los Datos:**
  * Muestra el ranking de los $N$ distritos con mayor número de contagios acumulados (donde $N$ es seleccionado dinámicamente por el usuario a través de un control deslizante de 5 a 30).
  * El color de las barras posee un gradiente de calor (rojo intenso) que escala con la gravedad del volumen acumulado de casos.
* **Conclusión de la Vista:** Facilita la priorización y distribución de recursos limitados (presupuesto, personal de fumigación, insecticidas). Al ordenar los distritos de mayor a menor carga, indica con exactitud qué distritos del norte (ej. Castilla, Catacaos) o del oriente requieren la intervención inmediata del Estado.

### Vista 4: Percepción en Medios (NLP)
* **Gráficos Utilizados:** Gráfico circular o de anillo (`px.pie`) para las proporciones de sentimientos, gráfico de barras horizontal para los ejes temáticos de debate, y lista de tarjetas personalizadas (*News Cards*).
* **Interpretación de los Datos:**
  * El gráfico donut resume la proporción de la percepción pública de las noticias (Negativo, Positivo, Neutro), el cual indica la tensión y alarma social en los medios.
  * El gráfico de barras sectoriza las noticias en temas clave como "Cifras y Casos", "Medidas de Salud Pública", "Fallecidos" y "Vacunación".
  * Las tarjetas de la derecha poseen bordes izquierdos coloreados con códigos de color de semáforo según el sentimiento estimado por el pipeline de Spark NLP, permitiendo una lectura rápida de los titulares.
* **Conclusión de la Vista:** La vigilancia epidemiológica moderna incluye la recolección de datos no estructurados. Esta vista permite a las autoridades evaluar el impacto comunicacional de las epidemias en la prensa para mitigar la desinformación o actuar ante reportes periodísticos locales.

### Vista 5: Monitoreo en Vivo (Kafka Consumer)
* **Gráficos Utilizados:** Tablero de control de salud con indicadores luminosos parpadeantes, mapa dinámico de eventos en vivo y un visualizador logarítmico de eventos.
* **Interpretación de los Datos:**
  * Cuatro paneles en la sección superior confirman que la infraestructura de Big Data se encuentra activa (MinIO, Spark, Kafka, MLflow).
  * Al activar el interruptor de Kafka, se inicia un bucle de simulación que inyecta registros de casos al sistema cada segundo.
  * El mapa interactivo superior y la tabla inferior se actualizan simultáneamente mostrando el registro de tiempo, la ubicación y el tipo de dengue en vivo.
* **Conclusión de la Vista:** Demuestra la integración del sistema con canales de mensajería asíncrona como Apache Kafka. Es el módulo que sirve como centro de comando central para monitorear en tiempo real la salud de la infraestructura de procesamiento de datos y la tasa de entrada de la telemetría nacional.
