-- Global Investment OS SQLite schema (Phase 1)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    publisher TEXT NOT NULL,
    url TEXT NOT NULL,
    published_on TEXT NOT NULL,
    data_period TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    claim_type TEXT NOT NULL CHECK (claim_type IN ('fact','forecast','opinion','inference')),
    notes TEXT
);

CREATE TABLE IF NOT EXISTS macro_indicators (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    region TEXT NOT NULL,
    unit TEXT,
    frequency TEXT,
    source_id INTEGER REFERENCES sources(id),
    UNIQUE(code, region)
);

CREATE TABLE IF NOT EXISTS macro_observations (
    id INTEGER PRIMARY KEY,
    indicator_id INTEGER NOT NULL REFERENCES macro_indicators(id),
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    value REAL NOT NULL,
    vintage_date TEXT NOT NULL,
    source_id INTEGER REFERENCES sources(id),
    UNIQUE(indicator_id, period_start, period_end, vintage_date)
);

CREATE TABLE IF NOT EXISTS securities (
    id INTEGER PRIMARY KEY,
    symbol TEXT NOT NULL,
    name TEXT NOT NULL,
    market TEXT NOT NULL,
    currency TEXT NOT NULL,
    sector TEXT,
    security_type TEXT NOT NULL DEFAULT 'stock',
    status TEXT NOT NULL DEFAULT 'candidate',
    UNIQUE(symbol, market)
);

CREATE TABLE IF NOT EXISTS prices (
    security_id INTEGER NOT NULL REFERENCES securities(id),
    trade_date TEXT NOT NULL,
    open REAL, high REAL, low REAL, close REAL,
    adjusted_close REAL,
    volume REAL,
    currency TEXT NOT NULL,
    source_id INTEGER REFERENCES sources(id),
    PRIMARY KEY (security_id, trade_date)
);

CREATE TABLE IF NOT EXISTS financial_line_items (
    id INTEGER PRIMARY KEY,
    security_id INTEGER NOT NULL REFERENCES securities(id),
    statement TEXT NOT NULL CHECK (statement IN ('income','balance','cashflow')),
    item_code TEXT NOT NULL,
    period_end TEXT NOT NULL,
    fiscal_period TEXT,
    value REAL NOT NULL,
    currency TEXT NOT NULL,
    restated INTEGER NOT NULL DEFAULT 0,
    source_id INTEGER REFERENCES sources(id),
    UNIQUE(security_id, statement, item_code, period_end, restated)
);

CREATE TABLE IF NOT EXISTS company_research (
    id INTEGER PRIMARY KEY,
    security_id INTEGER NOT NULL REFERENCES securities(id),
    as_of TEXT NOT NULL,
    business_model TEXT,
    moat TEXT,
    management_assessment TEXT,
    valuation_summary TEXT,
    margin_of_safety REAL,
    risks TEXT,
    counter_evidence TEXT,
    status TEXT NOT NULL DEFAULT 'researching'
);

CREATE TABLE IF NOT EXISTS investor_profiles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    philosophy TEXT,
    selection_criteria TEXT,
    valuation_method TEXT,
    position_sizing TEXT,
    risk_control TEXT,
    failure_cases TEXT,
    evidence_notes TEXT
);

CREATE TABLE IF NOT EXISTS fx_rates (
    rate_date TEXT NOT NULL,
    base_currency TEXT NOT NULL,
    quote_currency TEXT NOT NULL,
    rate REAL NOT NULL,
    source_id INTEGER REFERENCES sources(id),
    PRIMARY KEY (rate_date, base_currency, quote_currency)
);

CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY,
    label TEXT NOT NULL UNIQUE,
    market TEXT,
    base_currency TEXT NOT NULL DEFAULT 'CNY'
);

CREATE TABLE IF NOT EXISTS holdings (
    id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    security_id INTEGER NOT NULL REFERENCES securities(id),
    as_of TEXT NOT NULL,
    quantity REAL NOT NULL,
    average_cost REAL,
    currency TEXT NOT NULL,
    UNIQUE(account_id, security_id, as_of)
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    security_id INTEGER REFERENCES securities(id),
    traded_at TEXT NOT NULL,
    side TEXT NOT NULL,
    quantity REAL,
    price REAL,
    fees REAL NOT NULL DEFAULT 0,
    taxes REAL NOT NULL DEFAULT 0,
    currency TEXT NOT NULL,
    fx_to_base REAL,
    decision_id INTEGER REFERENCES decisions(id),
    notes TEXT
);

CREATE TABLE IF NOT EXISTS option_contracts (
    id INTEGER PRIMARY KEY,
    underlying_id INTEGER REFERENCES securities(id),
    option_type TEXT NOT NULL CHECK (option_type IN ('call','put')),
    strike REAL NOT NULL,
    expiry TEXT NOT NULL,
    multiplier REAL NOT NULL DEFAULT 100,
    currency TEXT NOT NULL,
    UNIQUE(underlying_id, option_type, strike, expiry)
);

CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    security_id INTEGER REFERENCES securities(id),
    what TEXT NOT NULL,
    why TEXT NOT NULL,
    price_rule TEXT NOT NULL,
    position_size TEXT NOT NULL,
    exit_rule TEXT NOT NULL,
    risks TEXT NOT NULL,
    counter_evidence TEXT NOT NULL,
    review_date TEXT NOT NULL,
    owner_confirmed INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS backtest_runs (
    id INTEGER PRIMARY KEY,
    strategy_name TEXT NOT NULL,
    strategy_version TEXT NOT NULL,
    run_at TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    universe_description TEXT NOT NULL,
    assumptions TEXT NOT NULL,
    metrics_json TEXT NOT NULL,
    data_vintage TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS research_notes (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    center TEXT NOT NULL,
    title TEXT NOT NULL,
    body_markdown TEXT NOT NULL,
    source_id INTEGER REFERENCES sources(id)
);
