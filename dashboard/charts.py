"""
Plotly figure builders for the dashboard.

Colors come from a validated categorical palette with separate light and
dark steps. Series colors follow the entity (repository), never its rank,
so a repository keeps its color when filters change.
"""

import pandas as pd
import plotly.graph_objects as go


PALETTE = {
    "light": {
        "series": [
            "#257de0", "#f47230", "#00b894", "#f2a600",
            "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"
        ],
        "text_primary": "#191919",
        "text_secondary": "#666666",
        "grid": "#e7e7e7",
        "surface": "#ffffff",
    },
    "dark": {
        "series": [
            "#338ced", "#e76624", "#00a888", "#d28e05",
            "#e24d8b", "#0aac23", "#9887ef", "#eb6263"
        ],
        "text_primary": "#efefef",
        "text_secondary": "#9c9c9c",
        "grid": "#303030",
        "surface": "#191919",
    },
}

MAX_SERIES = len(PALETTE["light"]["series"])

FONT_FAMILY = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
)


def _colors(mode):
    return PALETTE["dark" if mode == "dark" else "light"]


def repository_colors(all_repository_ids, selected_ids=None, mode="light"):
    """
    Map repository_id -> color.

    When all tracked repositories fit in the palette, colors are assigned
    by the full list (sorted by id), so a repository keeps its color no
    matter what is selected. Otherwise only the selection is colored
    (callers cap the selection at MAX_SERIES).
    """

    series = _colors(mode)["series"]

    ids = sorted(all_repository_ids)

    if len(ids) > MAX_SERIES:
        ids = sorted(selected_ids or [])[:MAX_SERIES]

    return {
        repository_id: series[index]
        for index, repository_id in enumerate(ids)
    }


def _base_layout(fig, mode, height, show_legend=False):

    colors = _colors(mode)

    axis = dict(
        showline=False,
        zeroline=False,
        gridcolor=colors["grid"],
        gridwidth=1,
        tickfont=dict(color=colors["text_secondary"], size=12),
        title=dict(font=dict(color=colors["text_secondary"], size=12)),
        automargin=True,
    )

    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_FAMILY, color=colors["text_primary"]),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="left", x=0,
            font=dict(color=colors["text_secondary"], size=12),
        ),
        hoverlabel=dict(
            bgcolor=colors["surface"],
            bordercolor=colors["grid"],
            font=dict(color=colors["text_primary"], family=FONT_FAMILY),
        ),
        bargap=0.35,
        xaxis=axis,
        yaxis=axis,
    )

    return fig


def _bar_marker(color):
    # Rounded data-ends; bars are separated by the layout's bargap
    return dict(color=color, cornerradius=4)


def monthly_commits_chart(monthly_df, mode="light", height=300):
    """Single-series column chart of commits per calendar month."""

    labels = pd.to_datetime(monthly_df["month"]).dt.strftime("%b %Y")

    fig = go.Figure(go.Bar(
        x=labels,
        y=monthly_df["commits"],
        marker=_bar_marker(_colors(mode)["series"][0]),
        hovertemplate="%{x}<br><b>%{y:,}</b> commits<extra></extra>",
    ))

    _base_layout(fig, mode, height)

    fig.update_xaxes(showgrid=False, type="category")
    fig.update_yaxes(title_text="Commits", rangemode="tozero")

    return fig


def weekday_commits_chart(weekday_df, mode="light", height=260):

    fig = go.Figure(go.Bar(
        x=weekday_df["weekday"].str[:3],
        y=weekday_df["commits"],
        customdata=weekday_df["weekday"],
        marker=_bar_marker(_colors(mode)["series"][0]),
        hovertemplate="%{customdata}<br><b>%{y:,}</b> commits<extra></extra>",
    ))

    _base_layout(fig, mode, height)

    fig.update_xaxes(showgrid=False, type="category")
    fig.update_yaxes(title_text="Commits", rangemode="tozero")

    return fig


def ranked_bar_chart(
    df,
    label_column,
    value_column,
    value_label,
    mode="light",
    share_column=None,
    color=None,
):
    """
    Horizontal ranked bars, largest at the top. Used for contributors
    and languages (preferred over pie/donut for comparing values).
    """

    df = df.sort_values(value_column, ascending=True)

    if share_column:
        customdata = df[share_column]
        hover = (
            "%{y}<br><b>%{x:,}</b> " + value_label
            + " (%{customdata:.1f}%)<extra></extra>"
        )
    else:
        customdata = None
        hover = "%{y}<br><b>%{x:,}</b> " + value_label + "<extra></extra>"

    fig = go.Figure(go.Bar(
        x=df[value_column],
        y=df[label_column].astype(str),
        orientation="h",
        customdata=customdata,
        marker=_bar_marker(color or _colors(mode)["series"][0]),
        hovertemplate=hover,
    ))

    _base_layout(fig, mode, height=max(160, 34 * len(df) + 40))

    fig.update_xaxes(title_text=value_label.capitalize(), rangemode="tozero")
    fig.update_yaxes(showgrid=False, type="category")

    return fig


def repository_metric_chart(
    compare_df, metric, metric_label, color_map, mode="light"
):
    """One measure across repositories, each bar in its entity color."""

    df = compare_df.sort_values(metric, ascending=True)

    colors = [
        color_map.get(repository_id, _colors(mode)["text_secondary"])
        for repository_id in df["repository_id"]
    ]

    fig = go.Figure(go.Bar(
        x=df[metric],
        y=df["repository_name"],
        orientation="h",
        marker=dict(cornerradius=4, color=colors),
        hovertemplate=(
            "%{y}<br><b>%{x:,}</b> " + metric_label + "<extra></extra>"
        ),
    ))

    _base_layout(fig, mode, height=max(160, 40 * len(df) + 40))

    fig.update_xaxes(title_text=metric_label.capitalize(), rangemode="tozero")
    fig.update_yaxes(showgrid=False, type="category")

    return fig


def commit_trend_chart(trend_df, names, color_map, mode="light", height=340):
    """
    Monthly commits per repository as lines (one series per repository).

    trend_df columns: repository_id, month, commits.
    names: repository_id -> display name.
    """

    fig = go.Figure()

    for repository_id, group in trend_df.groupby("repository_id", sort=True):

        name = names.get(repository_id, str(repository_id))

        fig.add_trace(go.Scatter(
            x=pd.to_datetime(group["month"]).dt.strftime("%b %Y"),
            y=group["commits"],
            mode="lines+markers",
            name=name,
            line=dict(color=color_map.get(repository_id), width=2),
            marker=dict(
                size=8,
                color=color_map.get(repository_id),
                line=dict(color=_colors(mode)["surface"], width=2),
            ),
            hovertemplate=(
                name + "<br>%{x}: <b>%{y:,}</b> commits<extra></extra>"
            ),
        ))

    _base_layout(
        fig, mode, height,
        show_legend=trend_df["repository_id"].nunique() > 1
    )

    fig.update_layout(hovermode="x unified")
    fig.update_xaxes(showgrid=False, type="category")
    fig.update_yaxes(title_text="Commits", rangemode="tozero")

    return fig
