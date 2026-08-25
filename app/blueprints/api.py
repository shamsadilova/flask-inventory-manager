"""JSON endpoints used by the JavaScript on the products page.

Kept separate from the HTML views so the error handling can return JSON
instead of a redirect + flash message.
"""

from flask import Blueprint, g, jsonify, request

from ..errors import AppError
from ..services import inventory_service, product_service, report_service
from .auth import login_required

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.errorhandler(AppError)
def handle_app_error(error):
    payload = {"error": error.message}
    if getattr(error, "field", None):
        payload["field"] = error.field
    return jsonify(payload), error.status_code


@bp.get("/products")
@login_required
def products():
    items = product_service.list_products(
        search=request.args.get("q", "").strip() or None,
        category_id=request.args.get("category", type=int),
        only_low_stock=request.args.get("low") == "1",
        sort=request.args.get("sort", "name"),
    )
    return jsonify(
        {"count": len(items), "results": [product.to_dict() for product in items]}
    )


@bp.get("/products/<int:product_id>")
@login_required
def product_detail(product_id):
    return jsonify(product_service.get_product(product_id).to_dict())


@bp.post("/products/<int:product_id>/stock")
@login_required
def adjust_stock(product_id):
    payload = request.get_json(silent=True) or {}
    product = inventory_service.adjust_stock(
        product_id,
        payload.get("change"),
        payload.get("reason"),
        user_id=g.user["id"],
    )
    return jsonify(product.to_dict())


@bp.get("/products/<int:product_id>/movements")
@login_required
def movements(product_id):
    history = inventory_service.history_for(product_id)
    return jsonify([movement.to_dict() for movement in history])


@bp.get("/summary")
@login_required
def summary():
    return jsonify(
        {
            "totals": report_service.dashboard_summary(),
            "by_category": report_service.stock_value_by_category(),
        }
    )
