# Business Data Formatter & Report Generator

Production-ready Streamlit application for uploading, validating, previewing, and processing business CSV/Excel files.

## Modules

### File Upload Module

Secure file upload with:

- CSV (`.csv`) and Excel (`.xlsx`) support
- File size, extension, and content signature validation
- Secure session-scoped storage
- Uploaded data preview in Streamlit
- Modular service-oriented architecture

### Data Cleaning Module

Reusable cleaning pipeline with:

- Duplicate and empty row removal
- Whitespace trim and column name normalization
- Missing value handling (auto / drop / fill / flag)
- Date standardization and numeric conversion
- Invalid record detection with structured logging

```python
from business_data_formatter.services.processing_service import ProcessingService
import pandas as pd

service = ProcessingService()
result = service.process(pd.read_csv("data.csv"))
cleaned_df = result.dataframe
```

See `docs/data_cleaning_module.md` for architecture and testing strategy.

### Chart Generation Engine

Automatic bar, pie, and line charts with PNG export:

```python
from pathlib import Path
from business_data_formatter.services.analysis_service import AnalysisService

result = AnalysisService().generate_charts(df, output_dir=Path("output/charts"))
zip_bytes = AnalysisService().export_charts_zip(result.artifacts)
```

See `docs/chart_engine.md` for selection rules and performance notes.

### PDF Report Generation

Multi-page ReportLab reports with cover, stats, charts, and recommendations:

```python
from business_data_formatter.services.report_service import ReportService

artifact = ReportService().build_report(
    cleaned_df,
    cleaning_result=cleaning,
    chart_result=charts,
    output_path=Path("output/data_report.pdf"),
)
```

See `docs/report_generation.md` for section details.

## Project Structure

```text
Business Data Formatter & Report Generator/
├── config/
│   └── settings.py
├── src/business_data_formatter/
│   ├── app/
│   │   ├── main.py
│   │   ├── session_manager.py
│   │   └── components/
│   ├── core/
│   ├── infrastructure/
│   ├── models/
│   ├── services/
│   └── utils/
├── tests/
└── output/
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Development (tests)
pip install -r requirements-dev.txt
```

Copy environment defaults if needed:

```bash
copy .env.example .env
```

## Run Streamlit App

```bash
streamlit run streamlit_app.py
```

## Deploy

| Platform | Guide |
|----------|--------|
| **Docker** | `docker compose up --build` |
| **Render** | Connect repo → uses `render.yaml` |
| **Streamlit Cloud** | Main file: `streamlit_app.py` |

Full guide: [docs/deployment.md](docs/deployment.md)

## Run Tests

```bash
# Fast suite (CI default — excludes performance)
pytest -m "not performance and not slow"

# Full suite
pytest -v

# With coverage
pytest -m "not performance and not slow" --cov=src/business_data_formatter --cov-report=term-missing

# Performance SLA tests
pytest -m performance -v
```

Windows helper: `.\scripts\run_tests.ps1 -Fast` | `-Coverage` | `-Full` | `-Performance`

Testing strategy: `docs/testing_strategy.md` | UAT checklist: `docs/uat_checklist.md`

## Upload Validation Rules

- Allowed extensions: `.csv`, `.xlsx`
- Default max file size: `10 MB`
- Default max rows: `100,000`
- Default max columns: `100`
- Empty files and unsupported signatures are rejected

## Security Notes

- Filenames are sanitized and path traversal is blocked
- Files are stored under `output/{session_uuid}/uploads/`
- Session IDs must be valid UUIDs
- Stored paths are resolved inside the session directory only
