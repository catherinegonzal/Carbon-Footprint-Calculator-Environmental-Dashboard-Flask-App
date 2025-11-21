import pandas as pd
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import io, base64
import plotly.express as px
import pycountry  # importante para convertir ISO-2 a ISO-3

#grafica1
def generar_grafica_co2():
    # Leer los datos
    df = pd.read_csv("datasets/emisiones.csv")
    df = df.rename(columns={
        "Variable observation date": "year",
        "Variable observation value": "value"
    })
    df["year"] = df["year"].astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    # Crear la figura
    plt.figure(figsize=(10, 5))
    plt.plot(df["year"], df["value"], color="royalblue", marker="o", linewidth=2, markersize=4)
    plt.fill_between(df["year"], df["value"], color="lightblue", alpha=0.4)
    plt.title("Tendencia de emisiones de CO₂ (2000–2023)", fontsize=16)
    plt.xlabel("Año")
    plt.ylabel("Toneladas de CO₂ por persona")
    plt.grid(True, linestyle="--", alpha=0.6)

    # Convertir a imagen base64
    buffer = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    imagen_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()
    return imagen_base64

#grafica3
def generar_grafica_electricidad():
    df = pd.read_csv("datasets/electricidad.csv")
    df = df.rename(columns={
        "Variable observation date": "year",
        "Variable observation value": "value"
    })
    df["year"] = df["year"].astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    plt.figure(figsize=(10, 5))
    plt.plot(df["year"], df["value"], color='orange', linewidth=2.5)
    plt.fill_between(df["year"], df["value"], color='orange', alpha=0.2)
    plt.title("Consumo de Electricidad per cápita (kWh)", fontsize=16)
    plt.xlabel("Año", fontsize=12)
    plt.ylabel("kWh per cápita", fontsize=12)
    plt.grid(True, linestyle="--", alpha=0.6)

    # Guardar en memoria y convertir a base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    grafica_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()
    return grafica_base64

def obtener_datos():
    # Lee el CSV de emisiones
    df = pd.read_csv("datasets/emisiones.csv")

    # Filtra solo las columnas necesarias
    df = df[["Variable observation date", "Variable observation value"]]

    # Renombrar columnas
    df = df.rename(columns={
        "Variable observation date": "year",
        "Variable observation value": "value"
    })

    # Convertir tipos
    df["year"] = df["year"].astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    # Devolver como lista de diccionarios
    return df.to_dict(orient="records")


def obtener_mapa():
    # Leer CSV de países y emisiones
    df = pd.read_csv("datasets/paises.csv")

    # Renombrar columnas para más comodidad
    df = df.rename(columns={
        "Entity properties isoCode": "iso2",
        "Entity properties name": "pais",
        "Variable observation value": "emisiones",
        "Variable observation date": "anio"
    })

    # Convertir ISO-2 a ISO-3
    def iso2_to_iso3(code):
        try:
            return pycountry.countries.get(alpha_2=code).alpha_3
        except:
            return None

    df["iso3"] = df["iso2"].apply(iso2_to_iso3)

    # Convertir emisiones a numérico y eliminar filas sin ISO-3 o sin valor
    df["emisiones"] = pd.to_numeric(df["emisiones"], errors="coerce")
    df = df.dropna(subset=["iso3", "emisiones", "pais"])

    # Crear choropleth usando nombres de país (Plotly reconoce mejor)
    fig = px.choropleth(
        df,
        locations="pais",            # columna con nombres completos
        color="emisiones",
        hover_name="pais",
        color_continuous_scale="Reds",
        title="Emisiones de CO₂ per cápita (2023)",
        locationmode='country names',  # importante: nombres completos
        range_color=[0, 20]   # <- Esto ajusta el rango de la barra de colores
    )

    # Devolver HTML
    return fig.to_html(full_html=True)


def obtener_datos2():
    # Lee el CSV de electricidad
    df = pd.read_csv("datasets/electricidad.csv")

    # Filtra solo las columnas necesarias
    df = df[["Variable observation date", "Variable observation value"]]

    # Renombrar columnas
    df = df.rename(columns={
        "Variable observation date": "year",
        "Variable observation value": "value"
    })

    # Convertir tipos
    df["year"] = df["year"].astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    # Devolver como lista de diccionarios
    return df.to_dict(orient="records")




