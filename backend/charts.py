import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Any

# Common Styling Config
PLOT_FONT = {"family": "Outfit, Inter, sans-serif", "size": 12, "color": "#f8fafc"}

def get_theme_colors() -> Dict[str, str]:
    """SaaS Dark Glass Theme Color Tokens."""
    return {
        "text": "#94a3b8",      # Slate 400
        "text_bright": "#f8fafc", # Slate 50
        "grid": "rgba(255, 255, 255, 0.06)",
        "primary": "#6366f1",    # Indigo 500
        "secondary": "#8b5cf6",  # Violet 500
        "accent": "#d946ef",     # Pink 500
        "matched": "#10b981",    # Emerald 500
        "missing": "#f43f5e",    # Rose 500
        "cyan": "#06b6d4",       # Cyan 500
        "bg_glass": "rgba(15, 17, 30, 0.45)"
    }

def create_gauge_chart(score: float, title: str = "Overall Match") -> go.Figure:
    """Create a premium, glowing dial gauge chart for matching scores."""
    colors = get_theme_colors()
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={'text': title, 'font': {'size': 16, 'color': colors["text_bright"], 'family': "Outfit"}},
        number={'font': {'size': 44, 'color': colors["cyan"], 'family': "Outfit"}, 'suffix': "%"},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': colors["text"], 'ticklen': 4},
            'bar': {'color': colors["primary"], 'thickness': 0.25},
            'bgcolor': "rgba(255, 255, 255, 0.03)",
            'borderwidth': 1,
            'bordercolor': colors["grid"],
            'steps': [
                {'range': [0, 50], 'color': 'rgba(244, 63, 94, 0.05)'},
                {'range': [50, 75], 'color': 'rgba(245, 158, 11, 0.05)'},
                {'range': [75, 100], 'color': 'rgba(16, 185, 129, 0.05)'}
            ],
            'threshold': {
                'line': {'color': colors["accent"], 'width': 3},
                'thickness': 0.75,
                'value': score
            }
        }
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=25, r=25, t=50, b=25),
        height=200
    )
    return fig

def create_skills_bar_chart(matched_count: int, missing_count: int) -> go.Figure:
    """Create a vertical glowing bar chart comparing matched vs missing counts."""
    colors = get_theme_colors()
    
    categories = ['Matched Skills', 'Missing Skills']
    counts = [matched_count, missing_count]
    bar_colors = [colors["matched"], colors["missing"]]

    # Glowing border effect using line dictionary
    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=counts,
            marker=dict(
                color=bar_colors,
                line=dict(color=bar_colors, width=1.5)
            ),
            opacity=0.85,
            width=0.45,
            text=counts,
            textposition='auto',
            textfont=dict(family="Outfit", size=14, color="#ffffff")
        )
    ])

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=40, b=20),
        height=200,
        xaxis=dict(
            tickfont=dict(color=colors["text_bright"], family="Outfit", size=11),
            showgrid=False
        ),
        yaxis=dict(
            title=dict(text="Total Count", font=dict(color=colors["text"], family="Outfit", size=11)),
            tickfont=dict(color=colors["text"]),
            gridcolor=colors["grid"],
            showgrid=True
        )
    )
    return fig

def create_radar_chart(metrics: Dict[str, float]) -> go.Figure:
    """Create an interactive neon radar chart mapping alignment attributes."""
    colors = get_theme_colors()
    
    categories = list(metrics.keys())
    values = list(metrics.values())
    
    # Connect radar endpoints
    categories.append(categories[0])
    values.append(values[0])

    fig = go.Figure(data=go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        fillcolor='rgba(99, 102, 241, 0.12)',
        line=dict(color=colors["primary"], width=2.5),
        marker=dict(color=colors["cyan"], size=7, symbol="circle")
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor=colors["grid"],
                linecolor=colors["grid"],
                tickfont=dict(color=colors["text"], size=9, family="Inter")
            ),
            angularaxis=dict(
                gridcolor=colors["grid"],
                linecolor=colors["grid"],
                tickfont=dict(color=colors["text_bright"], family="Outfit", size=11)
            ),
            bgcolor="rgba(0,0,0,0)"
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=45, r=45, t=35, b=35),
        height=210
    )
    return fig

