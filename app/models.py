from datetime import datetime, timezone

from sqlalchemy import Index, UniqueConstraint

from .extensions import db


class FileReservation(db.Model):
    __tablename__ = "file_names"

    name = db.Column("NAME", db.String(8), primary_key=True)
    module = db.Column("MODULE", db.String(3), nullable=False)
    file_type = db.Column("TYPE", db.String(1), nullable=False)
    number = db.Column("NUMBER", db.String(2), nullable=False)
    author = db.Column("AUTHOR", db.String(120), nullable=False)
    selection_date = db.Column(
        "SELECTION_DATE",
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        Index("idx_file_names_module_type", "MODULE", "TYPE"),
        Index("idx_file_names_selection_date", "SELECTION_DATE"),
        UniqueConstraint("MODULE", "TYPE", "NUMBER", name="uq_file_names_module_type_number"),
    )

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "module": self.module,
            "type": self.file_type,
            "number": self.number,
            "author": self.author,
            "selection_date": self.selection_date.isoformat() if self.selection_date else None,
        }
