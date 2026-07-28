"""Ephemeral conversation-store interfaces and bounded TTL implementations.

The eventual store retains only the last six turns for 30 minutes and remains isolated by opaque
conversation ID. Full durable conversation history is intentionally outside v1.
"""
