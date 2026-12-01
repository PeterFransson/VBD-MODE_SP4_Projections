# VBD-MODE_SP4_Projections

<p align="right">
  <img src="/resources/logos/VBD-MODE.png" width="20%">
  <img src="/resources/logos/BMFTR.jpeg" width="30%">
</p>

This collaborative hub repository provides near-future projection of vector-borne disease risk for Germany. The proejctions where generated as part of sub project 4 (SP4) of the *Vector-borne disease modelling in Germany -preparing for contemporary and future risk* ([**VBD-MODE**](https://hei-planet.com/vbd-mode/)) conortium project.

VBD-MODE is funded by *Bundesministerium für Forschung, Technologie und Raumfahrt* ([**BMFTR**](https://www.bmftr.bund.de)) and is part of the [**MONID**](https://monid.net/) modelling network.


# Data submission instructions (Open: 2026-12-01 to )

This page is intended to provide all contributors to the [VBD-MODE](https://hei-planet.com/VBD-MODE/) scenario projections (SP4) with all the information they need to submit projections.

All projections should be submitted directly to the [modelOutputs/](./modelOutputs)
folder. Data in this directory should be added to the repository
&#x20;through a pull request.

## Subdirectory

Each sub-directory within the [modelOutputs/](./modelOutputs) directory has the
format:

```
team_disease_model
```

where

* `team` is the abbreviated team name and
* `Disease` is the target disease. `Disease` has to be one of the following options

  * `tbe`

  * `lyme`
* `model` is the  abbreviated name of your model.

Both team and model should be less than 15 characters, and not include
hyphens nor spaces.

## Model Results

Each model results file within the [modelOutputs/](./modelOutputs) subdirectory should follow
naming convention:

```
team_disease_model_2015-01-01_2020-12-31.csv
```

where


* `team` is the team name, and

* `Disease` is the target disease. `Disease` has to be one of the following options

  * `tbe`

  * `lyme`

* `model` is the name of your model.

* 2015-01-01 is the start date for the projections

* 2020-12-31 is the end date for the projections

The `team` and `model` in this file must match the `team` and `model` in the directory this file is in. Both `team` and `model` should be less than 15 characters, alphanumeric and underscores only, with no spaces or hyphens.
​

## Model results file format

The output file must contain eight columns (in any order):

* `origin_date`

* `target`

* `location`

* `output_type`

* `output_typeID`

* `value`

Each row in the file is a specific type for a coupled-model-scenario pair for a location on
a particular date for a particular target.

### Column format

|    Column Name   |           Accepted Format          |
| :--------------: | :--------------------------------: |
|   `year`         |           character, date          |
|     `target`     |              character             |
|    `location`    |              character             |
|   `output_type`  |              character             |
| `output_type_id` |          character, logical (`NA`) |
|      `value`     |               numeric              |

### `origin_date`

Values in the `year` column must be a date in the format

```
YYYY-MM-DD
```

The `year` indicates the date (year) of the projection in the given row. The full list of required `year` options are: 2015-01-01, 2016-01-01, 2017-01-01, 2018-01-01, 2019-01-01, 2020-01-01.

### `location`

Values in the `location` column must be one of the "locations ID" listed here: "DE125", "DE111"

### `target`

The submission can contain multiple `output_type` information:

* A "mean" value and a optional set of quantiles for all targets.
  We will call this format "quantile" type output. For more information,
  please consult the [quantile](./README.md#quantile) section.

The requested targets are:

* yearly reported cases 

Values in the `target` column must be one of the following character strings:

* `"cases"`

* **ADD OTHER OPTIONS**

#### `"cases"`

This target is the (yearly accumulated) number of reported cases during the year that is defined by the corresponding value in the `year` column months.

### `output_type`

Values in the `output_type` column are either

* `"mean"` or

* `"quantile"` (optional)

### `output_type_id`

#### `mean`

If the the corresponding `output_type` value (value on the same row) is `mean` then the value in the `output_type_id` column is equal to the characters `NA`.

#### `quantile`

If the the corresponding `output_type` value (value on the same row) is `quantile` then the values in the `quantile` column are characters in the format

```
"0.###"
```

For quantile scenarios, this value indicates the quantile for the `value` in
this row.

Teams should provide the following 2 quantiles:

```
0.025 0.975
```

This means that if a team wants to submit quantiles there needs to be 1+2 rows for every `origin_date`-`target`-`location` group (combination)

### `value`

Values in the `value` column are non-negative numbers.

For a "quantile" prediction, `value` is the inverse of the cumulative distribution
function (CDF) for the `origin_date`-`target`-`location`, and `quantile` associated with that row.

## Model outout validation

To ensure proper data formatting, pull requests for new data or updates in
`modelOutputs/` are validated before they are merged into the main branch of the [VBD-MODE Scenario Projection HUB](./).

