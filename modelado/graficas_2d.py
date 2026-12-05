import numpy as np
import plotly.graph_objects as go

from utilidades.expresiones import crear_funcion


def graficar_funcion(
    expresion,
    a=-5,
    b=5,
    raiz=None,
    titulo="Representación gráfica"
):

    expresion_simbolica, funcion = crear_funcion(expresion)

    # Generar valores del eje X
    valores_x = np.linspace(a, b, 600)

    # Evaluar la función
    with np.errstate(all="ignore"):

        valores_y = np.asarray(
            funcion(valores_x),
            dtype=float
        )

    # Manejar funciones constantes
    if valores_y.ndim == 0:

        valores_y = np.full_like(
            valores_x,
            float(valores_y)
        )

    # Evitar valores infinitos
    valores_y = np.where(
        np.isfinite(valores_y),
        valores_y,
        np.nan
    )

    figura = go.Figure()

    # Dibujar la función
    figura.add_trace(
        go.Scatter(
            x=valores_x,
            y=valores_y,
            mode="lines",
            name=f"f(x) = {expresion_simbolica}",
            line=dict(
                color="#818CF8",
                width=3
            ),
            connectgaps=False
        )
    )

    # Eje horizontal
    figura.add_hline(
        y=0,
        line_color="#94A3B8",
        line_dash="dash"
    )

    # Eje vertical
    figura.add_vline(
        x=0,
        line_color="#94A3B8",
        line_dash="dash"
    )

    # Mostrar la raíz cuando corresponda
    if raiz is not None:

        figura.add_trace(
            go.Scatter(
                x=[raiz],
                y=[float(funcion(raiz))],
                mode="markers",
                name="Raíz aproximada",
                marker=dict(
                    color="#22C55E",
                    size=12
                )
            )
        )

        figura.add_vline(
            x=raiz,
            line_color="#22C55E",
            line_dash="dot"
        )

    # Configuración visual
    figura.update_layout(
        title=titulo,
        xaxis_title="x",
        yaxis_title="f(x)",
        template="plotly_dark",
        paper_bgcolor="#0F172A",
        plot_bgcolor="#0F172A",
        hovermode="closest",
        height=450,
        font=dict(
            color="#F1F5F9"
        ),
        legend=dict(
            orientation="h"
        )
    )

    figura.update_xaxes(
        gridcolor="#334155"
    )

    figura.update_yaxes(
        gridcolor="#334155"
    )

    return figura


def graficar_biseccion(
    expresion,
    resultado,
    mostrar_raiz=True
):

    a = resultado["a_inicial"]
    b = resultado["b_inicial"]

    margen = (b - a) * 0.15

    raiz = None

    if mostrar_raiz and resultado["convergencia"]:

        raiz = resultado["raiz"]

    figura = graficar_funcion(
        expresion,
        a - margen,
        b + margen,
        raiz,
        "Método de bisección"
    )

    # Marcar intervalo inicial
    figura.add_vrect(
        x0=a,
        x1=b,
        fillcolor="#818CF8",
        opacity=0.12,
        line_width=0,
        annotation_text="Intervalo inicial",
        annotation_position="top left"
    )

    return figura