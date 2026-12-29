
from flask import Blueprint, render_template, request, flash, redirect, url_for, abort
from flask_login import login_required, current_user
from datetime import timezone
from zoneinfo import ZoneInfo
from .models import Issue
from . import db

views = Blueprint("views", __name__)


@views.route("/", methods=["GET", "POST"])
@login_required
def dashboard():

    if request.method == "POST":
        description = request.form.get("description", "").strip()
        street = request.form.get("street", "").strip()
        contacts = request.form.get("contacts", "").strip()

        if not description:
            flash("Issue description cannot be empty.", "error")

        elif len(description) > 1000:
            flash("Issue description is too long.", "error")

        elif not street:
            flash("Street cannot be empty.", "error")

        elif len(street) > 200:
            flash("Street name is too long.", "error")

        elif len(contacts) > 500:
            flash("Contact information is too long.", "error")

        else:
            new_issue = Issue(
                description=description,
                street=street,
                contacts=contacts or None,
                user_id=current_user.id
            )

            db.session.add(new_issue)
            db.session.commit()

            flash("Issue reported successfully.", "success")
            return redirect(url_for("views.dashboard"))

    issues = Issue.query.filter_by(
        user_id=current_user.id
    ).order_by(Issue.date_created.desc()).all()

    for issue in issues:
        if issue.date_created.tzinfo is None:
            issue.date_created = issue.date_created.replace(
                tzinfo=timezone.utc
            )

        issue.local_date_created = issue.date_created.astimezone(
            ZoneInfo("Africa/Johannesburg")
        )

    return render_template(
        "dashboard.html",
        user=current_user,
        issues=issues
    )
    
    
@views.route("/issues/<int:issue_id>/edit", methods=["GET", "POST"])
@login_required
def edit_issue(issue_id):

    issue = Issue.query.get_or_404(issue_id)

    # Make sure the issue belongs to the logged-in resident.
    if issue.user_id != current_user.id:
        abort(403)

    if request.method == "POST":
        description = request.form.get("description", "").strip()
        street = request.form.get("street", "").strip()
        contacts = request.form.get("contacts", "").strip()
        status = request.form.get("status", "")

        allowed_statuses = [
            "No progress",
            "In progress",
            "Complete"
        ]

        if not description:
            flash("Issue description cannot be empty.", "error")

        elif len(description) > 1000:
            flash("Issue description is too long.", "error")

        elif not street:
            flash("Street cannot be empty.", "error")

        elif len(street) > 200:
            flash("Street name is too long.", "error")

        elif len(contacts) > 500:
            flash("Contact information is too long.", "error")

        elif status not in allowed_statuses:
            flash("Invalid issue status.", "error")

        else:
            issue.description = description
            issue.street = street
            issue.contacts = contacts or None
            issue.status = status

            db.session.commit()

            flash("Issue updated successfully.", "success")
            return redirect(url_for("views.dashboard"))

    return render_template(
        "edit_issue.html",
        issue=issue,
        user=current_user
    )



@views.route("/issues/<int:issue_id>/delete", methods=["POST"])
@login_required
def delete_issue(issue_id):

    issue = Issue.query.get_or_404(issue_id)

    # Only the resident who reported the issue can delete it.
    if issue.user_id != current_user.id:
        abort(403)

    db.session.delete(issue)
    db.session.commit()

    flash("Issue deleted successfully.", "success")

    return redirect(url_for("views.dashboard"))
