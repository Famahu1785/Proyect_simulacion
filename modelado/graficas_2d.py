import numpy as np
import plotly.graph_objects as go
import sympy as sp

from utilidades.expresiones import crear_funcion, x


def graficar_funcion(
    expresion,
    a=-5,
    b=5,
    raiz=None,
    titulo="Representación gráfica"
):

    if not np.isfinite([a, b]).all() or a >= b or max(abs(a), abs(b)) > 1_000_000:
        raise ValueError("El intervalo debe ser finito, creciente y estar entre −1 000 000 y 1 000 000.")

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

    # Leave a visible gap at singularities and excluded domain points so a
    # sampled line does not connect opposite sides of a discontinuity.
    try:
        intervalo=sp.Interval(float(a),float(b))
        dominio=sp.calculus.util.continuous_domain(expresion_simbolica,x,intervalo)
        excluidos=intervalo-dominio
        if isinstance(excluidos,sp.FiniteSet):
            puntos=list(excluidos)
        elif isinstance(excluidos,sp.Union):
            puntos=[p for parte in excluidos.args if isinstance(parte,sp.FiniteSet) for p in parte]
        else:
            puntos=[]
        paso=(b-a)/(len(valores_x)-1)
        for punto in puntos:
            indice=int(round((float(punto)-a)/paso))
            if 0<=indice<len(valores_y):
                valores_y[indice]=np.nan
    except (NotImplementedError,TypeError,ValueError,OverflowError):
        pass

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


def graficar_funciones(expresiones,a=-5,b=5,titulo="Funciones 2D"):
    """Plot several compatible expressions on one shared Cartesian plane."""
    expresiones=[str(e).strip() for e in expresiones if str(e).strip()]
    if not expresiones:
        raise ValueError("Ingresa al menos una función, una por línea.")
    if len(expresiones)>8:
        raise ValueError("Puedes representar hasta ocho funciones a la vez.")
    figura=go.Figure()
    for i,expresion in enumerate(expresiones,1):
        subfig=graficar_funcion(expresion,a,b)
        trace=subfig.data[0]
        trace.name=f"f{i}(x) = {trace.name.split('=',1)[-1].strip()}"
        figura.add_trace(trace)
    figura.add_hline(y=0,line_color="#94A3B8",line_dash="dash")
    figura.add_vline(x=0,line_color="#94A3B8",line_dash="dash")
    figura.update_layout(title=titulo,xaxis_title="x",yaxis_title="f(x)",template="plotly_dark",
        paper_bgcolor="#0F172A",plot_bgcolor="#0F172A",hovermode="closest",height=500,
        font={"color":"#F1F5F9"},legend={"orientation":"h"})
    figura.update_xaxes(gridcolor="#334155")
    figura.update_yaxes(gridcolor="#334155")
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


def graficar_biseccion_interactiva(expresion,resultado):
    """Function plot with a slider that reveals each stored bisection bracket."""
    tabla=resultado.get("tabla") or []
    if not tabla:
        return graficar_biseccion(expresion,resultado)
    a0,b0=resultado["a_inicial"],resultado["b_inicial"]
    margen=max((b0-a0)*0.12,1e-8)
    figura=graficar_funcion(expresion,a0-margen,b0+margen,titulo="Bisección: función e iteración seleccionada")
    figura.add_vrect(x0=a0,x1=b0,fillcolor="#818CF8",opacity=0.08,line_width=0,annotation_text="Intervalo inicial")
    primera=tabla[0]
    figura.add_trace(go.Scatter(x=[primera["p"]],y=[primera["f(p)"]],mode="markers",name="Punto medio",marker={"color":"#22C55E","size":11},hovertemplate="p=%{x:.8g}<br>f(p)=%{y:.5g}<extra></extra>"))
    figura.add_trace(go.Scatter(x=[primera["a"],primera["b"]],y=[primera["f(a)"],primera["f(b)"]],mode="markers",name="Extremos actuales",marker={"color":"#F59E0B","size":9,"symbol":"diamond"},hovertemplate="x=%{x:.8g}<br>f(x)=%{y:.5g}<extra></extra>"))
    frames=[]
    for row in tabla:
        frames.append(go.Frame(name=str(row["n"]),data=[
            go.Scatter(x=[row["p"]],y=[row["f(p)"]]),
            go.Scatter(x=[row["a"],row["b"]],y=[row["f(a)"],row["f(b)"]])
        ],traces=[1,2],layout=go.Layout(title=f"Bisección · Iteración {row['n']} · intervalo [{row['a']:.6g}, {row['b']:.6g}]")))
    figura.frames=frames
    figura.update_layout(title=f"Bisección · Iteración {primera['n']} · intervalo [{primera['a']:.6g}, {primera['b']:.6g}]",sliders=[{
        "active":0,"currentvalue":{"prefix":"Iteración: "},"steps":[
            {"label":str(row["n"]),"method":"animate","args":[[str(row["n"])],{"mode":"immediate","frame":{"duration":0,"redraw":True},"transition":{"duration":0}}]}
            for row in tabla
        ]
    }],updatemenus=[{"type":"buttons","showactive":False,"buttons":[
        {"label":"Reproducir","method":"animate","args":[None,{"frame":{"duration":300,"redraw":True},"fromcurrent":True}]},
        {"label":"Pausar","method":"animate","args":[[None],{"mode":"immediate","frame":{"duration":0,"redraw":False}}]}
    ]}])
    return figura
