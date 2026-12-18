from dash import Dash, html, dcc, Input, Output, Patch, no_update, State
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

#Load shapefile
gdf = gpd.read_file("resources/shapefiles/NUTS_RG_60M_2024_4326.geojson")

# Germany only (NUTS codes start with "DE"), NUTS 3 level
gdf = gdf[gdf["CNTR_CODE"] == "DE"].copy()

# Convert to EPSG:4326
gdf = gdf.to_crs(epsg=4326)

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

gdf = gdf[gdf["LEVL_CODE"] == 3].reset_index(drop=True)
gdf["value"] = 0

germany_fig = px.choropleth_map(
    gdf,
    geojson=gdf,
    locations="NUTS_ID",
    featureidkey="properties.NUTS_ID",
    color="value",
    color_continuous_scale=[(0, "lightgrey"), (0.5, "lightblue"), (1, "crimson")],
    range_color=(0, 1),
    hover_name="NUTS_NAME",
    map_style="carto-positron",
    zoom=5,
    center={"lat": 51.2, "lon": 10.4},
    opacity=0.7,
)
germany_fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), coloraxis_showscale=False)
germany_fig.update_traces(marker_line_width=0.5, marker_line_color="white")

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

    dcc.Store(id="available_regions", data=[]),  # Store for available regions based on selected teams and models
    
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
                placeholder="Select team/s",
                multi=True
            ),

            dcc.Dropdown(
                id="model",
                placeholder="Select model/s",
                multi=True
            ),

            dcc.Dropdown(
                id="region",
                placeholder="Select region/s",
                multi=True
            )
        ],id="side_bar"),

        # Main graph
        html.Div([

            html.Div([       

                dcc.Graph(
                    id="germany-map",            
                    figure=germany_fig,
                    style={"height": "85vh"}
                )
            ],id="map"),
            
            html.Div([
                dcc.Graph(id="time-series") 
            ],id="xy_graph")            
        ],id="graph")

    ],id="main"),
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

@app.callback(
    Output("available_regions", "data"),
    Input("team", "value"),
    Input("model", "value")
)
def update_available_regions(teams, models):
    if not teams or not models:
            return {}
    
    files_filtered = sorted([f['path'] for f in files if f['team'] in teams and f['model'] in models])

    regions = []

    for file in files_filtered:
        df = pd.read_csv(file)
        regions.extend(df["location"])

    regions = sorted(set(regions))

    return regions

# Update region options based on selected teams and models
@app.callback(
    Output("region", "options"),
    Output("region", "value"),
    Input("available_regions", "data"),
    Input("germany-map", "clickData"),
    State("region", "value"),
    prevent_initial_call=True,    
)
def update_regions(regions,click_data, current_selection):

    # If no regions are available, return empty options and values
    if not regions:
        return [], []     

    #If a region is clicked on the map, update the current selection
    if click_data:

        clicked = click_data["points"][0]["location"] #Get the NUTS_ID of the clicked region

        if clicked not in regions:
            return no_update, no_update # ignore unavailable regions

        current_selection = list(current_selection or [])
        if clicked in current_selection:
            current_selection.remove(clicked) # click again -> deselect
        else:
            current_selection.append(clicked)
            
    return [
        {"label": gdf.loc[gdf["NUTS_ID"] == x,"NUTS_NAME"].iloc[0], "value": x}
        for x in regions
    ], current_selection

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
# 7. Update Map
# ==========================================

@app.callback(
        Output("germany-map", "figure"),
        Input("region", "value"),
        Input("available_regions", "data")
)

def update_map_selected(regions, available_regions):
    selected = set(regions or [])
    patched = Patch()
    patched["data"][0]["z"] = [0.5*int(nid in available_regions)+0.5*int(nid in selected) for nid in gdf["NUTS_ID"]]
    return patched

# ==========================================
# 6. RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)