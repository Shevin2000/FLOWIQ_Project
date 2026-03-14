import pm4py
from pm4py.objects.conversion.log import converter as log_converter
from pm4py.visualization.dfg import visualizer as dfg_visualizer
from pathlib import Path


def generate_dfg(pm4py_df, output_path):
    """
    Generates a high-quality Directly-Follows Graph (DFG).

    Outputs:
    - High-resolution PNG (300 DPI)
    - Optional SVG (vector format) if requested

    Parameters
    ----------
    pm4py_df : pandas.DataFrame
        Event log with pm4py-compatible columns
        (case:concept:name, concept:name, time:timestamp)

    output_path : str or Path
        Path to save the PNG file
    """

    output_path = Path(output_path)

    # Convert DataFrame → Event Log
    log = log_converter.apply(
        pm4py_df,
        variant=log_converter.Variants.TO_EVENT_LOG
    )

    # Discover DFG
    dfg = pm4py.discover_dfg(log)

    # Create visualization (HIGH QUALITY)
    gviz = dfg_visualizer.apply(
        dfg[0],
        log=log,
        variant=dfg_visualizer.Variants.FREQUENCY,
        parameters={
            "format": "png",
            "dpi": 300,                # 🔥 HIGH RES (publication quality)
            "bgcolor": "white"
        }
    )

    # Save PNG
    dfg_visualizer.save(gviz, str(output_path))

    # ALSO save SVG (vector – BEST quality for reports)
    svg_path = output_path.with_suffix(".svg")
    gviz_svg = dfg_visualizer.apply(
        dfg[0],
        log=log,
        variant=dfg_visualizer.Variants.FREQUENCY,
        parameters={
            "format": "svg",
            "bgcolor": "white"
        }
    )
    dfg_visualizer.save(gviz_svg, str(svg_path))

    return output_path
