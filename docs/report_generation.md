# PDF Report Generation

## Sections

1. **Cover Page** — title, company, file info, row/column counts
2. **Executive Summary** — quality score, cleaning metrics, chart count
3. **Dataset Summary** — shape, file metadata, column list
4. **Statistical Analysis** — numeric stats, missing %, categorical tops, correlation
5. **Charts** — embedded PNG visualizations
6. **Recommendations** — dynamic bullets from data quality signals
7. **Footer** — every page (confidential text, company, page number)

## Usage

```python
from pathlib import Path
from business_data_formatter.services.report_service import ReportService

artifact = ReportService().build_report(
    cleaned_df,
    cleaning_result=cleaning,
    chart_result=charts,
    output_path=Path("output/report.pdf"),
)
```

## Configuration

Edit `config/report_template.yaml` for branding, colors, and section toggles.
