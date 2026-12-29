
from flask import Blueprint, render_template, abort, request, flash, redirect, url_for
from flask_login import login_required, current_user
from . import db

from .models import User, Issue

admin = Blueprint("admin", __name__)



@admin.route("/admin")
@login_required
def admin_dashboard():

    if current_user.role != "admin":
        abort(403)

    users = User.query.all()
    issues = Issue.query.order_by(
        Issue.date_created.desc()
    ).all()

    return render_template(
        "admin.html",
        users=users,
        issues=issues
    )



@admin.route("/admin/issues/<int:issue_id>/status", methods=["POST"])
@login_required
def update_issue_status(issue_id):

    if current_user.role != "admin":
        abort(403)

    issue = Issue.query.get_or_404(issue_id)

    status = request.form.get("status", "")

    allowed_statuses = [
        "No progress",
        "In progress",
        "Complete"
    ]

    if status not in allowed_statuses:
        flash("Invalid issue status.", "error")
        return redirect(url_for("admin.admin_dashboard"))

    issue.status = status

    db.session.commit()

    flash("Issue status updated successfully.", "success")

    return redirect(url_for("admin.admin_dashboard"))
