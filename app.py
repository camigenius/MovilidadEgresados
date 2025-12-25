import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# ----------------------------------------
# Configuración general de la app
# ----------------------------------------
st.set_page_config(
    page_title="Caracterización de Egresados",
    page_icon=":chart_with_upwards_trend:",
    layout="wide"
)

col_titulo,col_logo = st.columns([9,1])

with col_titulo:
    st.title("Caracterización Grupo de Valor Egresados")
    st.header("Encuesta de Egresados 2025 - Movilidad")
with col_logo:
    st.image("LogoSENA-Blanco.png", width=150)

cols = st.columns([3, 1])

# ----------------------------------------
# Carga de datos
# ----------------------------------------
@st.cache_data
def cargar_datos():
    return pd.read_excel(
        "procesamiento_movilidad_egresados.xlsx",
        sheet_name="Movilidad Nacional"
    )

df = cargar_datos()

regionales_disponibles = (
    df["Regional Proceso Formativo"].unique()
)

st.html("""<p>Un <b style='font-size: 18px;'>Diagrama de Sankey</b> 
       es una representación gráfica de flujos donde el ancho de las líneas es proporcional 
       a la cantidad o magnitud del recurso transferido (energía, dinero, personas o materiales) 
       entre diferentes nodos de un sistema.Para el caso en específico se adapta para evaluar la
       movilidad de los Egresados tomando como referencia la regional donde terminaron su formación
       y el departamento de residencia en el momento de responder la encuesta.</p>""")


top_left_cell = cols[0].container(
    border=True, height="stretch", vertical_alignment="center"
)
with top_left_cell:

    regionales_seleccionadas = st.multiselect(
        label="Seleccione una o varias regionales de origen",
        options=regionales_disponibles,
        default= ["○ Bogotá"],
        placeholder="Seleccione una o varias regional(es)"
    )
    


st.divider()


if regionales_seleccionadas:
    df_filtrado = df[
        df["Regional Proceso Formativo"].isin(regionales_seleccionadas)
    ]
else:
    df_filtrado = df.copy()
    
    

top_right_cell = cols[1].container(
    border=True,height="stretch" , vertical_alignment= "center"
)    

with top_right_cell :
    
    texto = """Coordinación Nacional de Relacionamiento con la ciudadía - 
            Caracterización de Grupos de Valor y de Interés"""    
    st.markdown(f":gray[{texto}]",text_alignment="center")
    
    
col1, col2, col3 ,col4 = st.columns(4)

with col1:
    st.badge("Total de egresados movilizados", icon=":material/leaderboard:", color="violet")
    # Texto en violeta para combinar
    st.header(f":violet[{df_filtrado['Conteo de Movilidad'].sum()}]")

with col2:
    st.badge("Regionales analizadas", icon=":material/done_all:", color="green")
    # Texto en verde para combinar
    st.header(f":green[{df_filtrado['Regional Proceso Formativo'].nunique()}]")

with col3:
    st.badge("Departamentos destino", icon=":material/star:", color="orange")
    # Texto en naranja para combinar
    st.header(f":orange[{df_filtrado['Departamento Residencia Actual'].nunique()}]")
    
with col4:
    st.badge("Exterior", icon=":material/flight_takeoff:", color="red")
    df_exteriror = df_filtrado[df_filtrado["Departamento Residencia Actual"]== "Exterior"]
    movilidad_exterior = df_exteriror["Conteo de Movilidad"].sum()
    st.header(f":red[{movilidad_exterior}]")
    
        

# ----------------------------------------
# Preparación de nodos y enlaces
# ----------------------------------------
nodos = pd.concat([
    df_filtrado["Regional Proceso Formativo"],
    df_filtrado["Departamento Residencia Actual"]
]).unique()

nodo_id = {nodo: i for i, nodo in enumerate(nodos)}

df_filtrado["source"] = df["Regional Proceso Formativo"].map(nodo_id)
df_filtrado["target"] = df["Departamento Residencia Actual"].map(nodo_id)

movilidad_destino = (
    df_filtrado.groupby("Departamento Residencia Actual")["Conteo de Movilidad"]
    .sum()
)

labels_nodos = []

for nodo in nodos:
    if nodo in movilidad_destino.index:
        labels_nodos.append(
            f"{nodo}<br><b>{movilidad_destino[nodo]} </b>"
        )
    else:
        labels_nodos.append(nodo)


# ----------------------------------------
# Construcción del Sankey
# ----------------------------------------
fig = go.Figure(
    go.Sankey(
        arrangement="snap",
        node=dict(
            pad=20,
            thickness=18,
            label=labels_nodos
        ),
        link=dict(
            source=df_filtrado["source"],
            target=df_filtrado["target"],
            value=df_filtrado["Conteo de Movilidad"]
        )
    )
)

fig.update_layout(
    font=dict(size=10, color="black"),
    height=900,
    margin=dict(l=20, r=20, t=40, b=20)
)


# ----------------------------------------
# Render en Streamlit
# ----------------------------------------
st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------
# Tabla de apoyo (opcional pero recomendable)
# ----------------------------------------
with st.expander("Ver datos base - puedes descargarlos 👉🏽"):
    st.dataframe(df)
