"""The network (6.1). A general table: it has no organization_id, its own id is the network."""

from sqlalchemy import CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.organization import BrandColor, OrganizationStatus
from app.infrastructure.db.base import Record, one_of


class Organization(Record):
    __tablename__ = "organization"
    __table_args__ = (
        # one part of a web address
        CheckConstraint("slug ~ '^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$'", name="slug_format"),
        CheckConstraint("idle_logout_minutes BETWEEN 5 AND 120", name="idle_logout_minutes_range"),
    )

    name: Mapped[str]
    # the subdomain: reshet in reshet.site.co.il
    slug: Mapped[str] = mapped_column(unique=True)
    logo_key: Mapped[str | None]
    address: Mapped[str | None]
    phone: Mapped[str | None]
    email: Mapped[str | None]
    registration_number: Mapped[str | None]
    brand_color: Mapped[BrandColor] = mapped_column(one_of(BrandColor, "brand_color"))
    idle_logout_minutes: Mapped[int] = mapped_column(default=30)
    time_zone: Mapped[str] = mapped_column(default="Asia/Jerusalem")
    default_language: Mapped[str] = mapped_column(default="he")
    status: Mapped[OrganizationStatus] = mapped_column(
        one_of(OrganizationStatus, "status"), default=OrganizationStatus.ACTIVE
    )
