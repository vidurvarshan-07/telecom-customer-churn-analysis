import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from dashboard.config import FEATURES, NAVY, TEAL, CORAL, SMALL_N, MIN_DISPLAY_N

STATUS_COLORS = {"Retained": TEAL, "Churned": CORAL}
MUTED = "#465D71"
GRID = "#E3EBF1"
COUNT_SCALE = [[0, "#F2F8F7"], [.45, "#82C6BB"], [1, "#08625D"]]
THEME = go.layout.Template(layout=dict(
    font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=13, color=NAVY),
    paper_bgcolor="white", plot_bgcolor="white",
    hoverlabel=dict(bgcolor=NAVY, bordercolor=NAVY, font=dict(color="white", size=13)),
    xaxis=dict(showgrid=False, zeroline=False, automargin=True, tickfont=dict(color=MUTED, size=11)),
    yaxis=dict(gridcolor=GRID, zeroline=False, automargin=True, tickfont=dict(color=MUTED, size=11)),
    colorway=[TEAL, CORAL, NAVY],
))


def style(fig):
    return fig.update_layout(template=THEME, height=320,
                             margin=dict(l=20, r=20, t=48, b=40), legend_title_text="")


def donut(retained, churned):
    fig = go.Figure(go.Pie(labels=["Retained", "Churned"], values=[retained, churned],
                           hole=.74, sort=False, marker=dict(colors=[TEAL, CORAL], line=dict(color="white", width=3)),
                           textinfo="none",
                           hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>"))
    fig.add_annotation(text=f"<b>{churned/(retained+churned):.1%}</b>", x=.5, y=.54,
                       showarrow=False, font=dict(size=33, color=NAVY))
    fig.add_annotation(text="observed churn", x=.5, y=.42, showarrow=False, font=dict(size=12, color=MUTED))
    fig.update_traces(labels=[f"Retained · {retained:,}", f"Churned · {churned:,}"],
                      hovertemplate="%{label}<br>%{percent} of selected customers<extra></extra>")
    return style(fig).update_layout(title="Customer outcomes",
                                    legend=dict(orientation="h", x=.5, xanchor="center", y=-.08))


def rates(summary, field, title, *, benchmark=None):
    fig = go.Figure()
    order = summary[field].astype(str).tolist()
    for label, mask, color in [
        ("Observed rate", summary.customers.ge(SMALL_N), TEAL),
        ("Small sample", summary.customers.between(MIN_DISPLAY_N, SMALL_N-1), CORAL),
    ]:
        rows = summary.loc[mask]
        fig.add_bar(name=label, x=rows[field].astype(str), y=rows.rate,
                    marker=dict(color=color, pattern_shape="/" if label == "Small sample" else ""),
                    customdata=rows[["churned", "customers"]].to_numpy(),
                    text=[f"{r:.2%}<br>n={n}" for r, n in zip(rows.rate, rows.customers)],
                    textposition="outside", cliponaxis=False,
                    hovertemplate="%{x} · " + label + "<br>%{y:.2%} observed churn"
                    "<br>%{customdata[0]:,} churned / %{customdata[1]:,} customers<extra></extra>")
    for group, count in zip(order, summary.customers):
        if count < MIN_DISPLAY_N:
            fig.add_annotation(x=group, y=.04, text=f"{'Hidden' if count else 'Empty'}<br>n={count}",
                               showarrow=False, yanchor="bottom")
    if benchmark is not None:
        fig.add_hline(y=benchmark, line_color=NAVY, line_dash="dot", layer="below")
    fig.update_traces(width=.54, textfont=dict(size=11, color=NAVY))
    return (style(fig).update_layout(title=title, barmode="overlay", showlegend=False)
            .update_xaxes(title=FEATURES.get(field, "Contract type"), type="category",
                          categoryorder="array", categoryarray=order)
            .update_yaxes(title="Observed churn", tickformat=".0%", range=[0, 1.24],
                          tickvals=[0, .25, .5, .75, 1]))


def distribution(values, field):
    if field == "support_calls":
        counts = values.value_counts().sort_index()
        centers, heights, widths = counts.index, counts.values, .72
        ranges = counts.index.astype(str)
    else:
        edges = np.unique(np.linspace(values.min(), values.max()+1, 16).astype(int))
        widths = np.diff(edges)
        centers = (edges[:-1]+edges[1:])/2
        heights, _ = np.histogram(values, bins=edges)
        ranges = [f"{a:,}" if b-a == 1 else f"{a:,}–{b-1:,}" for a, b in zip(edges[:-1], edges[1:])]
        widths = widths * .91
    fig = go.Figure(go.Bar(x=centers, y=heights, width=widths, customdata=ranges,
                           marker_color=TEAL, hovertemplate="%{customdata}<br>%{y:,} customers<extra></extra>"))
    fig.add_vline(x=values.median(), line_color=NAVY, line_width=2, line_dash="dot")
    return style(fig).update_layout(title=FEATURES[field], xaxis_title=FEATURES[field],
                                    yaxis_title="Customers")


def comparison(data, field):
    fig = go.Figure()
    for status, color in STATUS_COLORS.items():
        values = data.loc[data.Status.eq(status), field]
        if values.empty:
            continue
        low, q1, median, q3, high = values.quantile([0, .25, .5, .75, 1])
        fig.add_trace(go.Box(x=[status], name=status, q1=[q1], median=[median], q3=[q3],
                             lowerfence=[low], upperfence=[high], marker_color=color, boxpoints=False,
                             line=dict(color=color, width=2), fillcolor=color, opacity=.82,
                             text=[f"{status} · n={len(values)}"], hoverinfo="x+name+text+y"))
    return (style(fig).update_layout(title=FEATURES[field], showlegend=False)
            .update_xaxes(type="category", categoryorder="array", categoryarray=list(STATUS_COLORS))
            .update_yaxes(title=FEATURES[field]))


def relationship(data, x, y):
    def bins(field):
        values = data[field]
        if field == "support_calls" or values.nunique() == 1:
            return values.astype(str), sorted(values.unique().astype(str), key=int)
        edges = np.unique(np.linspace(values.min(), values.max()+1, 9).astype(int))
        labels = [str(a) if b-a == 1 else f"{a}–{b-1}" for a, b in zip(edges[:-1], edges[1:])]
        return pd.cut(values, edges, labels=labels, right=False), labels

    xb, xs = bins(x)
    yb, ys = bins(y)
    grids = []
    for status in STATUS_COLORS:
        mask = data.Status.eq(status)
        grids.append(pd.crosstab(yb[mask], xb[mask]).reindex(index=ys, columns=xs).fillna(0))
    fig = make_subplots(rows=2, cols=1, subplot_titles=list(STATUS_COLORS), shared_xaxes=True)
    for row, grid in enumerate(grids, 1):
        fig.add_trace(go.Heatmap(x=xs, y=ys, z=grid.to_numpy(), coloraxis="coloraxis", xgap=2, ygap=2,
                                 hovertemplate=f"{FEATURES[x]}: %{{x}}<br>{FEATURES[y]}: %{{y}}"
                                 "<br>%{z:,} customers<extra></extra>"), row=row, col=1)
    return (style(fig).update_layout(height=510, coloraxis=dict(colorscale=COUNT_SCALE, cmin=0,
            cmax=max(1, *(grid.to_numpy().max() for grid in grids)), colorbar=dict(title="Customers")))
            .update_xaxes(type="category", categoryorder="array", categoryarray=xs)
            .update_yaxes(type="category", title=FEATURES[y], categoryorder="array", categoryarray=ys, showgrid=False)
            .update_xaxes(title=FEATURES[x], row=2, col=1))


def heatmap(summary, y, x, title):
    indexed = summary.set_index([y, x])
    rates_grid = indexed.rate.unstack()
    counts = indexed.customers.unstack().reindex_like(rates_grid)
    flags = indexed.Sample.unstack().reindex_like(rates_grid)
    labels = [[f"{rate:.1%}{' *' if n < SMALL_N else ''}<br>n={n}" if pd.notna(rate) else f"{flag}<br>n={n}"
               for rate, n, flag in zip(rs, ns, fs)]
              for rs, ns, fs in zip(rates_grid.values, counts.values, flags.values)]
    xs, ys = rates_grid.columns.astype(str).tolist(), rates_grid.index.astype(str).tolist()
    fig = go.Figure(go.Heatmap(x=xs, y=ys, z=rates_grid.values, zmin=0, zmax=1, xgap=3, ygap=3,
                              colorscale=[[0, "#E5F3F0"], [.50, "#F7E5DE"], [.78, "#DF9290"], [1, "#A72D43"]],
                              customdata=np.dstack([np.asarray(labels), flags.to_numpy()]),
                              hovertemplate="%{x} · %{y}<br>%{customdata[0]}<br>%{customdata[1]}<extra></extra>",
                              colorbar=dict(tickformat=".0%")))
    for yi, row in enumerate(labels):
        for xi, label in enumerate(row):
            rate = rates_grid.iloc[yi, xi]
            fig.add_annotation(x=xs[xi], y=ys[yi], text=label, showarrow=False,
                               bgcolor="#EEF2F5" if pd.isna(rate) else None,
                               font=dict(color="white" if rate > .90 else NAVY, size=12))
    return style(fig).update_layout(title=title, height=430).update_yaxes(autorange="reversed", showgrid=False)
