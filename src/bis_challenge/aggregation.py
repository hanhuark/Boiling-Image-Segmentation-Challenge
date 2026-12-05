"""The challenge estimand: equal modes, fluids, and imaging domains."""

from collections import defaultdict
from math import isfinite
from statistics import mean


def _keys(row: dict) -> tuple[str, str, str]:
    values = tuple(row.get(key) for key in ("mode", "fluid", "domain"))
    if any(not isinstance(value, str) or not value for value in values):
        raise ValueError("Every row needs nonempty mode, fluid, domain metadata")
    if values[0] not in {"pool", "flow"}:
        raise ValueError("Boiling mode must be pool or flow")
    return values


def _value(row: dict, metric: str) -> float:
    try:
        value = float(row[metric])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Missing/invalid numeric metric: {metric}") from exc
    if not isfinite(value):
        raise ValueError(f"Nonfinite metric cannot enter aggregation: {metric}")
    return value


def aggregate_domains(rows: list[dict], metric: str) -> float:
    """One numeric value per declared domain, including domain-pooled AP."""
    modes = defaultdict(lambda: defaultdict(list))
    seen = set()
    for row in rows:
        mode, fluid, domain = _keys(row)
        if (mode, fluid, domain) in seen:
            raise ValueError("duplicate domain score")
        seen.add((mode, fluid, domain))
        modes[mode][fluid].append(_value(row, metric))
    if set(modes) != {"pool", "flow"}:
        raise ValueError("A ranked aggregate requires both pool and flow domains")
    return float(mean(mean(mean(values) for values in fluids.values()) for fluids in modes.values()))


def aggregate_images(rows: list[dict], metric: str) -> float:
    """Average images within run, runs within domain, then fluids and modes."""
    domains = defaultdict(lambda: defaultdict(list))
    for row in rows:
        key = _keys(row)
        group = row.get("group")
        if not isinstance(group, str) or not group:
            raise ValueError("Image-level aggregation requires acquisition group metadata")
        domains[key][group].append(_value(row, metric))
    domain_rows = [dict(mode=k[0], fluid=k[1], domain=k[2], value=mean(mean(v) for v in groups.values()))
                   for k, groups in domains.items()]
    return aggregate_domains(domain_rows, "value")
