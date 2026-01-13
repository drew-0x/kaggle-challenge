# YouTube Trending Data Pipeline

Fetches YouTube trending video data from Kaggle, transforms it, and generates visualizations.

## Requirements

- Python 3.11+
- Kaggle API credentials

## Installation

```bash
uv sync
```

## Environment Variables

```bash
KAGGLE_USERNAME=your_username
KAGGLE_API_KEY=your_api_key
```

## Usage

Basic run:
```bash
python main.py
```

Specify country (default: GB):
```bash
python main.py -c US
```

Enable verbose logging:
```bash
python main.py -vb
```

Transform data only (skip plot generation):
```bash
python main.py --no-plot
```

Force re-download:
```bash
python main.py --no-cache
```

## Technical Highlights

- **Streaming downloads** - Large dataset files are downloaded in chunks for memory efficiency
- **Modular pipeline** - Clean separation between data fetching, transformation, and visualization stages
