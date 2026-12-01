import pytest
from pathlib import Path

from hubAdmin.validation import validate_csv
from hubAdmin.validation import validate_filename_and_path

DATA_FOLDER = Path("modelOutputs")

filename_config_file = "configs/filename.json"
model_output_config_file = "configs/modelOutputSchema.json"

@pytest.mark.parametrize(
    "csv_file",
    list(DATA_FOLDER.rglob("*.csv")),
    ids=lambda csv_file: csv_file.name
)

def test_csv_filename_and_path(csv_file):
    
    assert validate_filename_and_path(csv_file, filename_config_file) is True

@pytest.mark.parametrize(
    "csv_file",
    list(DATA_FOLDER.rglob("*.csv")),
    ids=lambda csv_file: csv_file.name
)

def test_csv_validity(csv_file):
    assert validate_csv(model_output_config_file, csv_file) is True