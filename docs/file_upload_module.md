# File Upload Module — Best Practices & Troubleshooting

## Best Practices Implemented

1. **Validation before persistence** — extension, size, and signature checks run before disk write where possible.
2. **Secure filenames** — user filenames are sanitized; directory traversal removed.
3. **Session isolation** — each upload is stored under a UUID session folder.
4. **Fail-safe cleanup** — if parsing fails after save, stored file is deleted.
5. **Separation of concerns** — UI, service, domain, infrastructure are isolated.
6. **Typed results** — `UploadMetadata`, `ValidationResult`, and custom exceptions improve reliability.
7. **Preview sampling** — UI shows only first N rows to reduce memory/render cost.

## Common Bugs and Fixes

| Bug | Cause | Fix |
|-----|-------|-----|
| `UnicodeDecodeError` on CSV | Mixed business encodings | Use encoding detection (`utf-8-sig`, `utf-8`, `latin-1`, `cp1252`) |
| `.xlsx` upload fails | File is actually `.xls` or corrupt | Validate ZIP magic bytes and return clear error |
| Path traversal via filename | Raw filename used in paths | Sanitize basename and resolve paths under session dir |
| Streamlit reruns re-upload unexpectedly | Session state not managed | Store upload metadata/dataframe in `st.session_state` |
| Large file crashes app | Full file rendered in UI | Preview only first `PREVIEW_ROWS` |
| Duplicate upload clutter | Old files remain in session dir | TTL cleanup + reset session button |
| False CSV rejection | Binary content in `.csv` | Reject null bytes in CSV signature check |
| Excel password protected file | openpyxl raises ValueError | Catch and map to user-friendly `FileLoadError` |
| Empty Excel sheet | Parsed DataFrame empty | Schema validation returns `ERR_EMPTY_FILE` |

## Manual Test Checklist

- Upload valid CSV → preview appears
- Upload valid XLSX → preview appears
- Upload `.pdf` renamed as `.csv` → rejected
- Upload empty file → rejected
- Upload file above size limit → rejected
- Upload file with `../../` in name → stored safely inside session folder
- Reset session → new UUID and cleared preview
