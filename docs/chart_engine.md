# Chart Generation Engine

## Architecture

```text
AnalysisService
    ├── ChartSelector      # auto column detection + chart type
    └── ChartRenderer      # matplotlib PNG export
```

## Chart Selection Rules

| Data Pattern | Chart |
|--------------|-------|
| Category + numeric | Bar (aggregated) |
| Low cardinality category | Pie |
| Category only | Bar (counts) |
| Datetime + numeric | Line |
| Numeric distribution | Bar (binned if high cardinality) |

## Large Dataset Handling

- Sample up to `aggregation_sample_rows` (default 10,000)
- Cap bar categories at 20, pie at 8, line points at 2,000
- Warning emitted when rows > 5,000

## Usage

```python
from business_data_formatter.services.analysis_service import AnalysisService

service = AnalysisService()
result = service.generate_charts(df, output_dir=Path("output/session/charts"))
zip_bytes = service.export_charts_zip(result.artifacts)
```
