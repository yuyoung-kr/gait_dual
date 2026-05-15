from pathlib import Path
from typing import Optional, Dict, Union
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ACC_L_COLS = ['imu_L_ax', 'imu_L_ay', 'imu_L_az']
GYRO_L_COLS = ['imu_L_gx', 'imu_L_gy', 'imu_L_gz']
ACC_R_COLS = ['imu_R_ax', 'imu_R_ay', 'imu_R_az']
GYRO_R_COLS = ['imu_R_gx', 'imu_R_gy', 'imu_R_gz']
FSR_COLS = ['fsr_L_heel', 'fsr_L_toe']
SYNC_COLS = ['imu_L_new', 'imu_R_new']
IDX_COLS = ['imu_L_idx', 'imu_R_idx']


def _axis_name(col: str) -> str:
    if col.endswith('_ax') or col.endswith('_gx'):
        return 'x'
    if col.endswith('_ay') or col.endswith('_gy'):
        return 'y'
    if col.endswith('_az') or col.endswith('_gz'):
        return 'z'
    return col


def choose_zoom_mask(df: pd.DataFrame, zoom_duration: Optional[float] = 120.0, zoom_start: Optional[float] = None) -> pd.Series:
    t_min = float(df['timestamp_s'].min())
    t_max = float(df['timestamp_s'].max())
    if zoom_duration is None:
        start = t_min if zoom_start is None else float(zoom_start)
    else:
        start = max(t_min, t_max - float(zoom_duration)) if zoom_start is None else float(zoom_start)
    end = t_max if zoom_duration is None else min(t_max, start + float(zoom_duration))
    return (df['timestamp_s'] >= start) & (df['timestamp_s'] <= end)


