"""Provider-independent domain contracts and invariants.

Domain types express what the product means without depending on FastAPI, SQLAlchemy, Chroma, or a
model SDK. This inward dependency direction lets deterministic tests exercise safety rules cheaply.
"""
