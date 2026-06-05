"""Custom exception hierarchy."""

from __future__ import annotations


class BusinessDataFormatterError(Exception):
    """Base exception for the application."""

    error_code: str = "ERR_UNKNOWN"

    def __init__(self, message: str, *, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ValidationError(BusinessDataFormatterError):
    """Raised when uploaded file fails validation."""

    error_code = "ERR_VALIDATION"


class InvalidFileTypeError(ValidationError):
    error_code = "ERR_INVALID_TYPE"


class FileSizeExceededError(ValidationError):
    error_code = "ERR_FILE_TOO_LARGE"


class EmptyFileError(ValidationError):
    error_code = "ERR_EMPTY_FILE"


class FileLoadError(BusinessDataFormatterError):
    """Raised when file cannot be read or parsed."""

    error_code = "ERR_LOAD_FAILED"


class SchemaValidationError(ValidationError):
    error_code = "ERR_SCHEMA"


class StorageError(BusinessDataFormatterError):
    """Raised when secure storage operations fail."""

    error_code = "ERR_STORAGE"


class ProcessingError(BusinessDataFormatterError):
    """Raised when data processing or cleaning fails."""

    error_code = "ERR_PROCESS"


class CleaningError(ProcessingError):
    """Raised when a cleaning stage fails critically."""

    error_code = "ERR_CLEANING"


class DateParsingError(ProcessingError):
    """Raised when date standardization fails critically."""

    error_code = "ERR_DATE_PARSING"


class MissingValueError(ProcessingError):
    """Raised when missing value handling fails."""

    error_code = "ERR_MISSING_VALUES"


class AnalysisError(BusinessDataFormatterError):
    """Raised when analysis or chart generation fails."""

    error_code = "ERR_ANALYSIS"


class ChartGenerationError(AnalysisError):
    """Raised when a chart cannot be generated."""

    error_code = "ERR_CHART_GENERATION"


class PDFGenerationError(BusinessDataFormatterError):
    """Raised when PDF report generation fails."""

    error_code = "ERR_PDF_FAILED"
