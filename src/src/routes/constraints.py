from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.services.event_service import list_events
from src.services.constraint_service import list_relationships, add_before
from src.services.location_constraint_service import (
    list_location_constraints, add_location_constraint
)
from src.database.db import get_db

bp = Blueprint("constraints", __name__, url_prefix="/constraints")


@bp.get("/")
def index():
    return render_template(
        "constraints/list.html",
        events=list_events(),
        relationships=list_relationships(),
        location_constraints=list_location_constraints()
    )


@bp.post("/add-before")
def add_before_route():
    try:
        add_before(int(request.form["event_a"]), int(request.form["event_b"]),
                   request.form.get("description", ""))
        flash("BEFORE relationship saved.", "success")
    except (ValueError, KeyError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("constraints.index"))


@bp.post("/add-location")
def add_location_route():
    try:
        add_location_constraint(
            int(request.form["event_a"]), int(request.form["event_b"]),
            request.form["constraint_type"], request.form.get("description", "")
        )
        flash("Location rule saved.", "success")
    except (ValueError, KeyError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("constraints.index"))


@bp.post("/<int:relationship_id>/delete")
def delete(relationship_id):
    db = get_db()
    cur = db.execute("DELETE FROM event_relationships WHERE relationship_id=?", (relationship_id,))
    db.commit()
    flash("Relationship deleted." if cur.rowcount else "Relationship not found.",
          "success" if cur.rowcount else "error")
    return redirect(url_for("constraints.index"))


@bp.post("/location/<int:constraint_id>/delete")
def delete_location(constraint_id):
    db = get_db()
    cur = db.execute("DELETE FROM location_constraints WHERE location_constraint_id=?", (constraint_id,))
    db.commit()
    flash("Location rule deleted." if cur.rowcount else "Location rule not found.",
          "success" if cur.rowcount else "error")
    return redirect(url_for("constraints.index"))
