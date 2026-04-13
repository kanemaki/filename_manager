from __future__ import annotations

from sqlalchemy import Integer, cast, func, text
from sqlalchemy.exc import IntegrityError

from .constants import MODULES, PREFIX, TYPES
from .extensions import db
from .models import FileReservation


class ReservationError(Exception):
    pass


class CapacityExceededError(ReservationError):
    pass


class ValidationError(ReservationError):
    pass


class ConflictError(ReservationError):
    pass


def validate_inputs(module: str, file_type: str, author: str | None = None) -> tuple[str, str, str | None]:
    module_clean = (module or "").strip().upper()
    type_clean = (file_type or "").strip().lower()
    author_clean = author.strip() if author else None

    if module_clean not in MODULES:
        raise ValidationError("Invalid module.")
    if type_clean not in TYPES:
        raise ValidationError("Invalid type.")
    if author is not None and not author_clean:
        raise ValidationError("Author is required.")

    return module_clean, type_clean, author_clean


def build_filename(module: str, file_type: str, number: str) -> str:
    return f"{PREFIX}{module}{file_type.upper()}{number}"


def get_next_available_number(module: str, file_type: str) -> str:
    module, file_type, _ = validate_inputs(module, file_type)

    max_number = (
        db.session.query(func.max(cast(FileReservation.number, Integer)))
        .filter(
            FileReservation.module == module,
            FileReservation.file_type == file_type,
        )
        .scalar()
    )

    next_number_int = 1 if max_number is None else max_number + 1
    if next_number_int > 99:
        raise CapacityExceededError("All numbers from 01 to 99 are already reserved for this module/type.")

    return f"{next_number_int:02d}"


def _acquire_transaction_lock(module: str, file_type: str) -> None:
    engine_name = db.session.get_bind().dialect.name
    if engine_name == "postgresql":
        lock_key = f"{module}:{file_type}"
        db.session.execute(
            text("SELECT pg_advisory_xact_lock(hashtext(:lock_key))"),
            {"lock_key": lock_key},
        )


def reserve_next_filename(module: str, file_type: str, author: str, retries: int = 3) -> FileReservation:
    module, file_type, author = validate_inputs(module, file_type, author)

    for attempt in range(retries):
        try:
            _acquire_transaction_lock(module, file_type)

            next_number = get_next_available_number(module, file_type)
            reserved_name = build_filename(module, file_type, next_number)

            reservation = FileReservation(
                name=reserved_name,
                module=module,
                file_type=file_type,
                number=next_number,
                author=author,
            )
            db.session.add(reservation)
            db.session.commit()
            return reservation
        except IntegrityError:
            db.session.rollback()
            if attempt == retries - 1:
                raise ConflictError("Could not reserve filename due to concurrent requests. Try again.")
        except Exception:
            db.session.rollback()
            raise

    raise ConflictError("Could not reserve filename due to concurrent requests. Try again.")
