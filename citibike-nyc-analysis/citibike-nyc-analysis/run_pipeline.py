"""Run the full Citi Bike analysis pipeline.

Examples
--------
    python run_pipeline.py                          # default months (see citibike/config.py)
    python run_pipeline.py --months 202406 202407   # pick your own months
    python run_pipeline.py --skip-download          # reuse data already in data/raw/
    python run_pipeline.py --sample                 # synthetic data, to test the code end to end
"""
from __future__ import annotations

import argparse
import time

from citibike import analyze, clean, config, download, export_tableau, sample_data, visualize


def main() -> None:
    p = argparse.ArgumentParser(description="NYC Citi Bike demand & station-imbalance analysis")
    p.add_argument("--months", nargs="+", default=config.DEFAULT_MONTHS,
                   help="Months to analyze as YYYYMM (default: %(default)s)")
    p.add_argument("--skip-download", action="store_true", help="Use files already in data/raw/")
    p.add_argument("--sample", action="store_true", help="Generate and use SYNTHETIC test data")
    args = p.parse_args()

    t0 = time.time()
    if args.sample:
        print("*** SAMPLE MODE: synthetic data, results are NOT real findings ***")
        sample_data.generate()
    elif not args.skip_download:
        download.download_all(args.months)

    clean.run(args.months, sample=args.sample)
    analyze.run()
    visualize.run()
    export_tableau.run()
    print(f"\nDone in {time.time() - t0:.0f}s. Open outputs/dashboard.html to explore the results.")


if __name__ == "__main__":
    main()
