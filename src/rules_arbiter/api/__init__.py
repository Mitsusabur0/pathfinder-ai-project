"""FastAPI transport layer for health, questions, corpus status, and typed problems.

Routes translate HTTP concerns to inward-facing services. They must not call SQLAlchemy, Chroma,
or model providers directly; those boundaries are injected as implementation grows.
"""
