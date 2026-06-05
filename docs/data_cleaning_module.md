# Data Cleaning Module

## Architecture

```text
ProcessingService
    └── DataCleaningPipeline
            ├── normalize_column_names
            ├── trim_whitespace
            ├── remove_empty_rows
            ├── convert_numeric_columns
            ├── standardize_date_columns
            ├── handle_missing_values
            ├── remove_duplicate_rows
            └── detect_invalid_records
```

Each stage is a pure function in `core/` with structured logging via `CleaningLogger`.

## Performance Optimization

1. **Vectorized pandas** — no row-wise `apply` in hot paths
2. **Single copy** at pipeline start; stages return new frames only when needed
3. **Selective dtype work** — numeric conversion only on object/string columns
4. **Early drops** — empty rows and duplicates removed to shrink later work
5. **Configurable stages** — disable steps via `CleaningConfig` for faster runs

## Unit Testing Strategy

| Layer | Focus |
|-------|--------|
| `test_cleaner.py` | Column names, trim, empty rows |
| `test_deduplicator.py` | Duplicate removal counts |
| `test_numeric_converter.py` | Comma-separated numbers |
| `test_date_standardizer.py` | Detection + ISO output |
| `test_missing_value_handler.py` | AUTO, DROP_ROWS strategies |
| `test_invalid_record_detector.py` | Flagging invalid rows |
| `test_cleaning_pipeline.py` | End-to-end integration |

Run: `pytest tests/unit/test_cleaner.py tests/integration/test_cleaning_pipeline.py -v`

## Error Handling

- `CleaningError` for empty input or post-clean empty dataset
- Stage warnings collected without stopping pipeline (e.g. partial date parse)
- Unexpected exceptions wrapped with context in pipeline and service