def plot_dual_imu_raw(
    df: pd.DataFrame,
    file_name: str = 'DUALMPU_V4_001.csv',
    zoom_duration: Optional[float] = 120.0,
    zoom_start: Optional[float] = None,
    event_labels: Optional[Dict[int, str]] = None,
) -> go.Figure:
    event_labels = event_labels or {1: 'START', 2: 'END'}
    mask = choose_zoom_mask(df, zoom_duration=zoom_duration, zoom_start=zoom_start)
    view = df.loc[mask].copy()
    if view.empty:
        raise ValueError('Zoom range produced empty data. Change ZOOM_START or ZOOM_DURATION.')

    t0 = float(view['timestamp_s'].min())
    t1 = float(view['timestamp_s'].max())

    fig = make_subplots(
        rows=7,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.025,
        row_heights=[0.16, 0.16, 0.16, 0.16, 0.13, 0.11, 0.12],
        subplot_titles=[
            '1 Left thigh IMU acceleration',
            '2 Left thigh IMU gyro',
            '3 Right thigh IMU acceleration',
            '4 Right thigh IMU gyro',
            '5 Left foot FSR heel/toe',
            '6 IMU packet update flags',
            '7 Event code markers',
        ],
    )

    colors = ['#1f77b4', '#d62728', '#2ca02c']
    for i, col in enumerate(ACC_L_COLS):
        fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view[col], name=f'L acc {_axis_name(col)}', line=dict(color=colors[i], width=1.5)), row=1, col=1)
    for i, col in enumerate(GYRO_L_COLS):
        fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view[col], name=f'L gyro {_axis_name(col)}', line=dict(color=colors[i], width=1.5)), row=2, col=1)
    for i, col in enumerate(ACC_R_COLS):
        fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view[col], name=f'R acc {_axis_name(col)}', line=dict(color=colors[i], width=1.5, dash='solid')), row=3, col=1)
    for i, col in enumerate(GYRO_R_COLS):
        fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view[col], name=f'R gyro {_axis_name(col)}', line=dict(color=colors[i], width=1.5, dash='solid')), row=4, col=1)

    fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view['fsr_L_heel'], name='L heel FSR', line=dict(width=1.5)), row=5, col=1)
    fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view['fsr_L_toe'], name='L toe FSR', line=dict(width=1.5)), row=5, col=1)

    fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view['imu_L_new'], name='imu_L_new', line=dict(width=1.2), mode='lines'), row=6, col=1)
    fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view['imu_R_new'] + 1.2, name='imu_R_new + 1.2', line=dict(width=1.2), mode='lines'), row=6, col=1)
    fig.update_yaxes(title_text='new flag', tickmode='array', tickvals=[0, 1, 1.2, 2.2], ticktext=['L 0', 'L 1', 'R 0', 'R 1'], row=6, col=1)

    events = view.loc[view['event_code'] != 0, ['timestamp_s', 'event_code']].copy()
    if not events.empty:
        events['label'] = events['event_code'].map(event_labels).fillna(events['event_code'].astype(str))
        fig.add_trace(
            go.Scatter(
                x=events['timestamp_s'],
                y=events['event_code'],
                mode='markers+text',
                text=events['label'],
                textposition='top center',
                cliponaxis=False,
                marker=dict(size=10, color=events['event_code'], colorscale='Viridis', showscale=False),
                name='event_code',
            ),
            row=7,
            col=1,
        )
    else:
        fig.add_trace(go.Scatter(x=[], y=[], mode='markers', name='event_code'), row=7, col=1)

    fig.update_yaxes(title_text='g', row=1, col=1)
    fig.update_yaxes(title_text='deg/s', row=2, col=1)
    fig.update_yaxes(title_text='g', row=3, col=1)
    fig.update_yaxes(title_text='deg/s', row=4, col=1)
    fig.update_yaxes(title_text='ADC', row=5, col=1)
    fig.update_yaxes(title_text='event', row=7, col=1)

    dtick = 1 if (t1 - t0) <= 30 else 2 if (t1 - t0) <= 180 else 10
    fig.update_xaxes(title_text='Time (s)', tickmode='linear', dtick=dtick, tickformat='.1f', showgrid=True, gridcolor='lightgray', row=7, col=1)
    for r in range(1, 7):
        fig.update_xaxes(showticklabels=False, row=r, col=1)

    title = f'Dual thigh IMU raw data inspection - {file_name} | {t0:.1f}-{t1:.1f}s'
    fig.update_layout(
        title_text=title,
        height=1250,
        template='plotly_white',
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.01, xanchor='left', x=0.0),
        margin=dict(l=70, r=30, t=130, b=60),
    )
    return fig


def plot_imu_indices(df: pd.DataFrame, file_name: str = 'DUALMPU_V4_001.csv', zoom_duration: Optional[float] = 120.0, zoom_start: Optional[float] = None) -> go.Figure:
    mask = choose_zoom_mask(df, zoom_duration=zoom_duration, zoom_start=zoom_start)
    view = df.loc[mask].copy()
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06, subplot_titles=['IMU packet indices', 'Index difference L - R'])
    fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view['imu_L_idx'], name='imu_L_idx', line=dict(width=1.5)), row=1, col=1)
    fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view['imu_R_idx'], name='imu_R_idx', line=dict(width=1.5)), row=1, col=1)
    fig.add_trace(go.Scatter(x=view['timestamp_s'], y=view['imu_L_idx'] - view['imu_R_idx'], name='idx diff', line=dict(width=1.5)), row=2, col=1)
    fig.update_xaxes(title_text='Time (s)', row=2, col=1)
    fig.update_yaxes(title_text='index', row=1, col=1)
    fig.update_yaxes(title_text='L - R', row=2, col=1)
    fig.update_layout(title_text=f'Dual IMU packet index check - {file_name}', height=650, template='plotly_white', hovermode='x unified')
    return fig


def save_html(fig: go.Figure, output_path: Union[str, Path]) -> Path:
    output_path = Path(output_path).expanduser()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(output_path)
    return output_path
