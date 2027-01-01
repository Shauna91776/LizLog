from flask import (
    Blueprint,
    render_template,
    request,
    flash,
    redirect,
    url_for,
    abort,
    current_app,
    send_from_directory
)
from flask_login import login_required, current_user
from datetime import timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from sqlalchemy.exc import SQLAlchemyError

from .models import Issue
from . import db
from .image_utils import validate_image, generate_image_filename


views = Blueprint("views", __name__)


@views.route("/", methods=["GET", "POST"])
@login_required
def dashboard():

    if request.method == "POST":
        description = request.form.get("description", "").strip()
        street = request.form.get("street", "").strip()
        contacts = request.form.get("contacts", "").strip()
        image_file = request.files.get("image")

        image_filename = None
        image_invalid = False

        # Validate uploaded image
        if image_file and image_file.filename:
            if not validate_image(image_file):
                image_invalid = True
            else:
                image_filename = generate_image_filename(image_file)

        # Validate form fields
        if image_invalid:
            flash(
                "Invalid image. Please upload a JPG, PNG or WebP file.",
                "error"
            )

        elif not description:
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
                image=image_filename,
                user_id=current_user.id
            )

            upload_path = Path(current_app.config["UPLOAD_FOLDER"])
            saved_image_path = None

            try:
                # Save image if one was uploaded
                if image_filename:
                    saved_image_path = upload_path / image_filename
                    image_file.save(saved_image_path)

                # Save issue to database
                db.session.add(new_issue)
                db.session.commit()

            except (OSError, SQLAlchemyError):
                db.session.rollback()

                # Remove image if database operation fails
                if saved_image_path and saved_image_path.is_file():
                    try:
                        saved_image_path.unlink()
                    except OSError:
                        current_app.logger.exception(
                            "Could not remove image after failed issue creation."
                        )

                flash(
                    "Unable to report issue. Please try again.",
                    "error"
                )

            else:
                flash("Issue reported successfully.", "success")
                return redirect(url_for("views.dashboard"))

    # Retrieve only the logged-in user's issues
    issues = Issue.query.filter_by(
        user_id=current_user.id
    ).order_by(Issue.date_created.desc()).all()

    # Convert timestamps to South African time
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

    image_path = None

    if issue.image:
        upload_folder = Path(
            current_app.config["UPLOAD_FOLDER"]
        ).resolve()

        candidate_path = (upload_folder / issue.image).resolve()

        # Only allow deletion of files directly inside the upload folder.
        if candidate_path.parent == upload_folder:
            image_path = candidate_path

    db.session.delete(issue)
    db.session.commit()

    # Delete the image after the database deletion succeeds.
    if image_path and image_path.is_file():
        try:
            image_path.unlink()
        except OSError:
            current_app.logger.exception(
                "Could not delete image for issue %s",
                issue_id
            )

    flash("Issue deleted successfully.", "success")

    return redirect(url_for("views.dashboard"))

@views.route("/issues/<int:issue_id>/image")
@login_required
def view_issue_image(issue_id):

    issue = Issue.query.get_or_404(issue_id)

    # Residents can only view their own issue images.
    # Admins can view images belonging to any issue.
    if issue.user_id != current_user.id and current_user.role != "admin":
        abort(403)

    if not issue.image:
        abort(404)

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        issue.image
    )