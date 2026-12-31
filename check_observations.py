"""Can richer observations alone repair a routing problem? Reuse Appendix B.

Run python3 -B check_observations.py. Cases are labeled specifications,
not speakers. No inference or requests to users are involved.
"""
from itertools import combinations, product
import json
from check_icml import OPTIONS, count, enumerate_policies

PARTITIONS = ("000", "001", "010", "011", "012")
COSTS = ((0, 1, 1), (0, 1, 2))
CAPS = ((2, 2, 2), (0, 1, 2))


def main():
    rows = []
    for costs, caps in product(COSTS, CAPS):
        feasible = repairable = impossible = 0
        for kinds in product("-EL", repeat=3):
            links = dict(zip(combinations(range(3), 2), kinds))
            for allowed in product(OPTIONS, repeat=3):
                args = links, allowed, costs, caps
                # Even the artificial case ID cannot remove explicit links or caps.
                full = enumerate_policies("012", *args) > 0
                for obs in PARTITIONS:
                    available = count(obs, *args) > 0
                    assert available == (enumerate_policies(obs, *args) > 0)
                    if available:
                        assert full
                        feasible += 1
                    elif full:
                        repairable += 1
                    else:
                        impossible += 1
        rows.append(dict(costs=costs, caps=caps, feasible=feasible,
                         feasible_only_after_refinement=repairable,
                         infeasible_even_with_case_id=impossible))
    totals = {k: sum(row[k] for row in rows) for k in list(rows[0])[2:]}
    assert sum(totals.values()) == 185220
    print(json.dumps(dict(rows=rows, totals=totals), indent=2))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
