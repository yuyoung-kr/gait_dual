from pathlib import Path

FILE_PATH = Path('/Users/Familypasocon/Projects/gait_dual/data/DUALMPU_V4_001.csv')
OUTPUT_DIR = Path('/Users/Familypasocon/Projects/gait_dual/output')

ZOOM_DURATION = 120.0
ZOOM_START = None
EXPECTED_IMU_HZ = 100.0
EVENT_LABELS = {
    1: 'START',
    2: 'END',
}
