"""
Milano 网络数据预处理：从原始 txt 直接生成全局小时级 Internet 流量数据。

输入: data/Milano/original 下的 sms-call-internet-mi-*.txt
  原始列: gridID, timeInterval, countryCode, smsIn, smsOut, callIn, callOut, internet
输出: data/Milano/internet 下按日的 csv
  输出列: gridID, timeInterval(全局连续小时索引), internet

处理流程:
  1. 提取 gridID、timeInterval、internet 三列
  2. 将缺失的 internet 视为无网络活动，置为 0
  3. 将 timeInterval（Unix 毫秒时间戳）转换为全局连续小时索引（以数据集最早小时为 0）
  4. 按 (gridID, timeInterval) 聚合，internet 求和
"""

import os
import glob
import concurrent.futures

import pandas as pd


base_dir = os.path.dirname(os.path.abspath(__file__))
input_dir = os.path.join(base_dir, "..", "data", "Milano", "original")
output_dir = os.path.join(base_dir, "..", "data", "Milano", "internet")

os.makedirs(output_dir, exist_ok=True)

_USE_IDX = [0, 1, 7]              # gridID, timeInterval, internet
_USE_NAMES = ["gridID", "timeInterval", "internet"]
_MS_PER_HOUR = 1000 * 60 * 60    # 毫秒/小时


def _min_time_in_file(txt_path: str) -> int:
    """返回单个文件内的最小 timeInterval 值（Unix 毫秒）。"""
    df = pd.read_csv(
        txt_path, sep="\t", header=None,
        usecols=[1], names=["t"],
        dtype={"t": "Int64"},
    )
    return int(df["t"].min())


def find_global_start_hour(txt_files: list) -> int:
    """扫描所有文件，返回最小 timeInterval 所属小时（Unix 小时）。"""
    global_min = min(_min_time_in_file(f) for f in txt_files)
    return int(global_min) // _MS_PER_HOUR


def process_file(args: tuple) -> None:
    txt_path, start_hour = args
    print(f"Processing {txt_path} ...")

    df = pd.read_csv(
        txt_path, sep="\t", header=None,
        usecols=_USE_IDX, names=_USE_NAMES,
    )

    df["timeInterval"] = pd.to_numeric(df["timeInterval"], errors="coerce")
    df["internet"] = pd.to_numeric(df["internet"], errors="coerce").fillna(0.0)
    df = df.dropna(subset=["gridID", "timeInterval"])

    # Unix 毫秒时间戳 → 全局连续小时索引（0 = 数据集第一个小时）
    df["timeInterval"] = (
        df["timeInterval"].astype("int64") // _MS_PER_HOUR - start_hour
    ).astype(int)

    # 按 (gridID, timeInterval) 合并，internet 求和（汇总所有国家）
    aggregated = df.groupby(
        ["gridID", "timeInterval"], as_index=False
    )["internet"].sum()

    out_name = (
        os.path.basename(txt_path)
        .replace("sms-call-internet-mi-", "internet-")
        .replace(".txt", ".csv")
    )
    out_path = os.path.join(output_dir, out_name)
    aggregated.to_csv(out_path, index=False)
    print(f"  Saved → {out_path}")


def main() -> None:
    print("Input dir :", input_dir)
    print("Output dir:", output_dir)

    txt_files = sorted(
        glob.glob(os.path.join(input_dir, "sms-call-internet-mi-*.txt"))
    )
    if not txt_files:
        print("No input files found.")
        return
    print(f"Found {len(txt_files)} files.")

    print("Scanning for global start time ...")
    start_hour = find_global_start_hour(txt_files)
    print(f"Global start hour (since Unix epoch): {start_hour}  →  output index starts at 0")

    max_workers = min(8, os.cpu_count() or 4)
    print(f"Processing with {max_workers} workers ...")
    args = [(f, start_hour) for f in txt_files]
    with concurrent.futures.ProcessPoolExecutor(max_workers=max_workers) as executor:
        list(executor.map(process_file, args))

    print("Done.")


if __name__ == "__main__":
    main()
