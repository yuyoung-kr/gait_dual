from pathlib import Path
from typing import Union
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    'imu_L_ax', 'imu_L_ay', 'imu_L_az', 'imu_L_gx', 'imu_L_gy', 'imu_L_gz',
    'imu_R_ax', 'imu_R_ay', 'imu_R_az', 'imu_R_gx', 'imu_R_gy', 'imu_R_gz',
    'fsr_L_heel', 'fsr_L_toe', 'timestamp_s', 'row_idx',
    'imu_L_idx', 'imu_R_idx', 'imu_L_new', 'imu_R_new', 'event_code',
]

NUMERIC_COLUMNS = REQUIRED_COLUMNS.copy()


def load_dual_imu_csv(file_path: Union[str, Path]) -> pd.DataFrame:
    file_path = Path(file_path).expanduser()
    if not file_path.exists():
        raise FileNotFoundError(f'CSV file not found: {file_path}')

    df = pd.read_csv(file_path, low_memory=False)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f'Missing required columns: {missing}\nActual columns: {list(df.columns)}')

    df = df[REQUIRED_COLUMNS].copy()
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    df = df.dropna(subset=['timestamp_s']).reset_index(drop=True)
    df['timestamp_s'] = df['timestamp_s'] - df['timestamp_s'].iloc[0]
    df['sample_dt_s'] = df['timestamp_s'].diff()
    df['imu_L_new'] = df['imu_L_new'].fillna(0).astype(int)
    df['imu_R_new'] = df['imu_R_new'].fillna(0).astype(int)
    df['event_code'] = df['event_code'].fillna(0).astype(int)
    return df


def estimate_hz_from_timestamp(timestamp: pd.Series) -> float:
    dt = timestamp.diff().dropna()
    dt = dt[(dt > 0) & np.isfinite(dt)]
    if len(dt) == 0:
        return float('nan')
    return float(1.0 / dt.median())


def summarize_dual_imu(df: pd.DataFrame, expected_imu_hz: float = 100.0) -> dict:
    duration = float(df['timestamp_s'].max() - df['timestamp_s'].min())
    row_hz = estimate_hz_from_timestamp(df['timestamp_s'])
    left_new_count = int(df['imu_L_new'].sum())
    right_new_count = int(df['imu_R_new'].sum())
    left_hz = left_new_count / duration if duration > 0 else float('nan')
    right_hz = right_new_count / duration if duration > 0 else float('nan')
    both_new_count = int(((df['imu_L_new'] == 1) & (df['imu_R_new'] == 1)).sum())
    event_rows = int((df['event_code'] != 0).sum())

    summary = {
        'rows': int(len(df)),
        'columns': int(df.shape[1]),
        'duration_s': duration,
        'timestamp_start_s': float(df['timestamp_s'].min()),
        'timestamp_end_s': float(df['timestamp_s'].max()),
        'row_loop_hz_median': row_hz,
        'imu_L_new_count': left_new_count,
        'imu_R_new_count': right_new_count,
        'imu_L_update_hz': left_hz,
        'imu_R_update_hz': right_hz,
        'both_imu_new_same_row_count': both_new_count,
        'event_rows': event_rows,
        'expected_imu_hz': expected_imu_hz,
    }
    return summary


def print_summary(summary: dict) -> None:
    print('Loading Data...')
    print(f"shape: {summary['rows']:,} rows x {summary['columns']} columns")
    print(f"timestamp: {summary['timestamp_start_s']:.3f} ~ {summary['timestamp_end_s']:.3f} s")
    print(f"duration: {summary['duration_s']:.3f} s")
    print(f"row loop median rate: {summary['row_loop_hz_median']:.2f} Hz")
    print(f"left IMU update rate from imu_L_new: {summary['imu_L_update_hz']:.2f} Hz ({summary['imu_L_new_count']:,} packets)")
    print(f"right IMU update rate from imu_R_new: {summary['imu_R_update_hz']:.2f} Hz ({summary['imu_R_new_count']:,} packets)")
    print(f"rows where both IMUs are new: {summary['both_imu_new_same_row_count']:,}")
    print(f"event rows: {summary['event_rows']:,}")
