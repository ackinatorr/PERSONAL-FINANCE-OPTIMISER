# Personal Finance Optimiser Engine

A mathematical optimization and simulation engine that dynamically balances savings, investments, debt repayment, emergency reserves, and financial goals.

## Core Features

- **Dynamic Allocation Engine:** Multi-objective LP (PuLP) optimization balancing risk-adjusted growth against financial liquidity across five branches — savings, investments, debt repayment, emergency reserves, and long-term goals.
- **High-Interest Debt Conflict Resolution:** Priority paydown algorithms eliminating guaranteed high-rate interest penalties.
- **Adaptive Emergency Reserve Tiering:** Multi-tier reserve strategies (Instant Cash vs. High-Yield Liquid Funds) with a 5%-of-surplus LP floor.
- **Scenario & Shock Testing:** Dynamic stress testing under income fluctuations, interest rate changes, and unexpected expense shocks (deep-copies profiles — never mutates live data).
- **TVM Wealth Projection:** Month-by-month compound-interest net-worth trajectory and per-asset projected balances.
- **Private SQLite Persistence:** Each persona's financials persist locally via SQLModel.

## Getting Started

```bash
# Clone the repository
git clone https://github.com/ackinatorr/PERSONAL-FINANCE-OPTIMISER.git
cd PERSONAL-FINANCE-OPTIMISER

# Create & activate virtual environment
python -m venv venv
source venv/bin/activate   # or .\venv\Scripts\activate on Windows

# Install dependencies
pip install -e .           # or: pip install numpy pandas scipy pulp matplotlib seaborn plotly pydantic sqlmodel streamlit fpdf2
```

## Usage

### Streamlit dashboard (interactive)

```bash
streamlit run app.py       # primary dashboard
streamlit run app_enhanced.py   # glassmorphism variant (fixed to use the real 5-branch engine)
```

### Headless CLI

Run the full LP + TVM pipeline from the terminal — handy for scripts, cron jobs, and CI:

```bash
python cli.py                        # all personas, human-readable
python cli.py --persona "Aarav"      # single persona
python cli.py --json                 # machine-readable JSON on stdout
python cli.py --unexpected-expense 3000   # apply a one-time expense shock
```

The `--json` flag keeps stdout clean (informational seeding messages go to stderr), so output is safe to pipe into `jq` or a cron logger.

### Programmatic pipeline

```bash
python main.py   # full pipeline: parse → optimize → stress-test → dashboard
```

## Architecture

```
models/           Pydantic + SQLModel data models
  profile.py      UserProfile / Goal schemas
  engine.py       OptimizationResult / AdvancedOptimizationResult
  projection.py   TVM future-value and wealth-projection engine
  database.py     SQLModel table definitions
utils/
  optimizer.py    5-branch PuLP LP solver + health-score heuristics
  scenarios.py    rate-hike / income-drop / expense-shock stress engine
  db_manager.py   private SQLite persistence layer
  visuals.py      Plotly dashboard (HTML output)
  pdf_generator.py PDF report generation (fpdf2)
app.py            Streamlit primary dashboard
app_enhanced.py   Streamlit glassmorphism dashboard
cli.py            Headless CLI runner
main.py           Console pipeline entry point
```

## Testing

The engine ships an offline test suite (no network, no external services):

```bash
pip install -e ".[dev]"
python -m pytest tests/
```

Coverage includes TVM formulas, LP feasibility and budget constraints, minimum-payment enforcement, emergency reserve floor, negative-surplus fallback, scenario deep-copy non-mutation, SQLite persistence round-trips, and the headless CLI.

## 🤝 Contributing

Contributions are welcome! Please check out [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to fork, develop, and submit pull requests.

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.