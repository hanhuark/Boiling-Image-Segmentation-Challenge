import pytest

from bis_challenge.aggregation import aggregate_domains, aggregate_images


def row(mode, fluid, domain, group, value):
    return dict(mode=mode, fluid=fluid, domain=domain, group=group, value=value)


def test_balancing_is_mode_then_fluid_then_domain_not_image_count():
    rows = [row("pool", "water", "p1", "a", 0.8)] * 10
    rows += [row("pool", "water", "p2", "a", 0.6), row("flow", "PF", "f1", "a", 0.4)]
    assert aggregate_images(rows, "value") == pytest.approx(0.55)


def test_image_metrics_first_average_within_run_then_runs():
    rows = [row("pool", "water", "p1", "long", 1)] * 10
    rows += [row("pool", "water", "p1", "short", 0), row("flow", "PF", "f1", "x", 0)]
    assert aggregate_images(rows, "value") == pytest.approx(0.25)


def test_fluid_balance_precedes_domain_count():
    rows = [row("pool", "water", "p1", "x", 1), row("pool", "water", "p2", "x", 1),
            row("pool", "HFE", "p3", "x", 0), row("flow", "PF", "f1", "x", 0)]
    assert aggregate_images(rows, "value") == pytest.approx(0.25)


def test_domain_ap_values_are_not_averaged_as_image_or_run_ap():
    rows = [row("pool", "water", "p1", "unused", 0.8), row("flow", "PF", "f1", "unused", 0.4)]
    assert aggregate_domains(rows, "value") == pytest.approx(0.6)


@pytest.mark.parametrize("rows", [[], [row("pool", "water", "p1", "x", 1)],
    [row("invalid", "water", "p1", "x", 1), row("flow", "PF", "f1", "x", 1)],
    [row("pool", "water", "p1", "x", float("nan")), row("flow", "PF", "f1", "x", 1)]])
def test_incomplete_or_invalid_macro_score_rejected(rows):
    with pytest.raises(ValueError):
        aggregate_images(rows, "value")


def test_duplicate_domain_ap_rows_rejected():
    rows = [row("pool", "water", "p1", "x", 1)] * 2 + [row("flow", "PF", "f1", "x", 1)]
    with pytest.raises(ValueError, match="duplicate"):
        aggregate_domains(rows, "value")
