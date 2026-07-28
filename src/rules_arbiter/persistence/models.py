"""SQLAlchemy models for the canonical Phase 1 relational contract.

The schema favors explicit immutable identities and foreign keys over convenient denormalization.
Source content fields exist because SQLite is the private canonical store, while request audit rows
contain hashes and metadata only. Text-encoded JSON is used for deterministic manifests and geometry
without tying the v1 design to SQLite-specific JSON operators.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now() -> datetime:
    """Produce timezone-aware audit timestamps consistently."""

    return datetime.now(UTC)


class Base(DeclarativeBase):
    """Declarative registry shared by Alembic and runtime repositories."""


class CreatedAtMixin:
    """Add a creation timestamp without implying that immutable rows are editable."""

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class SourceDocument(CreatedAtMixin, Base):
    """One exact, hash-pinned source file and its reviewed legal locator."""

    __tablename__ = "source_documents"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    title: Mapped[str] = mapped_column(String(255))
    edition: Mapped[str] = mapped_column(String(128))
    sha256: Mapped[str] = mapped_column(String(64), unique=True)
    byte_length: Mapped[int] = mapped_column(BigInteger)
    page_count: Mapped[int] = mapped_column(Integer)
    legal_notice_locator: Mapped[str | None] = mapped_column(String(255))
    legal_notice_hash: Mapped[str | None] = mapped_column(String(64))
    manifest_json: Mapped[str] = mapped_column(Text)


class SourcePage(CreatedAtMixin, Base):
    """Viewer/printed page identity and geometry for citation provenance."""

    __tablename__ = "source_pages"
    __table_args__ = (UniqueConstraint("source_document_id", "viewer_page"),)

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    source_document_id: Mapped[str] = mapped_column(ForeignKey("source_documents.id"))
    viewer_page: Mapped[int] = mapped_column(Integer)
    printed_page: Mapped[str | None] = mapped_column(String(32))
    width: Mapped[float] = mapped_column()
    height: Mapped[float] = mapped_column()
    native_text_hash: Mapped[str] = mapped_column(String(64))
    layout_class: Mapped[str] = mapped_column(String(64))


class PreparationRun(CreatedAtMixin, Base):
    """One immutable attempt to transform a pinned source into staged artifacts."""

    __tablename__ = "preparation_runs"
    __table_args__ = (
        CheckConstraint("status IN ('running','failed','validated')", name="ck_prep_status"),
    )

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    source_document_id: Mapped[str] = mapped_column(ForeignKey("source_documents.id"))
    status: Mapped[str] = mapped_column(String(16))
    parser_contract_hash: Mapped[str] = mapped_column(String(64))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    report_hash: Mapped[str | None] = mapped_column(String(64))
    error_code: Mapped[str | None] = mapped_column(String(64))


class NavigationNode(CreatedAtMixin, Base):
    """Reviewed outline/TOC hierarchy used for routing and breadcrumbs."""

    __tablename__ = "navigation_nodes"
    __table_args__ = (UniqueConstraint("preparation_run_id", "stable_order"),)

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    preparation_run_id: Mapped[str] = mapped_column(ForeignKey("preparation_runs.id"))
    parent_id: Mapped[str | None] = mapped_column(ForeignKey("navigation_nodes.id"))
    source_page_id: Mapped[str | None] = mapped_column(ForeignKey("source_pages.id"))
    title: Mapped[str] = mapped_column(Text)
    stable_order: Mapped[int] = mapped_column(Integer)
    destination_json: Mapped[str] = mapped_column(Text)
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)


class Section(CreatedAtMixin, Base):
    """Logical source hierarchy reconciled from navigation and visible headings."""

    __tablename__ = "sections"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    preparation_run_id: Mapped[str] = mapped_column(ForeignKey("preparation_runs.id"))
    parent_id: Mapped[str | None] = mapped_column(ForeignKey("sections.id"))
    navigation_node_id: Mapped[str | None] = mapped_column(ForeignKey("navigation_nodes.id"))
    title: Mapped[str] = mapped_column(Text)
    breadcrumb_json: Mapped[str] = mapped_column(Text)
    stable_order: Mapped[int] = mapped_column(Integer)
    included: Mapped[bool] = mapped_column(Boolean, default=False)


class Element(CreatedAtMixin, Base):
    """Canonical paragraph/list/stat-block/table-adjacent element with exact provenance."""

    __tablename__ = "elements"
    __table_args__ = (
        CheckConstraint(
            "retrieval_role IN ('evidence','routing_only','excluded','review_required')",
            name="ck_element_retrieval_role",
        ),
        CheckConstraint(
            "release_class IN ('licensed_material','reserved_material',"
            "'mixed_requires_review','notice_only')",
            name="ck_element_release_class",
        ),
        UniqueConstraint("preparation_run_id", "stable_order"),
    )

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    preparation_run_id: Mapped[str] = mapped_column(ForeignKey("preparation_runs.id"))
    section_id: Mapped[str] = mapped_column(ForeignKey("sections.id"))
    source_page_id: Mapped[str] = mapped_column(ForeignKey("source_pages.id"))
    kind: Mapped[str] = mapped_column(String(64))
    native_text: Mapped[str] = mapped_column(Text)
    canonical_text: Mapped[str] = mapped_column(Text)
    geometry_json: Mapped[str] = mapped_column(Text)
    representation_method: Mapped[str] = mapped_column(String(64))
    retrieval_role: Mapped[str] = mapped_column(String(32))
    release_class: Mapped[str] = mapped_column(String(32))
    content_hash: Mapped[str] = mapped_column(String(64))
    stable_order: Mapped[int] = mapped_column(Integer)
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)


class SourceTable(CreatedAtMixin, Base):
    """A mechanically meaningful table whose cell structure is reviewed explicitly."""

    __tablename__ = "source_tables"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    element_id: Mapped[str] = mapped_column(ForeignKey("elements.id"), unique=True)
    caption: Mapped[str | None] = mapped_column(Text)
    row_count: Mapped[int] = mapped_column(Integer)
    column_count: Mapped[int] = mapped_column(Integer)
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)


class SourceTableCell(CreatedAtMixin, Base):
    """One table cell with coordinates, span, text, geometry, and material-review state."""

    __tablename__ = "source_table_cells"
    __table_args__ = (UniqueConstraint("table_id", "row_index", "column_index"),)

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    table_id: Mapped[str] = mapped_column(ForeignKey("source_tables.id"))
    row_index: Mapped[int] = mapped_column(Integer)
    column_index: Mapped[int] = mapped_column(Integer)
    row_span: Mapped[int] = mapped_column(Integer, default=1)
    column_span: Mapped[int] = mapped_column(Integer, default=1)
    canonical_text: Mapped[str] = mapped_column(Text)
    geometry_json: Mapped[str] = mapped_column(Text)
    content_hash: Mapped[str] = mapped_column(String(64))
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)


class IndexRoute(CreatedAtMixin, Base):
    """A reviewed printed-index alias/edge used for routing, never standalone evidence."""

    __tablename__ = "index_routes"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    preparation_run_id: Mapped[str] = mapped_column(ForeignKey("preparation_runs.id"))
    alias: Mapped[str] = mapped_column(Text)
    target_section_id: Mapped[str] = mapped_column(ForeignKey("sections.id"))
    source_page_id: Mapped[str] = mapped_column(ForeignKey("source_pages.id"))
    locator_json: Mapped[str] = mapped_column(Text)
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)


class Correction(CreatedAtMixin, Base):
    """Versioned human overlay; native extraction remains preserved for audit."""

    __tablename__ = "corrections"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    element_id: Mapped[str] = mapped_column(ForeignKey("elements.id"))
    prior_content_hash: Mapped[str] = mapped_column(String(64))
    corrected_text: Mapped[str] = mapped_column(Text)
    corrected_content_hash: Mapped[str] = mapped_column(String(64))
    reason_code: Mapped[str] = mapped_column(String(64))
    reviewer: Mapped[str] = mapped_column(String(128))


class CorpusSnapshot(CreatedAtMixin, Base):
    """Immutable canonical corpus version produced by a validated preparation run."""

    __tablename__ = "corpus_snapshots"
    __table_args__ = (
        CheckConstraint("status IN ('staging','validated','retired')", name="ck_snapshot_status"),
    )

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    preparation_run_id: Mapped[str] = mapped_column(ForeignKey("preparation_runs.id"), unique=True)
    status: Mapped[str] = mapped_column(String(16))
    schema_version: Mapped[str] = mapped_column(String(64))
    manifest_hash: Mapped[str] = mapped_column(String(64))
    validation_report_hash: Mapped[str | None] = mapped_column(String(64))
    collection_name: Mapped[str] = mapped_column(String(128), unique=True)


class RetrievalUnit(CreatedAtMixin, Base):
    """Tokenizer-bounded evidence unit derived from ordered canonical elements."""

    __tablename__ = "retrieval_units"
    __table_args__ = (
        CheckConstraint(
            "retrieval_role IN ('evidence','routing_only','excluded','review_required')",
            name="ck_unit_retrieval_role",
        ),
        UniqueConstraint("corpus_snapshot_id", "content_hash"),
    )

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    corpus_snapshot_id: Mapped[str] = mapped_column(ForeignKey("corpus_snapshots.id"))
    section_id: Mapped[str] = mapped_column(ForeignKey("sections.id"))
    title: Mapped[str] = mapped_column(Text)
    aliases_json: Mapped[str] = mapped_column(Text)
    breadcrumb_json: Mapped[str] = mapped_column(Text)
    body: Mapped[str] = mapped_column(Text)
    ordered_element_ids_json: Mapped[str] = mapped_column(Text)
    retrieval_role: Mapped[str] = mapped_column(String(32))
    release_class: Mapped[str] = mapped_column(String(32))
    token_count: Mapped[int] = mapped_column(Integer)
    content_hash: Mapped[str] = mapped_column(String(64))


class RetrievalContract(CreatedAtMixin, Base):
    """Immutable lexical/vector/fusion configuration used by a snapshot."""

    __tablename__ = "retrieval_contracts"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    corpus_snapshot_id: Mapped[str] = mapped_column(ForeignKey("corpus_snapshots.id"))
    embedding_model: Mapped[str] = mapped_column(String(255))
    embedding_revision: Mapped[str] = mapped_column(String(128))
    dimension: Mapped[int] = mapped_column(Integer)
    distance_metric: Mapped[str] = mapped_column(String(32))
    config_json: Mapped[str] = mapped_column(Text)
    contract_hash: Mapped[str] = mapped_column(String(64), unique=True)


class ApplicationContract(CreatedAtMixin, Base):
    """Frozen end-to-end behavior attached only after selection is complete."""

    __tablename__ = "application_contracts"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    corpus_snapshot_id: Mapped[str] = mapped_column(ForeignKey("corpus_snapshots.id"))
    retrieval_contract_id: Mapped[str] = mapped_column(ForeignKey("retrieval_contracts.id"))
    config_json: Mapped[str] = mapped_column(Text)
    contract_hash: Mapped[str] = mapped_column(String(64), unique=True)


class CorpusChannel(CreatedAtMixin, Base):
    """Transactional development/release pointer; changing it is the activation operation."""

    __tablename__ = "corpus_channels"
    __table_args__ = (CheckConstraint("name IN ('development','release')", name="ck_channel_name"),)

    name: Mapped[str] = mapped_column(String(16), primary_key=True)
    corpus_snapshot_id: Mapped[str] = mapped_column(ForeignKey("corpus_snapshots.id"))
    collection_name: Mapped[str] = mapped_column(String(128))
    retrieval_contract_id: Mapped[str] = mapped_column(ForeignKey("retrieval_contracts.id"))
    application_contract_id: Mapped[str | None] = mapped_column(
        ForeignKey("application_contracts.id")
    )
    validation_report_hash: Mapped[str] = mapped_column(String(64))
    activated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class EvaluationRun(CreatedAtMixin, Base):
    """Immutable-input evaluation identity and eventual aggregate result hash."""

    __tablename__ = "evaluation_runs"
    __table_args__ = (
        CheckConstraint("status IN ('running','failed','passed')", name="ck_evaluation_status"),
    )

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    corpus_snapshot_id: Mapped[str] = mapped_column(ForeignKey("corpus_snapshots.id"))
    retrieval_contract_id: Mapped[str] = mapped_column(ForeignKey("retrieval_contracts.id"))
    application_contract_id: Mapped[str] = mapped_column(ForeignKey("application_contracts.id"))
    golden_manifest_hash: Mapped[str] = mapped_column(String(64))
    code_lock_hash: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16))
    report_hash: Mapped[str | None] = mapped_column(String(64))


class SnapshotLease(CreatedAtMixin, Base):
    """Request-scoped lease preventing cleanup of an in-flight corpus tuple."""

    __tablename__ = "snapshot_leases"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    request_id: Mapped[str] = mapped_column(String(128), unique=True)
    channel_name: Mapped[str] = mapped_column(String(16))
    corpus_snapshot_id: Mapped[str] = mapped_column(ForeignKey("corpus_snapshots.id"))
    retrieval_contract_id: Mapped[str] = mapped_column(ForeignKey("retrieval_contracts.id"))
    application_contract_id: Mapped[str | None] = mapped_column(
        ForeignKey("application_contracts.id")
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SuiteLease(CreatedAtMixin, Base):
    """Evaluation-suite lease pinning all cases to one frozen tuple."""

    __tablename__ = "suite_leases"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    evaluation_run_id: Mapped[str] = mapped_column(ForeignKey("evaluation_runs.id"), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RequestAudit(CreatedAtMixin, Base):
    """Privacy-safe request metadata; raw questions and answers are deliberately absent."""

    __tablename__ = "request_audits"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    request_id: Mapped[str] = mapped_column(String(128), unique=True)
    question_hash: Mapped[str] = mapped_column(String(64))
    conversation_hash: Mapped[str | None] = mapped_column(String(64))
    corpus_snapshot_id: Mapped[str | None] = mapped_column(ForeignKey("corpus_snapshots.id"))
    application_contract_id: Mapped[str | None] = mapped_column(
        ForeignKey("application_contracts.id")
    )
    outcome_code: Mapped[str | None] = mapped_column(String(64))
    error_code: Mapped[str | None] = mapped_column(String(64))
    duration_ms: Mapped[int | None] = mapped_column(Integer)
    model_calls: Mapped[int] = mapped_column(Integer, default=0)
    input_tokens: Mapped[int] = mapped_column(Integer, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, default=0)


class RetrievalHit(CreatedAtMixin, Base):
    """Inspectible retrieval trace containing identifiers and scores, never source text."""

    __tablename__ = "retrieval_hits"
    __table_args__ = (UniqueConstraint("request_audit_id", "retrieval_unit_id", "method"),)

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    request_audit_id: Mapped[str] = mapped_column(ForeignKey("request_audits.id"))
    retrieval_unit_id: Mapped[str] = mapped_column(ForeignKey("retrieval_units.id"))
    method: Mapped[str] = mapped_column(String(32))
    rank: Mapped[int] = mapped_column(Integer)
    score_text: Mapped[str] = mapped_column(String(64))
    cited: Mapped[bool] = mapped_column(Boolean, default=False)


class Feedback(CreatedAtMixin, Base):
    """Bounded structured feedback linked to an audit record without requiring free text."""

    __tablename__ = "feedback"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    request_audit_id: Mapped[str] = mapped_column(ForeignKey("request_audits.id"))
    helpful: Mapped[bool] = mapped_column(Boolean)
    reason_code: Mapped[str | None] = mapped_column(String(64))