def create_score_distribution_chart(scores: List[float]) -> go.Figure:
    """Create a dark glowing histogram mapping the distribution of candidate match scores."""
    colors = get_theme_colors()
    
    fig = go.Figure(data=[
        go.Histogram(
            x=scores,
            xbins=dict(start=0, end=100, size=10),
            marker=dict(
                color=colors["primary"],
                line=dict(color=colors["cyan"], width=1)
            ),
            opacity=0.75
        )
    ])

    fig.update_layout(
        title={
            'text': "Candidate Score Distribution",
            'font': {'size': 16, 'color': colors["text_bright"], 'family': "Outfit"}
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            title=dict(text="Score Bracket", font=dict(color=colors["text"], family="Outfit")),
            tickfont=dict(color=colors["text"]),
            gridcolor=colors["grid"],
            range=[0, 100]
        ),
        yaxis=dict(
            title=dict(text="Candidate Volume", font=dict(color=colors["text"], family="Outfit")),
            tickfont=dict(color=colors["text"]),
            gridcolor=colors["grid"]
        ),
        margin=dict(l=40, r=20, t=55, b=45),
        height=280
    )
    return fig

def create_recommendation_pie_chart(rec_dist: Dict[str, int]) -> go.Figure:
    """Create a donut chart displaying recommendations, styled with glowing borders."""
    colors = get_theme_colors()
    
    labels = list(rec_dist.keys())
    values = list(rec_dist.values())
    
    rec_colors = {
        "Strong Hire": colors["matched"],
        "Hire": colors["cyan"],
        "Consider": colors["cyan"],
        "No Hire": colors["missing"]
    }
    
    marker_colors = [rec_colors.get(label, colors["primary"]) for label in labels]

    fig = go.Figure(data=[
        go.Pie(
            labels=labels,
            values=values,
            hole=0.45,
            marker=dict(colors=marker_colors, line=dict(color="#070913", width=2)),
            textinfo='percent+label',
            textfont=dict(family="Outfit", size=11, color="#ffffff"),
            insidetextorientation='horizontal'
        )
    ])

    fig.update_layout(
        title={
            'text': "Recommendation Breakdown",
            'font': {'size': 16, 'color': colors["text_bright"], 'family': "Outfit"}
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(l=20, r=20, t=55, b=40),
        height=280
    )
    return fig

def create_skills_frequency_chart(skills_data: Dict[str, int], title: str, is_matched: bool = True) -> go.Figure:
    """Create a horizontal glowing bar chart ranking skill keyword occurrence frequencies."""
    colors = get_theme_colors()
    
    sorted_skills = sorted(skills_data.items(), key=lambda x: x[1], reverse=True)[:10]
    if not sorted_skills:
        fig = go.Figure()
        fig.update_layout(
            title=title,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=280
        )
        return fig
        
    skills = [item[0] for item in sorted_skills]
    counts = [item[1] for item in sorted_skills]
    
    bar_color = colors["matched"] if is_matched else colors["missing"]

    fig = go.Figure(data=[
        go.Bar(
            y=skills,
            x=counts,
            orientation='h',
            marker=dict(
                color=bar_color,
                line=dict(color=bar_color, width=1)
            ),
            opacity=0.8,
            text=counts,
            textposition='auto',
            textfont=dict(family="Outfit", size=10, color="#ffffff"),
        )
    ])

    fig.update_layout(
        title={
            'text': title,
            'font': {'size': 16, 'color': colors["text_bright"], 'family': "Outfit"}
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            title=dict(text="Candidate Mentions", font=dict(color=colors["text"], family="Outfit")),
            tickfont=dict(color=colors["text"]),
            gridcolor=colors["grid"]
        ),
        yaxis=dict(
            tickfont=dict(color=colors["text_bright"], family="Outfit", size=11),
            autorange="reversed"
        ),
        margin=dict(l=110, r=20, t=55, b=45),
        height=280
    )
    return fig
