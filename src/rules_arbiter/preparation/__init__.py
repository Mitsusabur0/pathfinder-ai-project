"""Offline PDF preflight, extraction, reconciliation, QA, and staging boundary.

Preparation is one-shot and local. It may create immutable private artifacts but must never mutate
an active channel until all gates pass. Heavy parser/model imports stay inside this package.
"""
