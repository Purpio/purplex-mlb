from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="PURPLEX MLB",
    page_icon="⚾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

APP_DIR = Path(__file__).parent
DEFAULT_DATA = APP_DIR / "data" / "games.csv"

VISIBLE_COLUMNS = [
    "Away",
    "Away Power",
    "Away Vision",
    "Away Pitcher",
    "Time",
    "Home",
    "Home Power",
    "Home Vision",
    "Home Pitcher",
    "Moneyline",
]

STATUS_COLUMNS = [
    "Away Power Status",
    "Away Vision Status",
    "Away Pitcher Status",
    "Home Power Status",
    "Home Vision Status",
    "Home Pitcher Status",
]

TEAM_STYLES = {
    "Texas": ("#071b3d", "#ff2538"),
    "Chi. Cubs": ("#ef102b", "#18a8ff"),
    "Cleveland": ("#ef102b", "#071b3d"),
    "Boston": ("#ef102b", "#ffffff"),
    "Baltimore": ("#050505", "#ff6a00"),
    "N.Y. Yankees": ("#050505", "#ffffff"),
    "Seattle": ("#006491", "#68d4ff"),
    "Kansas City": ("#0874b9", "#ffffff"),
    "Philadelphia": ("#f3f3f3", "#d90020"),
    "Houston": ("#00547d", "#ff5a28"),
    "Milwaukee": ("#073a5f", "#ffd23f"),
    "L.A. Dodgers": ("#006bb6", "#7bd0ff"),
    "Arizona": ("#050505", "#ff003c"),
    "Atlanta": ("#050505", "#ff1f32"),
    "Athletics": ("#0a6a42", "#ffe829"),
    "Miami": ("#ff1f7a", "#33ddff"),
    "N.Y. Mets": ("#0873bd", "#ff5418"),
    "Chi. White Sox": ("#f2f2f2", "#050505"),
    "Colorado": ("#050505", "#8367b8"),
    "L.A. Angels": ("#071b3d", "#ff202f"),
    "Detroit": ("#08234c", "#ffffff"),
    "Pittsburgh": ("#050505", "#ffe632"),
    "Tampa Bay": ("#0b355d", "#8ccdf4"),
    "Washington": ("#e00018", "#ffffff"),
    "Toronto": ("#0873bd", "#e00018"),
    "Cincinnati": ("#e40016", "#050505"),
    "Minnesota": ("#08234c", "#e00018"),
    "St. Louis": ("#f0b500", "#e00018"),
    "San Diego": ("#f8c900", "#17120a"),
    "San Francisco": ("#f15a24", "#006b52"),
}

SIGNAL_BG = {
    "good": "#48a92f",
    "bad": "#ff1018",
    "neutral": "#b7b7b7",
}


def normalize_status(value: object, fallback: str = "neutral") -> str:
    status = str(value).strip().lower()
    return status if status in SIGNAL_BG else fallback


def inferred_status(value: object, column: str, row: pd.Series) -> str:
    """Fallback colors when uploaded CSV files do not include status columns."""
    try:
        numeric_value = float(value)
    except (TypeError, ValueError):
        numeric_value = None

    if "Power" in column and numeric_value is not None:
        return "good" if numeric_value >= 2.0 else "bad"
    if "Vision" in column and numeric_value is not None:
        return "good" if numeric_value >= 4.0 else "bad"
    if "Pitcher" in column:
        side = "Away" if column.startswith("Away") else "Home"
        return "good" if str(row.get("Moneyline", "")).strip() == str(row.get(side, "")).strip() else "bad"
    return "neutral"


def team_style(team: object) -> tuple[str, str]:
    return TEAM_STYLES.get(str(team).strip(), ("#101010", "#ffffff"))


def load_data(uploaded_file) -> pd.DataFrame:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_csv(DEFAULT_DATA)

    missing = [column for column in VISIBLE_COLUMNS if column not in df.columns]
    if missing:
        st.error("Your CSV is missing these columns: " + ", ".join(missing))
        st.stop()

    return df.fillna("")


def number_text(value: object) -> str:
    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return str(value)


def build_table(df: pd.DataFrame) -> str:
    header_cells = [
        ("Away", "left-header"),
        ("Power", "left-header"),
        ("Vision", "left-header"),
        ("Pitcher", "left-header"),
        ("Time", "time-header"),
        ("Home", "right-header"),
        ("Power", "right-header"),
        ("Vision", "right-header"),
        ("Pitcher", "right-header"),
        ("MONEYLINE", "moneyline-header"),
    ]

    html = ['<div class="table-shell"><table class="mlb-board">']
    html.append("<thead><tr>")
    for label, css_class in header_cells:
        html.append(f'<th class="{css_class}">{escape(label)}</th>')
    html.append("</tr></thead><tbody>")

    for _, row in df.iterrows():
        away_bg, away_fg = team_style(row["Away"])
        home_bg, home_fg = team_style(row["Home"])

        def signal_cell(column: str, status_column: str, value: object, italic: bool = False) -> str:
            if status_column in row.index:
                status = normalize_status(row[status_column], inferred_status(value, column, row))
            else:
                status = inferred_status(value, column, row)
            bg = SIGNAL_BG[status]
            css_class = " pitcher-cell" if italic else ""
            display = number_text(value) if "Power" in column or "Vision" in column else str(value)
            return (
                f'<td class="signal-cell{css_class}" style="background:{bg};">'
                f'{escape(display)}</td>'
            )

        html.append("<tr>")
        html.append(
            f'<td class="team-cell" style="background:{away_bg};color:{away_fg};">'
            f'{escape(str(row["Away"]))}</td>'
        )
        html.append(signal_cell("Away Power", "Away Power Status", row["Away Power"]))
        html.append(signal_cell("Away Vision", "Away Vision Status", row["Away Vision"]))
        html.append(signal_cell("Away Pitcher", "Away Pitcher Status", row["Away Pitcher"], italic=True))
        html.append(f'<td class="time-cell">{escape(str(row["Time"]))}</td>')
        html.append(
            f'<td class="team-cell" style="background:{home_bg};color:{home_fg};">'
            f'{escape(str(row["Home"]))}</td>'
        )
        html.append(signal_cell("Home Power", "Home Power Status", row["Home Power"]))
        html.append(signal_cell("Home Vision", "Home Vision Status", row["Home Vision"]))
        html.append(signal_cell("Home Pitcher", "Home Pitcher Status", row["Home Pitcher"], italic=True))
        html.append(f'<td class="moneyline-cell">{escape(str(row["Moneyline"]))}</td>')
        html.append("</tr>")

    html.append("</tbody></table></div>")
    return "".join(html)


