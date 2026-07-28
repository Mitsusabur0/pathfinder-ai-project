"""${message}.

This Alembic revision is an ordered, reviewable schema transition. Upgrade and downgrade operations
must preserve the canonical provenance contract or fail explicitly; application startup never
substitutes ``create_all`` for this history.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
${imports if imports else ""}

revision: str = ${repr(up_revision)}
down_revision: str | Sequence[str] | None = ${repr(down_revision)}
branch_labels: str | Sequence[str] | None = ${repr(branch_labels)}
depends_on: str | Sequence[str] | None = ${repr(depends_on)}


def upgrade() -> None:
    """Apply this schema transition."""

    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """Reverse this schema transition for local development rollback."""

    ${downgrades if downgrades else "pass"}
