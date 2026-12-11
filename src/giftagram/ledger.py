"""Append-only double-entry reward ledger (SQLite).

Every row moves value from one account to another, so the sum of all balances is always zero (trial balance).
Idempotency: each posting carries a unique key; replaying the same key is a no-op. Corrections are new reversing
rows, never edits. Amounts are stored in rupees (the budget unit) and in milligrams at the price used.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

WALLET = "wallet:marketing"
FUNDING = "equity:funding"
NON_NEGATIVE_PREFIXES = ("wallet:",)


class InsufficientFunds(Exception):
    pass


@dataclass(frozen=True)
class Balance:
    inr: float
    mg: float


class Ledger:
    def __init__(self, path: str = ":memory:") -> None:
        self.db = sqlite3.connect(path)
        self.db.execute(
            """CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                idem_key TEXT NOT NULL UNIQUE,
                ts TEXT NOT NULL,
                src TEXT NOT NULL,
                dst TEXT NOT NULL,
                inr REAL NOT NULL CHECK (inr > 0),
                mg REAL NOT NULL,
                memo TEXT NOT NULL DEFAULT ''
            )"""
        )
        self.db.execute("CREATE INDEX IF NOT EXISTS ix_src ON entries(src)")
        self.db.execute("CREATE INDEX IF NOT EXISTS ix_dst ON entries(dst)")

    # -- reads ---------------------------------------------------------------------------------
    def balance(self, account: str) -> Balance:
        inc = self.db.execute("SELECT COALESCE(SUM(inr),0), COALESCE(SUM(mg),0) FROM entries WHERE dst=?", (account,)).fetchone()
        out = self.db.execute("SELECT COALESCE(SUM(inr),0), COALESCE(SUM(mg),0) FROM entries WHERE src=?", (account,)).fetchone()
        return Balance(round(inc[0] - out[0], 6), round(inc[1] - out[1], 6))

    def has(self, idem_key: str) -> bool:
        return self.db.execute("SELECT 1 FROM entries WHERE idem_key=?", (idem_key,)).fetchone() is not None

    def trial_balance(self) -> float:
        """Sum of every account's derived balance. Always 0 for a well-formed ledger because each row has a source
        and a destination. This is a structural sanity check; it does NOT detect edited amounts (that would need
        a hash chain or external reconciliation against the gold partner)."""
        accounts = [r[0] for r in self.db.execute("SELECT src FROM entries UNION SELECT dst FROM entries")]
        return round(sum(self.balance(a).inr for a in accounts), 6)

    def accounts_with_prefix(self, prefix: str) -> list[str]:
        q = "SELECT DISTINCT src FROM entries WHERE src LIKE ? UNION SELECT DISTINCT dst FROM entries WHERE dst LIKE ?"
        return [r[0] for r in self.db.execute(q, (prefix + "%", prefix + "%"))]

    def total_mg(self, src: str = WALLET, dst_prefix: str = "user:") -> float:
        """Net milligrams moved from `src` into accounts under `dst_prefix` (reversals net out)."""
        out = self.db.execute("SELECT COALESCE(SUM(mg),0) FROM entries WHERE src=? AND dst LIKE ?", (src, dst_prefix + "%")).fetchone()[0]
        back = self.db.execute("SELECT COALESCE(SUM(mg),0) FROM entries WHERE dst=? AND src LIKE ?", (src, dst_prefix + "%")).fetchone()[0]
        return float(out - back)

    def total_moved(self, src: str, dst_prefix: str = "") -> float:
        return float(self.db.execute(
            "SELECT COALESCE(SUM(inr),0) FROM entries WHERE src=? AND dst LIKE ?", (src, dst_prefix + "%")).fetchone()[0])

    # -- writes --------------------------------------------------------------------------------
    def post(self, idem_key: str, ts: str, src: str, dst: str, inr: float, price_per_gram: float, memo: str = "") -> bool:
        """Move `inr` rupees of value src -> dst. Returns False (and does nothing) if idem_key was already posted."""
        if src == dst:
            raise ValueError("src and dst must differ")
        if inr <= 0 or price_per_gram <= 0:
            raise ValueError("amount and price must be positive")
        if self.has(idem_key):
            return False
        if src.startswith(NON_NEGATIVE_PREFIXES) and self.balance(src).inr + 1e-9 < inr:
            raise InsufficientFunds(f"{src} has {self.balance(src).inr}, needs {inr}")
        mg = inr / price_per_gram * 1000.0
        self.db.execute(
            "INSERT INTO entries(idem_key, ts, src, dst, inr, mg, memo) VALUES (?,?,?,?,?,?,?)",
            (idem_key, ts, src, dst, inr, mg, memo),
        )
        self.db.commit()
        return True

    def fund_wallet(self, inr: float, ts: str, price_per_gram: float, key: str = "fund:initial") -> bool:
        return self.post(key, ts, FUNDING, WALLET, inr, price_per_gram, "wallet funding")

    def reverse(self, original_key: str, reversal_key: str, ts: str, memo: str = "reversal") -> bool:
        """Post the exact opposite of an earlier entry (clawback). Idempotent on reversal_key."""
        if self.has(reversal_key):
            return False
        row = self.db.execute("SELECT src, dst, inr, mg FROM entries WHERE idem_key=?", (original_key,)).fetchone()
        if row is None:
            raise KeyError(original_key)
        src, dst, inr, mg = row
        self.db.execute(
            "INSERT INTO entries(idem_key, ts, src, dst, inr, mg, memo) VALUES (?,?,?,?,?,?,?)",
            (reversal_key, ts, dst, src, inr, mg, f"{memo} of {original_key}"),
        )
        self.db.commit()
        return True
