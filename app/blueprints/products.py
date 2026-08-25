from flask import (Blueprint, flash, g, redirect, render_template, request,
                   url_for)

from ..errors import AppError, NotFoundError
from ..services import inventory_service, product_service
from .auth import login_required

bp = Blueprint("products", __name__, url_prefix="/products")


@bp.route("/")
@login_required
def list_products():
    products = product_service.list_products(
        search=request.args.get("q", "").strip() or None,
        category_id=request.args.get("category", type=int),
        only_low_stock=request.args.get("low") == "1",
        sort=request.args.get("sort", "name"),
    )
    return render_template(
        "products/list.html",
        products=products,
        categories=product_service.categories(),
        filters=request.args,
    )


@bp.route("/new", methods=("GET", "POST"))
@login_required
def create():
    if request.method == "POST":
        try:
            product_id = product_service.create_product(request.form)
        except AppError as exc:
            flash(exc.message, "error")
            return render_template(
                "products/form.html",
                product=request.form,
                categories=product_service.categories(),
                suppliers=product_service.suppliers(),
                mode="create",
            )
        flash("Product created.", "success")
        return redirect(url_for("products.detail", product_id=product_id))

    return render_template(
        "products/form.html",
        product=None,
        categories=product_service.categories(),
        suppliers=product_service.suppliers(),
        mode="create",
    )


@bp.route("/<int:product_id>")
@login_required
def detail(product_id):
    try:
        product = product_service.get_product(product_id)
    except NotFoundError as exc:
        flash(exc.message, "error")
        return redirect(url_for("products.list_products"))

    return render_template(
        "products/detail.html",
        product=product,
        movements=inventory_service.history_for(product_id),
        reasons=("Sale", "Purchase", "Return", "Damage", "Correction"),
    )


@bp.route("/<int:product_id>/edit", methods=("GET", "POST"))
@login_required
def edit(product_id):
    try:
        product = product_service.get_product(product_id)
    except NotFoundError as exc:
        flash(exc.message, "error")
        return redirect(url_for("products.list_products"))

    if request.method == "POST":
        try:
            product_service.update_product(product_id, request.form)
        except AppError as exc:
            flash(exc.message, "error")
            return render_template(
                "products/form.html",
                product=request.form,
                categories=product_service.categories(),
                suppliers=product_service.suppliers(),
                mode="edit",
                product_id=product_id,
            )
        flash("Changes saved.", "success")
        return redirect(url_for("products.detail", product_id=product_id))

    return render_template(
        "products/form.html",
        product=product,
        categories=product_service.categories(),
        suppliers=product_service.suppliers(),
        mode="edit",
        product_id=product_id,
    )


@bp.route("/<int:product_id>/delete", methods=("POST",))
@login_required
def delete(product_id):
    try:
        product_service.delete_product(product_id)
        flash("Product deleted.", "success")
    except AppError as exc:
        flash(exc.message, "error")
    return redirect(url_for("products.list_products"))


@bp.route("/<int:product_id>/stock", methods=("POST",))
@login_required
def adjust_stock(product_id):
    try:
        inventory_service.adjust_stock(
            product_id,
            request.form.get("change"),
            request.form.get("reason"),
            user_id=g.user["id"],
        )
        flash("Stock updated.", "success")
    except AppError as exc:
        flash(exc.message, "error")
    return redirect(url_for("products.detail", product_id=product_id))
