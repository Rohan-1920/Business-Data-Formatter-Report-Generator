# User Acceptance Testing Checklist

**App:** Business Data Formatter & Report Generator  
**Tester:** _______________  
**Date:** _______________  
**Build / Commit:** _______________

## UAT-01: File Upload (CSV)

- [ ] Open Streamlit app
- [ ] Upload `sample.csv`
- [ ] Success message appears
- [ ] Preview shows ≤100 rows
- [ ] Metrics: filename, rows, columns, size

## UAT-02: File Upload (Excel)

- [ ] Upload valid `.xlsx` file
- [ ] Preview renders correctly
- [ ] Column types expander works

## UAT-03: Invalid Files

- [ ] Upload `.pdf` → clear error, no crash
- [ ] Upload empty file → clear error
- [ ] Upload file > 10MB → size error message

## UAT-04: Data Cleaning

- [ ] Process `messy_sales.csv` (or equivalent)
- [ ] Duplicates removed count shown
- [ ] Dates in ISO format in preview
- [ ] Missing values handled

## UAT-05: Charts

- [ ] At least one chart displays
- [ ] Bar / pie / line appropriate to data
- [ ] Charts ZIP downloads successfully

## UAT-06: PDF Report

- [ ] PDF downloads
- [ ] Cover page present
- [ ] Executive summary with quality score
- [ ] Charts embedded in PDF
- [ ] Footer on each page

## UAT-07: Session & Security

- [ ] Reset session clears state
- [ ] New upload after reset works
- [ ] No files outside `output/{uuid}/`

## UAT-08: Performance (Subjective)

- [ ] 5K row file processes in acceptable time (< 1 min)
- [ ] UI remains responsive (spinner visible)

## Sign-off

| Role | Name | Pass/Fail | Notes |
|------|------|-----------|-------|
| QA | | | |
| Product | | | |
| Engineering | | | |

**Overall Result:** ☐ PASS  ☐ FAIL
