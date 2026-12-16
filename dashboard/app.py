from dash import Dash, html, dcc, Input, Output
import dash_ag_grid as dag 
import pandas as pd
from pathlib import Path
import geopandas as gpd
import plotly.graph_objects as go
import plotly.express as px
from hubAdmin.validation import load_config
from hubAdmin.validation import validate_filename
# ==========================================
# 1. LOAD DATA
# ==========================================

#Get list of data files
DATA_FOLDER = Path("modelOutputs")
files_path = list(DATA_FOLDER.rglob("*.csv"))

#Load config file for filename validation
filename_config_file = "configs/filename.json"
config = load_config(filename_config_file)

#Retrieve information about the data files
files = []
for file in files_path:
    info = validate_filename(file, config)
    files.append({**info, 'path': file})

#df = pd.read_csv(files_path[0])
#df["date"] = pd.to_datetime(df["year"])

# Identify available regions
#regions = sorted(df["location"].dropna().unique())

# ==========================================
# 2. INITIALIZE DASH
# ==========================================

app = Dash(__name__,
           assets_folder="../resources")

server = app.server

# ==========================================
# 3. DASHBOARD LAYOUT
# ==========================================

app.layout = html.Div([
    
    # Header
    html.Div([
        # Header text (left)
        html.Div(
            "VBD-MODE SP4 Projections Dashboard",
            id="header_title"
        ),

        # Images (right)
        html.Div([
            html.Img(
                src="/assets/logos/VBD-MODE.png",
                className="header_logo"
            ),
            html.Img(
                src="/assets/logos/BMFTR.jpeg",
                className="header_logo"
            )
        ], id="header_logos")        
    ], id="header"),

    html.Div([
        # Left-hand region selector
        html.Div([
            html.H3("Select Time Series"),
            dcc.Dropdown(
                id="team",
                options=[
                    {"label": x, "value": x}
                    for x in sorted(set([f['team'] for f in files]))
                ],
                placeholder="Select one or more teams",
                multi=True
            ),

            dcc.Dropdown(
                id="model",
                placeholder="Select one or more models",
                multi=True
            ),

            dcc.Dropdown(
                id="region",
                placeholder="Select one or more regions",
                multi=True
            )
        ],id="side_bar"),

        # Main graph
        html.Div([
            dcc.Graph(id="time-series")
        ],id="graph")

    ],id="main")
])

# ==========================================
# 4. UPDATE TIME SERIES and DROPDOWN OPTIONS
# ==========================================

# Update model options based on selected teams
@app.callback(
    Output("model", "options"),
    Output("model", "value"),
    Input("team", "value")
)
def update_models(teams):

    if not teams:
        return [], []
    
    models = sorted(set([f['model'] for f in files if f['team'] in teams]))

    return [
        {"label": x, "value": x}
        for x in models
    ], []

# Update region options based on selected teams and models
@app.callback(
    Output("region", "options"),
    Output("region", "value"),
    Input("team", "value"),
    Input("model", "value")
)
def update_regions(teams, models):

    if not teams or not models:
        return [], []

    files_filtered = sorted([f['path'] for f in files if f['team'] in teams and f['model'] in models])

    regions = []

    for file in files_filtered:
        df = pd.read_csv(file)
        regions.extend(df["location"])

    regions = sorted(set(regions))

    return [
        {"label": x, "value": x}
        for x in regions
    ], []

# Update time series graph based on selected teams, models, and regions
@app.callback(
    Output("time-series", "figure"),
    Input("team", "value"),
    Input("model", "value"),
    Input("region", "value")
)

def update_graph(teams, models, regions):

    fig = go.Figure()

    if not regions or not teams or not models:

        fig.add_annotation(
            text="Please select at least one team, model, and region",
            showarrow=False
        )

        return fig

    files_filtered = sorted([f for f in files if f['team'] in teams and f['model'] in models])
    n_files = len(files_filtered)

    # Assign consistent colours to regions
    colors = px.colors.qualitative.Plotly

    for j, file in enumerate(files_filtered):

        df = pd.read_csv(file['path'])

        df["date"] = pd.to_datetime(df["year"])

        for i, region in enumerate(regions):

            data = dict()
            data["Date"] = df[
                (df["location"] == region)&
                (df["output_type"]=="mean")
            ]["date"]

            data["mean"] = df[
                (df["location"] == region)&
                (df["output_type"]=="mean")
            ]["value"]
            
            color = colors[(i+ (j-1)*n_files) % len(colors)]

            # Mean line
            fig.add_trace(go.Scatter(
                x=data["Date"],
                y=data["mean"],
                mode="lines+markers",
                name=file['team']+ " - " + file['model'] + " - " + region,
                line=dict(
                    color=color,
                    width=2.5
                ),
                marker=dict(size=6)
            ))

    # ======================================
    # 5. GRAPH FORMATTING
    # ======================================

    fig.update_layout(
        title="Reported Yearly Cases",

        xaxis_title="Date",
        yaxis_title="Cases",

        template="plotly_white",

        hovermode="x unified",

        legend_title="Time Series",

        height=600,

        margin=dict(
            l=60,
            r=30,
            t=80,
            b=60
        )
    )

    return fig


# ==========================================
# 6. RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)