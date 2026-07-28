"""Canonical relational persistence boundary.

SQLite stores provenance, immutable corpus/application identities, leases, and privacy-safe audit
metadata. Derived indexes may be rebuilt from these records; they are never allowed to replace this
canonical source of truth. Concrete session handling lives in ``database``.
"""
