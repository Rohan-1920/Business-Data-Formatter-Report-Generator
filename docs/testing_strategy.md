# Complete Testing Strategy

## 1. Testing Pyramid

```text
                    ┌─────────────┐
                    │     UAT     │  Few — business scenarios
                    ├─────────────┤
                    │ Integration │  Pipelines across modules
                    ├─────────────┤
                    │    Unit     │  Many — isolated functions
                    └─────────────┘
```

| Layer | Location | Purpose | Target |
|-------|----------|---------|--------|
| Unit | `tests/unit/` | Single module, fast | ≥80% core coverage |
| Integration | `tests/integration/` | Cross-module flows | All critical paths |
| Edge cases | `tests/edge_cases/` | Boundaries & odd data | High-risk areas |
| Invalid files | `tests/invalid_files/` | Security & validation | All reject paths |
| Performance | `tests/performance/` | SLA thresholds | Key pipelines |
| UAT | `tests/uat/` | Acceptance criteria | MVP sign-off |

## 2. Pytest Markers

| Marker | Command | When to run |
|--------|---------|-------------|
| `unit` | `pytest -m unit` | Every commit |
| `integration` | `pytest -m integration` | PR / pre-merge |
| `edge` | `pytest -m edge` | Nightly |
| `invalid` | `pytest -m invalid` | Every PR |
| `performance` | `pytest -m performance` | Nightly / pre-release |
| `uat` | `pytest -m uat` | Release candidate |
| `slow` | excluded by default | Large fixtures |

Default CI: `pytest -m "not performance and not slow"`

## 3. Test Data Fixtures

| Fixture | Purpose |
|---------|---------|
| `sample.csv` | Happy path CSV |
| `messy_sales.csv` | Cleaning edge cases |
| `empty.csv` | Headers only |
| `headers_only.csv` | No data rows |
| Generated xlsx | Excel happy path |
| In-memory invalid bytes | PDF, fake xlsx, binary CSV |

## 4. Edge Case Catalog

### Upload
- Path traversal filename (`../../etc/passwd`)
- Wrong extension (.pdf, .xls)
- Empty file (0 bytes)
- Oversized file (> max MB)
- Too many rows / columns
- CSV with null bytes
- Fake .xlsx (not ZIP signature)

### Cleaning
- All-null columns dropped
- Single row after dedupe
- 100% missing column
- Unparseable dates (partial warning)
- Non-numeric strings in amount column
- Duplicate rows with different notes

### Charts
- Empty dataframe → no charts
- Single column only
- Large dataset (5k+ rows) → warning + sampling

### PDF
- Empty dataframe → error
- Chart embed failure → graceful text fallback
- Multi-page with 6 charts

## 5. Invalid File Test Matrix

| Input | Expected |
|-------|----------|
| `report.pdf` | `InvalidFileTypeError` |
| `empty.csv` (0 bytes) | `EmptyFileError` |
| `fake.xlsx` | Invalid signature / load fail |
| `binary.csv` (null bytes) | `InvalidFileTypeError` or load fail |
| `huge.csv` (simulated) | `FileSizeExceededError` |
| CSV > max columns | `SchemaValidationError` |
| CSV > max rows | `SchemaValidationError` |

## 6. Performance SLAs (Local Dev Reference)

| Operation | Rows | Max Time |
|-----------|------|----------|
| Upload + parse | 5,000 | 5 s |
| Cleaning pipeline | 5,000 | 10 s |
| Chart generation | 5,000 | 15 s |
| PDF report | 5,000 + 4 charts | 30 s |
| Full E2E | 5,000 | 45 s |

Performance tests use `@pytest.mark.performance` and may be skipped on slow CI.

## 7. User Acceptance Tests (Automated)

Automated UAT lives in `tests/uat/test_acceptance_scenarios.py`:

- **UAT-01:** User uploads valid CSV → preview visible
- **UAT-02:** User uploads valid Excel → preview visible
- **UAT-03:** Invalid file shows clear rejection
- **UAT-04:** Data cleaned (duplicates removed, dates standardized)
- **UAT-05:** Charts generated for business sample
- **UAT-06:** PDF report downloadable with all sections
- **UAT-07:** Full pipeline completes without unhandled exception

Manual checklist: `docs/uat_checklist.md`

## 8. Automation Strategy

### Local

```powershell
# Fast (pre-commit)
.\scripts\run_tests.ps1 -Fast

# Full (pre-release)
.\scripts\run_tests.ps1 -Full

# With coverage
.\scripts\run_tests.ps1 -Coverage
```

### CI (GitHub Actions)

- Trigger: push `main`, all PRs
- Steps: install deps → pytest (fast suite) → upload coverage
- Nightly workflow: include `performance` + `slow` markers

### Quality Gates

| Gate | Threshold |
|------|-----------|
| Unit + integration pass | 100% |
| Invalid file tests pass | 100% |
| Coverage (core/) | ≥70% (target 80%) |
| Performance SLA | 95% pass rate nightly |
| UAT automated | 100% before release |

## 9. Regression Strategy

- Add fixture for every production bug
- Name tests: `test_<module>_<behavior>_<expected>`
- Never delete tests without deprecation note
- Integration test for each new public service method

## 10. Manual Testing Checklist (Summary)

See `docs/uat_checklist.md` for Streamlit UI steps.
