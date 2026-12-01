# -*- coding: utf-8 -*-
"""对公开参数表执行 12 项数据完整性检查。

说明：完整项目中另有依赖内部数据源的检查（共 34 项），不随本仓库提供；
这里只实现"仅凭公开参数表即可执行"的那部分。

用法: python scripts/verify.py     （全部通过时退出码 0）
"""
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "params_37_seed.csv"


def main() -> int:
    df = pd.read_csv(CSV)
    for c in ["Cp", "Fd", "Ns", "NsT", "r", "PoV", "Ph", "To"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    checks = []

    def chk(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    chk("01 行数为 37", len(df) == 37, f"n={len(df)}")
    chk("02 seed_id 唯一且连续", list(df["seed_id"]) == [f"seed{i:02d}" for i in range(1, 38)])
    chk("03 无完全重复行", not df.duplicated().any(), f"重复 {int(df.duplicated().sum())} 行")
    chk("04 Cp ∈ [0,1]", df["Cp"].between(0, 1).all())
    chk("05 Fd ∈ {0,1,2,3}", df["Fd"].dropna().isin([0, 1, 2, 3]).all())
    chk("06 Ns ∈ [-1,1]", df["Ns"].between(-1, 1).all())
    chk("07 NsT 为空或 ≥0", df["NsT"].dropna().ge(0).all(), f"缺失 {int(df['NsT'].isna().sum())} 行")
    chk("08 r ∈ [0.3,1.0]", df["r"].between(0.3, 1.0).all())
    chk("09 PoV ∈ [0,1]", df["PoV"].between(0, 1).all())
    chk("10 Ph ∈ [0,1]", df["Ph"].between(0, 1).all())
    chk("11 To ∈ {-1,0,1}", df["To"].dropna().isin([-1, 0, 1]).all())
    chk("12 r_status ∈ {measured, lower_bound}",
        set(df["r_status"].dropna().unique()) <= {"measured", "lower_bound"},
        str(sorted(set(df["r_status"].dropna().unique()))))

    width = max(len(n) for n, _, _ in checks)
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name.ljust(width)}  {detail}")
    bad = [n for n, ok, _ in checks if not ok]
    print(f"\n{len(checks) - len(bad)}/{len(checks)} 通过")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
