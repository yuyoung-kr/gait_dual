# gait_dual raw data visualization

This project visualizes `DUALMPU_V4_001.csv` with dual thigh IMU raw channels, FSR channels, IMU update flags, packet indices, and event markers.

## Project structure

```text
gait_dual/
├── data/
│   └── DUALMPU_V4_001.csv
├── notebooks/
│   └── 00_dual_imu_raw_inspection.ipynb
├── output/
│   ├── DUALMPU_V4_001_raw_overview.html
│   └── DUALMPU_V4_001_index_check.html
├── src/
│   ├── config.py
│   ├── io_dual_imu.py
│   ├── plot_dual_imu.py
│   └── main_visualize.py
├── requirements.txt
└── README.md
```

## VS Code venv setup

```bash
cd /Users/Familypasocon/Projects/gait_dual
python3 -m venv view
source view/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name gait_dual_view --display-name "Python (gait_dual_view)"
```

In VS Code, select interpreter:

```text
/Users/Familypasocon/Projects/gait_dual/view/bin/python
```

## Run

```bash
cd /Users/Familypasocon/Projects/gait_dual
source view/bin/activate
python src/main_visualize.py
```

Show full recording instead of last 120 seconds:

```bash
python src/main_visualize.py --zoom-duration -1
```

Show a specific 30 second window:

```bash
python src/main_visualize.py --zoom-start 10 --zoom-duration 30
```
