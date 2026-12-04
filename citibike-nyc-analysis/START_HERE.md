# Start here: Citi Bike project

This note is just for you. It's outside the repo folder, so it won't end up on GitHub.

## What's in the folder

`citibike-nyc-analysis/` is a complete, working project:

- a one-command pipeline that downloads the data, cleans it, runs 10 SQL analyses, makes charts, an interactive HTML dashboard and Tableau-ready files
- unit tests and a GitHub Actions workflow that runs them on every push (gives you the green "tests passing" badge)
- a README written like a portfolio case study, plus docs on cleaning decisions and building the Tableau dashboard

The code has been tested end to end, but **only on synthetic sample data**. Citi Bike's servers couldn't be reached from where it was built. Run it on the real data yourself (step 2), and fill in the README's findings with *your* numbers. Never use sample-mode output as a finding.

## Step 1: Set up (10 minutes)

```bash
cd citibike-nyc-analysis
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q                        # should say "4 passed"
python run_pipeline.py --sample  # quick test with fake data; open outputs/dashboard.html
```

## Step 2: Run on real data

```bash
python run_pipeline.py
```

This downloads Jan, Jun and Jul 2025 (a few GB) and takes several minutes. If a month fails to download, follow the instructions printed in the error message (download it by hand, then use `--skip-download`).

The sample run's outputs get overwritten by the real run. To be safe, delete `outputs/` and `data/raw/sample/` before the real run.

## Step 3: Make it yours

1. Open `outputs/tables/*.csv` and `outputs/dashboard.html`. Spend real time here, because this is where the analyst work actually happens.
2. In `README.md`, fill in the **Key findings** table and **Recommendations** with your real numbers. Delete the TODO lines.
3. Replace `YOUR-GITHUB-USERNAME` (2 places) and add your LinkedIn and email at the bottom.
4. Optional but strong: build the Tableau Public dashboard (`docs/tableau_dashboard_guide.md`) and paste its link in the README.

## Step 4: Push to GitHub

1. On github.com, click **New repository**, name it `citibike-nyc-analysis`, and make it **Public**. Don't add a README, .gitignore or license, because the project already has them.
2. In your terminal, from inside the project folder:

```bash
git init
git add .
git commit -m "Citi Bike demand and station-imbalance analysis"
git branch -M main
git remote add origin https://github.com/YOUR-GITHUB-USERNAME/citibike-nyc-analysis.git
git push -u origin main
```

The data files are git-ignored (they're too big for GitHub). The figures, tables and dashboard *are* committed so visitors can see results without running anything.

3. On the repo page, click the ⚙️ next to **About**. Add a one-line description and topics: `data-analysis`, `sql`, `python`, `tableau`, `nyc`, `citibike`.

## Step 5: Be ready to talk about it

Interviewers will ask about this project, so make sure you can explain without notes:

- **Each SQL file:** what question it answers, and why it uses a CTE, window function or FULL OUTER JOIN. (For example: why FULL OUTER JOIN in `04_station_net_flow.sql`? Because some stations have departures but no arrivals on a given day, and an inner join would drop them.)
- **Cleaning:** how many rows you dropped and why (`outputs/cleaning_log.csv`).
- **The rain comparison:** why it's done within each month (seasonality would otherwise exaggerate the effect).
- **Limitations:** truck rebalancing isn't in the data, and dockless e-bike trips are dropped.
- **What you'd do next:** forecast hourly demand per station, or add more months for trends.

Read through every file in `citibike/` and `sql/` and change anything you'd do differently. The project should feel like yours, because in the interview it is.
