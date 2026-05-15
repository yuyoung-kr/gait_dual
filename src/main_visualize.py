from pathlib import Path
import argparse

from config import FILE_PATH, OUTPUT_DIR, ZOOM_DURATION, ZOOM_START, EXPECTED_IMU_HZ, EVENT_LABELS
from io_dual_imu import load_dual_imu_csv, summarize_dual_imu, print_summary
from plot_dual_imu import plot_dual_imu_raw, plot_imu_indices, save_html


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Visualize dual thigh IMU raw data.')
    parser.add_argument('--file', type=str, default=str(FILE_PATH), help='Path to DUALMPU csv file.')
    parser.add_argument('--output-dir', type=str, default=str(OUTPUT_DIR), help='Directory for html output.')
    parser.add_argument('--zoom-duration', type=float, default=ZOOM_DURATION, help='Seconds to show. Use -1 for full recording.')
    parser.add_argument('--zoom-start', type=float, default=ZOOM_START, help='Start time in seconds. Default shows last zoom-duration seconds.')
    parser.add_argument('--no-show', action='store_true', help='Save html without opening interactive browser window.')
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    file_path = Path(args.file).expanduser()
    output_dir = Path(args.output_dir).expanduser()
    zoom_duration = None if args.zoom_duration is not None and args.zoom_duration < 0 else args.zoom_duration

    df = load_dual_imu_csv(file_path)
    summary = summarize_dual_imu(df, expected_imu_hz=EXPECTED_IMU_HZ)
    print_summary(summary)

    raw_fig = plot_dual_imu_raw(
        df,
        file_name=file_path.name,
        zoom_duration=zoom_duration,
        zoom_start=args.zoom_start,
        event_labels=EVENT_LABELS,
    )
    idx_fig = plot_imu_indices(
        df,
        file_name=file_path.name,
        zoom_duration=zoom_duration,
        zoom_start=args.zoom_start,
    )

    raw_html = save_html(raw_fig, output_dir / f'{file_path.stem}_raw_overview.html')
    idx_html = save_html(idx_fig, output_dir / f'{file_path.stem}_index_check.html')
    print(f'Saved: {raw_html}')
    print(f'Saved: {idx_html}')

    if not args.no_show:
        raw_fig.show()
        idx_fig.show()


if __name__ == '__main__':
    main()
