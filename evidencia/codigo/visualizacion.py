
"""OE2 - Actividad 3. Figuras reproducibles a partir de los CSV originales.

Ubicación: mRUBiS/evidencia/scripts/visualizacion.py

Uso:
    python visualizacion.py

Opcional:
    python visualizacion.py --experimento RUTA --traza RUTA --salida RUTA

Dependencias:
    pandas numpy matplotlib

Actualización:
    - Se conservan las figuras originales.
    - Se generan figuras divididas para el tiempo de ajuste
      y el tiempo de estabilización.
    - Se mejora el tamaño de las etiquetas y leyendas.
    - Se exportan las imágenes PNG a 300 DPI.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

ESTRATEGIAS = [
    'STATIC',
    'UTILITY_DRIVEN',
    'SOLVER'
]

ESCENARIOS = [
    'CF1',
    'CF2',
    'CF3',
    'CF5',
    'MIXTO'
]

COLORES = [
    '#2377a5',
    '#e08b35',
    '#3d9274'
]

METRICAS = [
    ('t_ajuste_ms', 'Tiempo de ajuste (ms)', 'oe2_box_ajuste'),
    ('t_estab_ms', 'Tiempo de estabilización (ms)', 'oe2_box_estab'),
    ('t_plan_ms', 'Tiempo de planificación (ms)', 'oe2_box_plan')
]

# Distribución de escenarios para las figuras del TIC.

ESCENARIOS_PARTE1 = ['CF1', 'CF2', 'CF3']
ESCENARIOS_PARTE2 = ['CF5', 'MIXTO']


# ============================================================
# LECTURA DE ARCHIVOS CSV
# ============================================================

def leer(ruta):
    return pd.read_csv(
        ruta,
        sep=';',
        encoding='utf-8-sig'
    )


# ============================================================
# EXPORTACIÓN DE FIGURAS
# ============================================================

def guardar(fig, carpeta, nombre):

    fig.savefig(
        carpeta / f'{nombre}.png',
        dpi=300,
        bbox_inches='tight'
    )

    fig.savefig(
        carpeta / f'{nombre}.svg',
        bbox_inches='tight'
    )

    plt.close(fig)


# ============================================================
# DIAGRAMAS DE CAJA
# ============================================================

def boxplots(df, carpeta, metrica, eje, nombre, escenarios=None):

    # Si no se especifican escenarios, se utilizan los cinco.
    if escenarios is None:
        escenarios = ESCENARIOS

    n = len(escenarios)

    fig, axes = plt.subplots(
        1,
        n,
        figsize=(3.8 * n, 4.5),
        sharey=False,
        layout='constrained'
    )

    axes = np.atleast_1d(axes)

    for ax, esc in zip(axes, escenarios):

        sub = df[df.escenario == esc]
        ks = sorted(sub.tamano.unique())

        posiciones = []
        datos = []
        colores = []

        for j, k in enumerate(ks):

            for i, est in enumerate(ESTRATEGIAS):

                vals = sub[
                    (sub.tamano == k) &
                    (sub.estrategia == est)
                ][metrica].dropna()

                # Excluir las ejecuciones censuradas
                # únicamente para el tiempo de estabilización.
                if metrica == 't_estab_ms':
                    vals = vals[vals >= 0]

                if len(vals):

                    posiciones.append(j * 4 + i)
                    datos.append(vals.values)
                    colores.append(COLORES[i])

        bp = ax.boxplot(
            datos,
            positions=posiciones,
            widths=.68,
            patch_artist=True,
            showfliers=True,
            flierprops={
                'markersize': 2.5,
                'alpha': .45
            },
            medianprops={
                'color': 'black',
                'linewidth': 1.4
            }
        )

        for patch, c in zip(bp['boxes'], colores):

            patch.set_facecolor(c)
            patch.set_alpha(.75)

        ax.set_xticks(
            [j * 4 + 1 for j in range(len(ks))],
            ks
        )

        ax.set_title(
            esc,
            fontweight='bold',
            fontsize=14
        )

        ax.set_xlabel(
            'Tamaño de ráfaga',
            fontsize=12
        )

        ax.tick_params(
            axis='both',
            labelsize=11
        )

        ax.grid(
            axis='y',
            alpha=.2
        )

    axes[0].set_ylabel(
        eje,
        fontsize=12
    )

    fig.legend(
        handles=[
            Patch(facecolor=c, label=s)
            for c, s in zip(COLORES, ESTRATEGIAS)
        ],
        loc='outside lower center',
        ncol=3,
        frameon=False,
        fontsize=11
    )

    guardar(fig, carpeta, nombre)


# ============================================================
# CURVAS DE EVOLUCIÓN DE LA UTILIDAD
# ============================================================

def curvas(traza, carpeta):

    # Una figura por escenario, con cada tamaño
    # de ráfaga como panel.

    for esc in ESCENARIOS:

        sub = traza[traza.escenario == esc]
        ks = sorted(sub.tamano.unique())

        fig, axes = plt.subplots(
            1,
            len(ks),
            figsize=(max(9, 4.2 * len(ks)), 4),
            sharey=True,
            layout='constrained'
        )

        axes = np.atleast_1d(axes)

        for ax, k in zip(axes, ks):

            g = sub[
                sub.tamano == k
            ].groupby(
                ['estrategia', 'ronda']
            )['utilidad_cierre'].agg(
                ['mean', 'std', 'count']
            )

            for est, c in zip(ESTRATEGIAS, COLORES):

                d = g.loc[est].sort_index()

                x = d.index.to_numpy()
                y = d['mean'].to_numpy()

                ax.plot(
                    x,
                    y,
                    label=est,
                    color=c,
                    linewidth=1.9
                )

                # Banda de desviación estándar descriptiva
                # entre repeticiones.

                sd = d['std'].fillna(0).to_numpy()

                ax.fill_between(
                    x,
                    y - sd,
                    y + sd,
                    color=c,
                    alpha=.10
                )

            ax.set_title(f'Ráfaga {k}')
            ax.set_xlabel('Ronda')
            ax.set_xticks([1, 5, 10, 15, 20])
            ax.grid(alpha=.2)

        axes[0].set_ylabel('Utilidad de cierre (u.a.)')

        fig.suptitle(
            f'Evolución de utilidad — {esc}',
            fontweight='bold'
        )

        fig.legend(
            handles=[
                Patch(facecolor=c, label=s)
                for c, s in zip(COLORES, ESTRATEGIAS)
            ],
            loc='outside lower center',
            ncol=3,
            frameon=False
        )

        guardar(
            fig,
            carpeta,
            f'oe2_curva_{esc.lower()}'
        )


# ============================================================
# MAPAS DE CALOR
# ============================================================

def heatmap(df, carpeta, metrica, nombre, titulo):

    # Una fila por escenario-ráfaga y una columna
    # por estrategia: mediana de las repeticiones.

    tabla = df.groupby(
        ['escenario', 'tamano', 'estrategia']
    )[metrica].median().unstack(
        'estrategia'
    ).reindex(
        columns=ESTRATEGIAS
    )

    orden = [
        (e, k)
        for e in ESCENARIOS
        for k in sorted(
            df.loc[df.escenario == e, 'tamano'].unique()
        )
    ]

    tabla = tabla.reindex(
        pd.MultiIndex.from_tuples(
            orden,
            names=['escenario', 'tamano']
        )
    )

    a = tabla.to_numpy()

    fig, ax = plt.subplots(
        figsize=(9, 8),
        layout='constrained'
    )

    im = ax.imshow(
        a,
        aspect='auto',
        cmap='viridis'
    )

    ax.set_xticks(
        range(3),
        ESTRATEGIAS
    )

    ax.set_yticks(
        range(len(orden)),
        [f'{e} — {k}' for e, k in orden]
    )

    ax.set_title(titulo)

    for i in range(a.shape[0]):

        for j in range(a.shape[1]):

            v = a[i, j]

            color = (
                'white'
                if (
                    (v - np.nanmin(a)) /
                    (np.nanmax(a) - np.nanmin(a) + 1e-9)
                ) < .5
                else 'black'
            )

            ax.text(
                j,
                i,
                f'{v:.2f}',
                ha='center',
                va='center',
                fontsize=8,
                color=color
            )

    fig.colorbar(
        im,
        ax=ax,
        label='Mediana (u.a.)'
    )

    guardar(fig, carpeta, nombre)


# ============================================================
# FUNCIÓN PRINCIPAL
# ============================================================

def main():

    base_dir = Path(__file__).resolve().parent.parent

    p = argparse.ArgumentParser(
        description='OE2 Actividad 3: visualización de resultados'
    )

    p.add_argument(
        '--experimento',
        type=Path,
        default=base_dir / 'datasets' / 'experimento_v3.csv'
    )

    p.add_argument(
        '--traza',
        type=Path,
        default=base_dir / 'datasets' / 'traza_v3.csv'
    )

    p.add_argument(
        '--salida',
        type=Path,
        default=base_dir / 'salidas' / 'visualizaciones'
    )

    args = p.parse_args()

    # --------------------------------------------------------
    # Verificación de archivos
    # --------------------------------------------------------

    for ruta in (args.experimento, args.traza):

        if not ruta.is_file():
            p.error(f'No se encontró el archivo: {ruta}')

    out = args.salida

    out.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Lectura de los datos experimentales
    # --------------------------------------------------------

    d = leer(args.experimento)
    t = leer(args.traza)

    for col in [
        'estrategia',
        'escenario',
        'tamano',
        'repeticion'
    ]:

        if col not in d or col not in t:
            raise ValueError(f'Falta la columna {col}')

    if len(d) != 1350 or len(t) != 27000:

        print(
            'Aviso: conteos distintos de los esperados; '
            'se generarán figuras con los registros presentes.'
        )

    cens = d[d.t_estab_ms < 0]

    print('=' * 65)
    print('OE2 - ACTIVIDAD 3: VISUALIZACIÓN DE RESULTADOS')
    print('=' * 65)

    print(f'Ejecuciones experimentales: {len(d)}')
    print(f'Registros de traza: {len(t)}')
    print(f'Estabilizaciones censuradas: {len(cens)}')

    if len(cens):

        print(
            cens[
                [
                    'estrategia',
                    'escenario',
                    'tamano',
                    'repeticion'
                ]
            ].to_string(index=False)
        )

    # --------------------------------------------------------
    # Diagramas de caja originales y figuras divididas
    # --------------------------------------------------------

    print('\nGenerando diagramas de caja...')

    for metrica, eje, nombre in METRICAS:

        # Generar la figura original con los cinco escenarios.

        boxplots(
            d,
            out,
            metrica,
            eje,
            nombre
        )

        print(f'  Generada: {nombre}')

        # Generar figuras adicionales únicamente para
        # el tiempo de ajuste y el tiempo de estabilización.

        if metrica in ['t_ajuste_ms', 't_estab_ms']:

            # Parte 1: CF1, CF2 y CF3.

            boxplots(
                d,
                out,
                metrica,
                eje,
                f'{nombre}_parte1',
                escenarios=ESCENARIOS_PARTE1
            )

            print(f'  Generada: {nombre}_parte1')

            # Parte 2: CF5 y MIXTO.

            boxplots(
                d,
                out,
                metrica,
                eje,
                f'{nombre}_parte2',
                escenarios=ESCENARIOS_PARTE2
            )

            print(f'  Generada: {nombre}_parte2')

    # --------------------------------------------------------
    # Curvas de evolución de la utilidad
    # --------------------------------------------------------

    print('\nGenerando curvas de evolución de la utilidad...')

    curvas(t, out)

    # --------------------------------------------------------
    # Mapas de calor
    # --------------------------------------------------------

    print('\nGenerando mapas de calor...')

    heatmap(
        d,
        out,
        'utilidad_acum',
        'oe2_heat_utilidad',
        'Utilidad acumulada: mediana por condición'
    )

    heatmap(
        d,
        out,
        'perdida_acum',
        'oe2_heat_perdida',
        'Pérdida acumulada: mediana por condición'
    )

    # --------------------------------------------------------
    # Resumen final
    # --------------------------------------------------------

    print('\n' + '=' * 65)
    print('GENERACIÓN DE FIGURAS FINALIZADA')
    print('=' * 65)

    print('Figuras generadas: 14')
    print('Formatos: PNG y SVG')
    print('Resolución PNG: 300 DPI')
    print('Archivos generados: 28')

    print('\nNuevas figuras para el TIC:')
    print('  oe2_box_ajuste_parte1.png')
    print('  oe2_box_ajuste_parte2.png')
    print('  oe2_box_estab_parte1.png')
    print('  oe2_box_estab_parte2.png')

    print('\nFiguras guardadas en:')
    print(out.resolve())


if __name__ == '__main__':
    main()
