# 基于 TCN 的米兰互联网流量预测

本项目基于 Telecom Italia 米兰移动网络活动数据集，研究不同地理网格上的互联网流量时序预测问题。项目流程包括原始数据预处理、小时级时空聚合、时间与空间辅助特征构建、逐网格归一化、样本滑窗构造，以及基于时间卷积网络（Temporal Convolutional Network, TCN）的未来流量预测。

## 数据集

本仓库不直接包含原始数据集。请从 Harvard Dataverse 下载：

https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/EGZHFV

数据集引用格式：

Telecom Italia, 2015, "Telecommunications - SMS, Call, Internet - MI", https://doi.org/10.7910/DVN/EGZHFV, Harvard Dataverse, V1

同样的数据来源信息已记录在 `origin/dataset_source.txt` 中。

## 项目结构

`code/` 存放项目代码，包括最终预处理脚本、最终建模 notebook，以及绘图所需的中文字体文件。

`data/Milano/basemap_3857.tif` 和 `data/Milano/milan_grid.geojson` 保留用于地图底图和米兰网格可视化。

`origin/` 仅保留数据集来源说明文件，不存放原始压缩包或解压后的原始数据。

`tcn_paper_horizontal.png` 是论文中使用的模型网络结构拓扑图。

## 数据预处理

最终预处理入口为 `code/yuchuli.py`。

该脚本从原始 txt 文件中读取米兰网络活动数据，提取 `gridID`、`timeInterval` 和 `internet` 三个字段。对于缺失的互联网流量值，本文将其视为该时段无网络活动并置为 0。随后，脚本将原始 Unix 毫秒时间戳转换为全局连续小时索引，并按照 `(gridID, timeInterval)` 对互联网流量进行求和聚合，生成小时级网格流量序列。

原始数据目录、中间数据目录和模型结果目录通常体积较大，已通过 `.gitignore` 排除，不建议上传到 GitHub。

## 特征工程

模型每个时间步使用 7 个输入特征：

`internet_norm`、`traffic_level`、`weekday_sin`、`weekday_cos`、`hour_sin`、`hour_cos`、`global_hour_norm`。

其中，`internet_norm` 是对每个网格单独进行最大最小归一化后的互联网流量；`traffic_level` 根据每个网格的总流量将网格划分为低流量、中流量和高流量三类；`weekday_sin`、`weekday_cos`、`hour_sin` 和 `hour_cos` 用于表达星期和小时的周期性；`global_hour_norm` 用于保留全局连续时间信息。

## 样本构造

模型输入窗口长度为连续 168 小时，即过去 7 天的小时级流量和辅助特征。

预测目标为未来 24 小时的互联网流量变化趋势。

在数据划分上，项目采用基于空间隔离的划分策略，将不同网格划分到训练集、验证集和测试集，避免同一网格同时出现在不同数据集中，从而检验模型在未见过网格上的泛化能力。

## 模型结构

最终模型采用 TCN 结构，当前配置如下：

![TCN 模型网络结构拓扑图](tcn_paper_horizontal.png)

Temporal Blocks x 7

Channels: 7 -> 128 -> 128 -> 128 -> 128 -> 128 -> 128 -> 128

Kernel size K = 6

Dilation sequence d = [1, 2, 4, 8, 16, 32, 64]

每个 Temporal Block 内部包含两层带权重归一化的膨胀一维卷积，并通过 Chomp1d 保持因果卷积结构，同时使用 ReLU、Dropout 和残差连接增强模型表达能力与训练稳定性。

模型网络结构拓扑图位于：`tcn_paper_horizontal.png`。

## 主要文件

`code/yuchuli.py`：最终数据预处理脚本。

`code/tcn_new_fin_new.ipynb`：最终建模、训练、评估和可视化 notebook。

`data/Milano/basemap_3857.tif`：米兰区域离线地图底图。

`data/Milano/milan_grid.geojson`：米兰网格地理信息文件。

`origin/dataset_source.txt`：数据集下载地址和引用说明。

`tcn_paper_horizontal.png`：模型网络结构拓扑图。

## GitHub 上传说明

仓库已创建 `.gitignore`，用于排除原始数据、压缩包、中间样本、模型权重、训练结果、生成图片和缓存文件等大体积或本地生成内容。

因此，上传到 GitHub 时建议只保留代码、说明文件、必要的轻量地理文件和模型结构图。原始数据应由使用者根据数据集链接自行下载。

## 学习说明

本项目仅供学习与参考。鼓励并希望大家在理解思路和方法的基础上独立实现，而不是直接照搬代码或结果。
