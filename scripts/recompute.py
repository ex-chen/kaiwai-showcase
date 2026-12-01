# -*- coding: utf-8 -*-
"""从公开参数表重算派生坐标并输出描述统计。

说明：本脚本只重算公开参数表上可定义的量（θ = Cp×360、φ = Fd×60），
不重算依赖未公开内部数据的参数；这是"可复算"的公开子集，不是全链复现。

用法: python scripts/recompute.py
"""
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "params_37_seed.csv"
DST = ROOT / "data" / "derived_37.csv"
SUM = ROOT / "data" / "summary.txt"

NUM = ["Cp", "Fd", "Ns", "NsT", "r", "PoV", "Ph", "To"]


def main() -> None:
    df = pd.read_csv(SRC)
    for c in NUM:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df["theta_deg"] = (df["Cp"] * 360).round(2)      # θ = Cp × 360
    df["phi_deg"] = (df["Fd"] * 60).round(2)         # φ = Fd × 60
    df.to_csv(DST, index=False, encoding="utf-8")

    lines = [f"样本量 n = {len(df)}", ""]
    lines.append("== 参数描述统计 ==")
    lines.append(df[NUM].describe().T[["count", "mean", "std", "min", "max"]].round(4).to_string())
    lines.append("")
    rho = df[["Cp", "r"]].dropna().corr(method="spearman").iloc[0, 1]
    lines.append(f"== Spearman 相关 ==")
    lines.append(f"Cp（经典性） × r（半径）: rho = {rho:+.3f}   (n = {df[['Cp','r']].dropna().shape[0]})")
    lines.append("")
    lines.append("== 坐标 ==")
    lines.append(f"θ 取值数 = {df['theta_deg'].nunique()}   φ 取值数 = {df['phi_deg'].nunique()}")
    lines.append(f"r_status 分布: {df['r_status'].value_counts().to_dict()}")
    SUM.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\n已写出: {DST.name}, {SUM.name}")


if __name__ == "__main__":
    main()
