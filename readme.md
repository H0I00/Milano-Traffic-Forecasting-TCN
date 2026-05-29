# Milano Internet Traffic Prediction with TCN

This project studies Internet traffic prediction on the Telecom Italia Milano mobile network activity dataset. The workflow preprocesses raw network activity records, aggregates 10-minute traffic observations to hourly grid-level sequences, builds temporal and spatial auxiliary features, and trains a Temporal Convolutional Network (TCN) to predict future Internet traffic.

## Dataset

The raw dataset is not included in this repository. Download it from Harvard Dataverse:

https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/EGZHFV

Required citation:

Telecom Italia, 2015, "Telecommunications - SMS, Call, Internet - MI", https://doi.org/10.7910/DVN/EGZHFV, Harvard Dataverse, V1

The same information is stored in `origin/dataset_source.txt`.

## Project Structure

`code/` contains the preprocessing script, the final modeling notebook, and the font file used for Chinese plots.

`data/Milano/basemap_3857.tif` and `data/Milano/milan_grid.geojson` are retained for map and grid visualization.

`origin/` stores only the dataset source description. Raw zip files and expanded raw data are intentionally excluded from version control.

`tcn_paper_horizontal.png` is the model network topology diagram used in the paper.

## Preprocessing

The final preprocessing entry is `code/yuchuli.py`. It reads raw Telecom Italia txt files, extracts `gridID`, `timeInterval`, and `internet`, treats missing Internet activity as zero, converts Unix millisecond timestamps into a global continuous hourly index, and aggregates Internet traffic by `(gridID, timeInterval)`.

Expected generated data directories such as `data/Milano/original`, `data/Milano/internet`, and `data/Milano/middle` are ignored by Git because they contain raw or intermediate data.

## Model

The final model is implemented in `code/tcn_new_fin_new.ipynb`.

Current TCN configuration:

![TCN model topology](tcn_paper_horizontal.png)

Temporal Blocks x 7

Channels: 7 -> 128 -> 128 -> 128 -> 128 -> 128 -> 128 -> 128

Kernel size K = 6

Dilation sequence d = [1, 2, 4, 8, 16, 32, 64]

The input window is 168 hours and the prediction horizon is 24 hours.

## Features

The model uses seven input features per time step:

`internet_norm`, `traffic_level`, `weekday_sin`, `weekday_cos`, `hour_sin`, `hour_cos`, `global_hour_norm`.

Traffic is normalized independently per grid using min-max normalization. Hour and weekday are encoded by sine and cosine transforms. Grid traffic levels are derived from total traffic and used as spatial auxiliary information.

## Repository Notes

Large datasets, model checkpoints, intermediate arrays, generated CSV files, and generated results are excluded through `.gitignore` to keep the repository suitable for GitHub upload and to avoid leaking local data artifacts.

## Learning Notice

This project is provided for learning and reference only. Independent implementation is encouraged and expected; please do not copy it directly without understanding and adapting the ideas yourself.
