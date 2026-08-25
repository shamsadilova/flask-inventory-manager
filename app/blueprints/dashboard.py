from flask import Blueprint, render_template

from ..services import inventory_service, report_service
from .auth import login_required

bp = Blueprint("dashboard", __name__)


@bp.route("/")
@login_required
def index():
    return render_template(
        "dashboard/index.html",
        summary=report_service.dashboard_summary(),
        by_category=report_service.stock_value_by_category(),
        low_stock=report_service.low_stock_products(),
        recent=inventory_service.recent_activity(limit=8),
    )
