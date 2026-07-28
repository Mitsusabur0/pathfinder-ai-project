"""Lexical/dense retrieval adapters, fusion, reranking, and context expansion.

Every hit must rejoin the leased SQLite snapshot and pass role/hash/contract checks before use.
Scores rank candidates only and are never exposed as confidence. Phase 2 adds implementations.
"""
