# Reproducible Numerical Experiments

Each numerical study gets its own dated or numbered folder under `experiments/`:
```text
experiments/
└── 001_fibonacci_2x2_audit/
    ├── README.md        # Goal, exact CLI command, key findings & verdict
    ├── config.json      # Parameters, lattice size, RNG root seed
    ├── run.py           # Reproducible driver importing from lwqca
    ├── summary.json     # Lightweight verified numerical metrics (git-tracked)
    └── raw_data/        # (gitignored) Large matrices / raw Monte Carlo chains
```

## Reproducibility Contract
- Every committed result in `summary.json` MUST be reproducible from `uv run python experiments/<name>/run.py` with a fixed `SeedSequence`.
- Never hand-edit numbers in `summary.json` or paste unverified tables into `docs/` or `manuscripts/`.
- When an experiment verifies a claim in `docs/CLAIMS_LEDGER.md`, cite the exact experiment folder and commit hash.