st.markdown(
    """
    <style>
        :root {
            --purple: #7332a3;
            --left-header: #8ab6d7;
            --right-header: #b64c18;
            --gray-header: #9a9a9a;
            --grid: #050505;
        }

        [data-testid="stAppViewContainer"] {
            background: #ffffff;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            max-width: 1500px;
            padding-top: 0.35rem;
            padding-left: 0.65rem;
            padding-right: 0.65rem;
            padding-bottom: 1rem;
        }

        .purplex-title {
            margin: 0;
            padding: 1px 10px 2px;
            width: 100%;
            background: var(--purple);
            color: #000000;
            font-family: Arial, Helvetica, sans-serif;
            font-size: clamp(24px, 3vw, 34px);
            font-weight: 900;
            line-height: 1.05;
            text-align: center;
            border: 2px solid var(--grid);
            border-bottom: 0;
            letter-spacing: -0.5px;
        }

        .table-shell {
            width: 100%;
            overflow-x: auto;
            border-bottom: 2px solid var(--grid);
        }

        .mlb-board {
            width: 100%;
            min-width: 1040px;
            table-layout: fixed;
            border-collapse: collapse;
            border-spacing: 0;
            font-family: Arial, Helvetica, sans-serif;
            font-size: 15px;
            line-height: 1;
        }

        .mlb-board th,
        .mlb-board td {
            height: 22px;
            padding: 1px 5px;
            border: 2px solid var(--grid);
            text-align: center;
            vertical-align: middle;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .mlb-board th {
            color: #000000;
            font-weight: 900;
        }

        .left-header { background: var(--left-header); }
        .right-header { background: var(--right-header); }
        .time-header,
        .moneyline-header { background: var(--gray-header); }

        .team-cell {
            font-weight: 900;
            text-shadow: 0 0 0.2px currentColor;
        }

        .signal-cell {
            color: #000000;
            font-weight: 500;
        }

        .pitcher-cell {
            font-style: italic;
            font-weight: 500;
        }

        .time-cell {
            background: #b7b7b7;
            color: #000000;
            font-weight: 900;
        }

        .moneyline-cell {
            background: #b7b7b7;
            color: #000000;
            font-weight: 900;
        }

        .mlb-board th:nth-child(1),
        .mlb-board td:nth-child(1),
        .mlb-board th:nth-child(6),
        .mlb-board td:nth-child(6) { width: 11%; }

        .mlb-board th:nth-child(2),
        .mlb-board td:nth-child(2),
        .mlb-board th:nth-child(3),
        .mlb-board td:nth-child(3),
        .mlb-board th:nth-child(7),
        .mlb-board td:nth-child(7),
        .mlb-board th:nth-child(8),
        .mlb-board td:nth-child(8) { width: 8%; }

        .mlb-board th:nth-child(4),
        .mlb-board td:nth-child(4),
        .mlb-board th:nth-child(9),
        .mlb-board td:nth-child(9) { width: 12.5%; }

        .mlb-board th:nth-child(5),
        .mlb-board td:nth-child(5) { width: 11.5%; }

        .mlb-board th:nth-child(10),
        .mlb-board td:nth-child(10) { width: 14%; }

        .small-note {
            margin-top: 0.6rem;
            color: #575757;
            font-size: 0.82rem;
        }

        @media (max-width: 700px) {
            .block-container {
                padding-left: 0.25rem;
                padding-right: 0.25rem;
            }

            .purplex-title {
                font-size: 25px;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Board controls")
    uploaded_file = st.file_uploader("Upload a new games CSV", type=["csv"])
    st.caption("Use the included template to preserve the same layout and color controls.")
    template_bytes = DEFAULT_DATA.read_bytes()
    st.download_button(
        "Download CSV template",
        data=template_bytes,
        file_name="purplex_mlb_games_template.csv",
        mime="text/csv",
        use_container_width=True,
    )

data = load_data(uploaded_file)

st.markdown('<div class="purplex-title">PURPLEX MLB</div>', unsafe_allow_html=True)
st.markdown(build_table(data), unsafe_allow_html=True)
st.markdown(
    '<div class="small-note">Open the sidebar to upload a new slate. '
    'The six optional “Status” columns accept good, bad, or neutral.</div>',
    unsafe_allow_html=True,
)
