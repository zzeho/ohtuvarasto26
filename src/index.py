"""Flask interface for managing warehouse inventory."""

import math

from flask import Flask, abort, redirect, render_template, request, url_for

from varasto import Varasto

app = Flask(__name__)
warehouses = []


def _positive_number(value):
    """Return a finite positive number, or None for invalid input."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(number) or number <= 0:
        return None
    return number


def _render_index(error=None, status=200):
    """Render the warehouse overview with an optional form error."""
    return (
        render_template("index.html", warehouses=warehouses, error=error),
        status,
    )


@app.get("/")
def index():
    """Display all warehouses."""
    return _render_index()


@app.post("/warehouses")
def create_warehouse():
    """Create a warehouse from the submitted name and capacity."""
    name = request.form.get("name", "").strip()
    capacity = _positive_number(request.form.get("capacity"))

    if not name or capacity is None:
        return _render_index(
            "Enter a warehouse name and a positive capacity.", 400
        )

    warehouses.append(
        {
            "id": max((item["id"] for item in warehouses), default=0) + 1,
            "name": name,
            "inventory": Varasto(capacity),
        }
    )
    return redirect(url_for("index"))


@app.post("/warehouses/<int:warehouse_id>/delete")
def delete_warehouse(warehouse_id):
    """Delete the selected warehouse."""
    warehouse = next(
        (item for item in warehouses if item["id"] == warehouse_id), None
    )
    if warehouse is None:
        abort(404)

    warehouses.remove(warehouse)
    return redirect(url_for("index"))


@app.post("/warehouses/<int:warehouse_id>/<action>")
def update_stock(warehouse_id, action):
    """Add items to or take items from a warehouse."""
    warehouse = next(
        (item for item in warehouses if item["id"] == warehouse_id), None
    )
    if warehouse is None:
        abort(404)
    if action not in ("add", "take"):
        abort(404)

    amount = _positive_number(request.form.get("amount"))
    if amount is None:
        return _render_index("Enter an amount greater than zero.", 400)

    if action == "add":
        warehouse["inventory"].lisaa_varastoon(amount)
    else:
        warehouse["inventory"].ota_varastosta(amount)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run()
