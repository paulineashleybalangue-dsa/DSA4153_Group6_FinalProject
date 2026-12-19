"""Custom exceptions so callers can tell *which* workflow stage failed."""


class WorkflowError(Exception):
    """Base class for every error raised on purpose by this project."""


class DataAcquisitionError(WorkflowError):
    """A raw input is missing, changed unexpectedly, or has the wrong title."""


class SchemaError(WorkflowError):
    """A table is missing required columns, labels, or has wrong data types."""


class DataValidationError(WorkflowError):
    """Cleaned data failed one or more critical consistency checks."""


class IntegrationError(WorkflowError):
    """A merge produced unexpected keys, cardinality, or row counts."""
