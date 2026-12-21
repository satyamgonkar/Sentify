"""Matplotlib, Seaborn & WordCloud charts styled with Sentify's deck palette."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from wordcloud import WordCloud

from src.analyzer import AnalysisResult

NAVY = "#0B2239"
TEAL = "#14A098"
GREEN = "#1E9B55"
AMBER = "#E09F24"
RED = "#D64545"
MUTED = "#64748B"
BG = "#FFFFFF"


def _apply_clean_style(ax: plt.Axes) -> None:
    ax.set_facecolor(BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(colors=NAVY, labelsize=9)


def make_sentiment_donut(analysis: AnalysisResult) -> plt.Figure:
    """Donut chart showing Positive / Neutral / Negative share (%)."""
    fig, ax = plt.subplots(figsize=(4.8, 3.8), dpi=130)
    fig.patch.set_facecolor(BG)

    values = [analysis.positive_pct, analysis.neutral_pct, analysis.negative_pct]
    labels = ["Positive", "Neutral", "Negative"]
    colors = [GREEN, AMBER, RED]

    non_zero = [(v, l, c) for v, l, c in zip(values, labels, colors) if v > 0]
    wedges, _, autotexts = ax.pie(
        [x[0] for x in non_zero],
        colors=[x[2] for x in non_zero],
        startangle=90,
        counterclock=False,
        autopct=lambda pct: f"{pct:.0f}%" if pct >= 5 else "",
        pctdistance=0.76,
        wedgeprops={"width": 0.44, "edgecolor": BG, "linewidth": 2},
    )
    for text in autotexts:
        text.set_color("white")
        text.set_fontweight("bold")
        text.set_fontsize(10)

    ax.text(0, 0.05, f"{analysis.total_reviews}", ha="center", va="center", fontsize=18, fontweight="bold", color=NAVY)
    ax.text(0, -0.16, "reviews", ha="center", va="center", fontsize=9, color=MUTED)
    ax.set_title("Sentiment Share (%)", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax.legend(wedges, [x[1] for x in non_zero], loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=3, frameon=False, fontsize=9)
    fig.tight_layout()
    return fig


def make_rating_bar(analysis: AnalysisResult) -> plt.Figure:
    """Bar chart showing 1★ to 5★ percentage distribution."""
    fig, ax = plt.subplots(figsize=(5.0, 3.8), dpi=130)
    fig.patch.set_facecolor(BG)
    _apply_clean_style(ax)

    stars = ["1★", "2★", "3★", "4★", "5★"]
    pcts = [(analysis.rating_counts.get(s, 0) / max(1, analysis.total_reviews)) * 100.0 for s in range(1, 6)]
    bars = ax.bar(stars, pcts, color=TEAL, width=0.58, zorder=3)

    ax.set_ylim(0, max(pcts + [10]) * 1.2)
    ax.set_ylabel("Share (%)", fontsize=9, color=MUTED)
    ax.set_title("Rating Distribution (%)", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)

    for bar, pct in zip(bars, pcts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.2,
            f"{pct:.0f}%",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color=NAVY,
        )

    fig.tight_layout()
    return fig


def make_mismatch_heatmap(analysis: AnalysisResult) -> plt.Figure:
    """Heatmap of Star Rating (1–5) vs. VADER Text Sentiment."""
    fig, ax = plt.subplots(figsize=(5.0, 3.8), dpi=130)
    fig.patch.set_facecolor(BG)

    cols = ["Negative", "Neutral", "Positive"]
    matrix = pd.crosstab(analysis.df["rating"], analysis.df["sentiment"]).reindex(
        index=[5, 4, 3, 2, 1], columns=cols, fill_value=0
    )
    matrix.index = [f"{r}★" for r in matrix.index]

    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="YlGnBu",
        cbar=False,
        linewidths=1.5,
        linecolor=BG,
        annot_kws={"size": 10, "weight": "bold"},
        ax=ax,
    )
    ax.set_title("Star Rating vs. Text Sentiment", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax.set_xlabel("Detected Review Sentiment", fontsize=9, color=MUTED)
    ax.set_ylabel("Star Rating", fontsize=9, color=MUTED)
    ax.tick_params(colors=NAVY, labelsize=9)
    fig.tight_layout()
    return fig


def make_driver_chart(analysis: AnalysisResult) -> plt.Figure:
    """Horizontal bar chart of top dissatisfaction drivers in negative reviews."""
    fig, ax = plt.subplots(figsize=(5.2, 3.8), dpi=130)
    fig.patch.set_facecolor(BG)
    _apply_clean_style(ax)

    if analysis.driver_summary.empty:
        ax.text(0.5, 0.5, "No recurring complaint drivers detected", ha="center", va="center", color=MUTED, fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title("Top Complaint Drivers", fontsize=12, fontweight="bold", color=NAVY, pad=10)
        fig.tight_layout()
        return fig

    top_df = analysis.driver_summary.head(6).sort_values("count", ascending=True)
    bars = ax.barh(top_df["driver"], top_df["count"], color=RED, height=0.58, zorder=3)
    ax.set_xlim(0, max(top_df["count"].tolist() + [1]) * 1.25)
    ax.set_xlabel("Negative Review Mentions", fontsize=9, color=MUTED)
    ax.set_title("Top Complaint Drivers", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax.xaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)

    for bar, (_, row) in zip(bars, top_df.iterrows()):
        ax.text(
            bar.get_width() + 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{int(row['count'])} ({row['share_pct']:.0f}%)",
            va="center",
            ha="left",
            fontsize=8.5,
            fontweight="bold",
            color=NAVY,
        )

    fig.tight_layout()
    return fig


def make_wordcloud_figure(texts: list[str], title: str, colormap: str = "viridis") -> plt.Figure:
    """Generate a WordCloud figure, handling empty text gracefully."""
    fig, ax = plt.subplots(figsize=(5.2, 3.0), dpi=130)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    corpus = " ".join(t for t in texts if t and t.strip()).strip()
    if not corpus:
        ax.text(0.5, 0.5, "Not enough words for a word cloud", ha="center", va="center", color=MUTED, fontsize=10)
        ax.set_title(title, fontsize=11, fontweight="bold", color=NAVY, pad=6)
        fig.tight_layout()
        return fig

    wc = WordCloud(
        width=680,
        height=360,
        background_color="white",
        colormap=colormap,
        max_words=50,
        collocations=False,
        prefer_horizontal=0.9,
        random_state=42,
    ).generate(corpus)

    ax.imshow(wc, interpolation="bilinear")
    ax.set_title(title, fontsize=11, fontweight="bold", color=NAVY, pad=6)
    fig.tight_layout(pad=0.3)
    return fig
