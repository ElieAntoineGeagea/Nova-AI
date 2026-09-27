from pathlib import Path


# Repository root:
# C:\Users\User\Nova AI\Nova-Ai
PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parent
    .parent
    .parent
)


# -----------------------------
# Data directories
# -----------------------------

DATA_ROOT = (
    PROJECT_ROOT
    / "data"
)

RAW_DATA_ROOT = (
    DATA_ROOT
    / "raw"
)

PROCESSED_DATA_ROOT = (
    DATA_ROOT
    / "processed"
)

COURSES_ROOT = (
    RAW_DATA_ROOT
    / "courses"
)


# -----------------------------
# Main Nova database
# -----------------------------

NOVA_DATABASE_PATH = (
    PROCESSED_DATA_ROOT
    / "nova.db"
)


# -----------------------------
# Rendered PDF pages
# -----------------------------

RENDERED_ROOT = (
    PROCESSED_DATA_ROOT
    / "rendered"
)