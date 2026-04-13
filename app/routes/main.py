from flask import Blueprint, jsonify, render_template, request

from ..constants import MODULES, PREFIX, TYPES
from ..services import (
    CapacityExceededError,
    ConflictError,
    ValidationError,
    build_filename,
    get_next_available_number,
    reserve_next_filename,
)

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    return render_template(
        "index.html",
        modules=MODULES,
        types=TYPES,
        prefix=PREFIX,
    )


@main_bp.get("/api/next-number")
def api_next_number():
    module = request.args.get("module", "")
    file_type = request.args.get("type", "")

    try:
        next_number = get_next_available_number(module, file_type)
        preview = build_filename(module.strip().upper(), file_type.strip().lower(), next_number)
        return jsonify({"next_number": next_number, "filename_preview": preview}), 200
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    except CapacityExceededError as exc:
        return jsonify({"error": str(exc)}), 409


@main_bp.post("/api/reserve")
def api_reserve():
    payload = request.get_json(silent=True) or {}

    module = payload.get("module", "")
    file_type = payload.get("type", "")
    author = payload.get("author", "")

    try:
        reservation = reserve_next_filename(module, file_type, author)
        return jsonify({"message": "Filename reserved successfully.", "reservation": reservation.to_dict()}), 201
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    except CapacityExceededError as exc:
        return jsonify({"error": str(exc)}), 409
    except ConflictError as exc:
        return jsonify({"error": str(exc)}), 409
