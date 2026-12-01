import pandas as pd

from dashboard import charts


def test_repository_colors_follow_entity_not_selection():
    all_ids = [3, 1, 2]

    full = charts.repository_colors(all_ids)
    partial = charts.repository_colors(all_ids, selected_ids=[2, 3])

    # Same repository keeps its color whatever is selected
    assert full[2] == partial[2]
    assert full[3] == partial[3]
    assert full[1] == charts.PALETTE["light"]["series"][0]


def test_repository_colors_beyond_palette_use_selection():
    all_ids = list(range(1, 12))

    result = charts.repository_colors(all_ids, selected_ids=[11, 5])

    assert list(result) == [5, 11]


def test_repository_colors_dark_mode_uses_dark_steps():
    result = charts.repository_colors([1], mode="dark")

    assert result[1] == charts.PALETTE["dark"]["series"][0]


def test_monthly_commits_chart():
    df = pd.DataFrame({"month": ["2026-11", "2026-12"], "commits": [4, 0]})

    fig = charts.monthly_commits_chart(df)

    assert list(fig.data[0].x) == ["Nov 2026", "Dec 2026"]
    assert list(fig.data[0].y) == [4, 0]
    assert fig.layout.showlegend is False


def test_ranked_bar_chart_puts_largest_on_top():
    df = pd.DataFrame({
        "username": ["a", "b", "c"],
        "contributions": [50, 10, 30],
        "share": [55.6, 11.1, 33.3],
    })

    fig = charts.ranked_bar_chart(
        df, "username", "contributions", "contributions",
        share_column="share"
    )

    # Plotly draws horizontal categories bottom-up
    assert list(fig.data[0].y) == ["b", "c", "a"]
    assert list(fig.data[0].customdata) == [11.1, 33.3, 55.6]


def test_commit_trend_chart_one_trace_per_repository():
    trend = pd.DataFrame({
        "repository_id": [1, 1, 2, 2],
        "month": ["2026-11", "2026-12"] * 2,
        "commits": [1, 2, 3, 4],
    })
    colors = {1: "#111111", 2: "#222222"}

    fig = charts.commit_trend_chart(trend, {1: "one", 2: "two"}, colors)

    assert [trace.name for trace in fig.data] == ["one", "two"]
    assert [trace.line.color for trace in fig.data] == ["#111111", "#222222"]
    assert fig.layout.showlegend is True


def test_commit_trend_chart_single_repository_has_no_legend():
    trend = pd.DataFrame({
        "repository_id": [1], "month": ["2026-12"], "commits": [1]
    })

    fig = charts.commit_trend_chart(trend, {1: "one"}, {1: "#111111"})

    assert fig.layout.showlegend is False


def test_repository_metric_chart_colors_by_repository():
    df = pd.DataFrame({
        "repository_id": [1, 2],
        "repository_name": ["one", "two"],
        "stars": [5, 1],
    })

    fig = charts.repository_metric_chart(
        df, "stars", "stars", {1: "#111111", 2: "#222222"}
    )

    assert list(fig.data[0].y) == ["two", "one"]
    assert list(fig.data[0].marker.color) == ["#222222", "#111111"]
