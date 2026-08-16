from __future__ import annotations


class ClassificationError(Exception):
    """Base class for expected classification feature errors."""


class InvalidTextError(ClassificationError):
    pass


class ModelNotReadyError(ClassificationError):
    pass


class DocumentExtractionError(ClassificationError):
    pass


class UnsupportedDocumentTypeError(DocumentExtractionError):
    pass


class DocumentTooLargeError(DocumentExtractionError):
    pass
