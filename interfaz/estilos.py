import streamlit as st


def aplicar_estilos():
    st.markdown(
        """
        <style>

        /* Contenedor principal */
        .block-container {
            max-width: 1200px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        /* Menú lateral */
        [data-testid="stSidebar"] {
            background-color: #111827;
            border-right: 1px solid #334155;
        }

        /* Logo de la aplicación */
        .numlab-logo {
            font-size: 32px;
            font-weight: 800;
            color: #818CF8;
            letter-spacing: -1px;
        }

        .numlab-subtitulo {
            font-size: 13px;
            color: #94A3B8;
            margin-bottom: 20px;
        }

        /* Pantalla de bienvenida */
        .hero {
            text-align: center;
            padding: 35px 15px;
        }

        .hero-titulo {
            font-size: 42px;
            font-weight: 800;
            color: #F1F5F9;
            margin-bottom: 10px;
        }

        .hero-descripcion {
            font-size: 17px;
            color: #94A3B8;
            line-height: 1.7;
        }

        /* Tarjetas principales */
        .tarjeta {
            background-color: #1E293B;
            border: 1px solid #334155;
            border-radius: 15px;
            padding: 22px;
            min-height: 175px;
            margin-bottom: 10px;
            transition: 0.2s;
        }

        .tarjeta:hover {
            border-color: #818CF8;
            transform: translateY(-3px);
        }

        .tarjeta-icono {
            font-size: 32px;
            margin-bottom: 10px;
        }

        .tarjeta-titulo {
            font-size: 19px;
            font-weight: 700;
            color: #F1F5F9;
            margin-bottom: 8px;
        }

        .tarjeta-descripcion {
            font-size: 14px;
            color: #94A3B8;
            line-height: 1.6;
        }

        /* Botones */
        div.stButton > button {
            border-radius: 10px;
            min-height: 43px;
            font-weight: 500;
            transition: 0.2s;
        }

        div.stButton > button:hover {
            border-color: #818CF8;
            color: #A5B4FC;
        }

        :focus-visible {
            outline: 3px solid #FACC15 !important;
            outline-offset: 2px !important;
        }

        @media (max-width: 700px) {
            .block-container { padding: 1rem 0.8rem; }
            .hero-titulo { font-size: 32px; }
            [data-testid="stSidebar"] { min-width: 15rem; }
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after { animation-duration: .01ms !important; transition-duration: .01ms !important; }
        }

        /* Pie de página */
        .numlab-footer {
            text-align: center;
            color: #64748B;
            font-size: 12px;
            padding: 25px 0;
        }

        </style>
        """,
        unsafe_allow_html=True
    )
