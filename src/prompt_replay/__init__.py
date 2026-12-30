"""Exact adaptive replay with finite prepaid response inventories.

Implements the exact Q=20, K=10 causal replay compiler, private archive reader,
independent rational verification suite, hard-budget converse checker, and
exact baseline comparators using only the Python standard library.
"""

from .allocation import (
    Archive,
    K,
    OPTIMAL_MEAN,
    Plan,
    Q,
    certified_cap,
    certified_initial,
    certified_study,
    load_certificate,
    unpack,
)
from .baselines import (
    BaselineRecord,
    ListArchive,
    ListReader,
    baseline_table,
    independent_linear_bounds,
    independent_minima,
    independent_schedule_bounds,
    list_coupling_price,
    rank_expected_purchases,
    rank_max_expected_purchases,
    return_expected_purchases,
    switch_certificate,
)
from .projection import RankPlan, RankReader, max_cdf, project
from .replay import Reader, decode, fixed_plan, open_session, purchase, seal
from .transport import NoFlow, Table, Urn, UrnReader, compile_table, flow
from .verification import (
    HARD_CAP_MEANS,
    exclude_cap_30,
    hard_cap_lower_bound,
    verify_hard_cap,
    verify_plan,
    verify_tail_bounds,
    verify_urn_table,
)

__all__ = [
    "Archive",
    "BaselineRecord",
    "HARD_CAP_MEANS",
    "K",
    "ListArchive",
    "ListReader",
    "NoFlow",
    "OPTIMAL_MEAN",
    "Plan",
    "Q",
    "RankPlan",
    "RankReader",
    "Reader",
    "Table",
    "Urn",
    "UrnReader",
    "baseline_table",
    "certified_cap",
    "certified_initial",
    "certified_study",
    "compile_table",
    "decode",
    "exclude_cap_30",
    "fixed_plan",
    "flow",
    "hard_cap_lower_bound",
    "independent_linear_bounds",
    "independent_minima",
    "independent_schedule_bounds",
    "list_coupling_price",
    "load_certificate",
    "max_cdf",
    "open_session",
    "project",
    "purchase",
    "rank_expected_purchases",
    "rank_max_expected_purchases",
    "return_expected_purchases",
    "seal",
    "switch_certificate",
    "unpack",
    "verify_hard_cap",
    "verify_plan",
    "verify_tail_bounds",
    "verify_urn_table",
]
