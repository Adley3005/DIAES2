# Dashboard de Ventas de Vehículos — Streamlit + Docker

**Curso:** Diseño e Implementación en Ambientes Emergentes — USIL
**Actividad:** Semana 02 — Introducción a Docker y Uso de Contenedores

## 1. Descripción

Dashboard interactivo construido con **Streamlit** sobre el dataset real
**Car Sales** (`car_data.csv`, 23,906 transacciones de venta de vehículos:
marca, modelo, precio, transmisión, color, región del concesionario, e
ingreso anual del cliente).

Incluye:
- 5 KPIs ejecutivos (unidades, ingresos, ticket promedio, ingreso anual
  promedio del cliente, concesionarios activos).
- Filtros interactivos por fecha, marca, tipo de vehículo (body style),
  región, transmisión y género del cliente.
- 5 pestañas de análisis: Tendencias, Ranking, Regiones y concesionarios,
  Exploración, y un módulo de **Machine Learning** (regresión lineal) que
  estima el precio de venta de un vehículo según sus características, con
  simulador en vivo.
- Descarga de los datos filtrados en CSV.

## 2. Estructura del proyecto

```
proyecto_docker/
├── app.py                  # Aplicación Streamlit
├── data/
│   └── car_data.csv         # Dataset utilizado (Car Sales)
├── requirements.txt         # Dependencias
├── Dockerfile
├── .dockerignore
└── README.md
```

## 3. Ejecutar en local (sin Docker) — con Anaconda / Spyder

Streamlit **no se ejecuta con el botón "Run" de Spyder**: necesita levantar
un servidor web, así que se corre desde una terminal (Anaconda Prompt o la
pestaña "Terminal" de Spyder).

```bash
cd ruta/a/proyecto_docker
pip install -r requirements.txt
streamlit run app.py
```

Abre `http://localhost:8501`. Para detenerlo: `Ctrl+C` en la terminal.

### Si `pip install` falla con scikit-learn ("metadata-generation-failed")

Ese error es típico en Anaconda cuando `pip` intenta compilar scikit-learn
desde el código fuente porque no encuentra una rueda (`wheel`) precompilada
compatible con tu versión de Python. Soluciones, en orden de preferencia:

**Opción A (recomendada en Anaconda): instalar con conda en vez de pip**
```bash
conda install -c conda-forge scikit-learn pandas numpy plotly streamlit -y
```

**Opción B: actualizar pip/setuptools/wheel y reintentar**
```bash
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

**Opción C: crear un entorno nuevo limpio (evita conflictos con paquetes viejos de Anaconda)**
```bash
conda create -n dashboard-autos python=3.11 -y
conda activate dashboard-autos
pip install -r requirements.txt
```

## 4. Construir y ejecutar con Docker (local)

```bash
docker build -t dashboard-ventas-autos .
docker run -d -p 8501:8501 --name dashboard-ventas-autos dashboard-ventas-autos
```

Abre `http://localhost:8501`. Para detenerlo:

```bash
docker stop dashboard-ventas-autos && docker rm dashboard-ventas-autos
```

## 5. Desplegar en Killercoda

Killercoda entrega un entorno con Docker ya instalado y expone los puertos
del contenedor mediante pestañas de tráfico ("Traffic/Port"). Pasos:

1. **Iniciar el escenario:** en https://killercoda.com/, elige un escenario
   con Docker (por ejemplo *"Docker Playground"* dentro de *Killercoda Playgrounds*
   o el curso *"Docker"*) y espera a que la terminal esté lista.

2. **Subir el proyecto al entorno.** Hay dos formas:
   - **Opción A (recomendada, con Git):** sube esta carpeta a un repositorio
     de GitHub y en la terminal de Killercoda ejecuta:
     ```bash
     git clone https://github.com/<tu-usuario>/<tu-repo>.git
     cd <tu-repo>
     ```
   - **Opción B (manual):** usa el editor de archivos que trae la terminal
     de Killercoda para crear cada archivo (`app.py`, `Dockerfile`,
     `requirements.txt`, `data/car_data.csv`) con el mismo contenido de
     este proyecto.

3. **Construir la imagen Docker:**
   ```bash
   docker build -t dashboard-ventas-autos .
   ```

4. **Ejecutar el contenedor:**
   ```bash
   docker run -d -p 8501:8501 --name dashboard-ventas-autos dashboard-ventas-autos
   ```

5. **Verificar que el contenedor está corriendo:**
   ```bash
   docker ps
   docker logs dashboard-ventas-autos
   ```

6. **Ver el dashboard.** En la interfaz de Killercoda, ve a la pestaña
   **"Traffic" / "Ports"** (parte superior de la terminal) e introduce el
   puerto **8501**. Killercoda generará una URL pública temporal para
   visualizar la app — esa es tu **evidencia de despliegue funcionando**.

7. **Evidencia para el entregable:** toma capturas de pantalla de:
   - `docker build` y `docker ps` exitosos en la terminal.
   - El dashboard abierto desde la URL de Killercoda, mostrando algún
     filtro/gráfico interactivo en uso.

## 6. Entregables cubiertos

| Entregable solicitado         | Archivo                     |
|--------------------------------|------------------------------|
| Código de Streamlit           | `app.py`                     |
| Dataset utilizado             | `data/car_data.csv`          |
| Dockerfile                    | `Dockerfile`                 |
| Archivo de dependencias       | `requirements.txt`           |
| Evidencia del dashboard en Killercoda | Capturas (paso 7, tomarlas tras el despliegue) |
