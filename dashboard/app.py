from dash import Dash, html, dcc
import dash_ag_grid as dag 
import pandas as pd
from pathlib import Path
import geopandas as gpd


#Get data
DATA_FOLDER = Path("modelOutputs")
files_path = list(DATA_FOLDER.rglob("*.csv"))
df = pd.read_csv(files_path[0])

# Initialize the app
app = Dash()

# App layout
app.layout = [
    html.Div(children='VBD-MODE'),
    dag.AgGrid(
        rowData=df.to_dict('records'),
        columnDefs=[{"field": i} for i in df.columns]
    )
]

# Run the app
if __name__ == '__main__':
    app.run(debug=True)