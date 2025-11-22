from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from app.models import db, User, TalentProfile, Application, Job
import os
from app.models import Portfolio, PortfolioItem

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


talent_bp = Blueprint('talent_bp', __name__, template_folder='templates/talents')

# --------------------------
# Talent Dashboard
# --------------------------
@talent_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'Talent':
        return "Access Denied", 403
    talent_profile = current_user.talent_profile

    applications = Application.query.filter_by(talent_id=current_user.id).all()

    # Optionally, fetch recent jobs (not applied to yet)
    applied_job_ids = [app.job_id for app in applications]
    recent_jobs = Job.query.filter(Job.id.notin_(applied_job_ids), Job.status=='active').order_by(Job.posted_at.desc()).all()

    return render_template('talents/dashboard.html',
                           talent=current_user,
                           talent_profile=talent_profile,
                           applications=applications,
                           recent_jobs=recent_jobs)

#----------------------------------------------------------
#   EDIT PROFILE
#----------------------------------------------------------
@talent_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if current_user.role != "Talent":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    talent_profile = current_user.talent_profile
    if not talent_profile:
        talent_profile = TalentProfile(user_id=current_user.id)
        db.session.add(talent_profile)
        db.session.commit()

    if request.method == "POST":
        # ... handle form submission, validations, photo uploads ...
        # same as your previous profile POST code
        pass

    return render_template("talents/edit_profile.html",
                           user=current_user,
                           talent_profile=talent_profile)

# ----------------------------------------------------------
#   PROFILE 
#----------------------------------------------------------

@talent_bp.route('/profile')
@login_required
def view_profile():
    if current_user.role != "Talent":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    talent_profile = current_user.talent_profile
    if not talent_profile:
        talent_profile = TalentProfile(user_id=current_user.id)
        db.session.add(talent_profile)
        db.session.commit()

    return render_template("talents/profile.html",
                           user=current_user,
                           talent_profile=talent_profile)

# ==========================================================================================
#   TALENT PORTFOLIO — UTILITIES
# ==========================================================================================
def get_or_create_portfolio(talent_profile):
    if not talent_profile.portfolio:
        portfolio = Portfolio(talent_id=talent_profile.id)
        db.session.add(portfolio)
        db.session.commit()
    return talent_profile.portfolio

# ==========================================================================================
#   ADD PORTFOLIO ITEM
#   /talent/portfolio/add
# ==========================================================================================
@talent_bp.route('/portfolio/add', methods=['GET', 'POST'])
@login_required
def add_portfolio_item():
    talent_profile = current_user.talent_profile
    if not talent_profile:
        flash("Talent profile not found.", "danger")
        return redirect(url_for('talent_bp.edit_profile'))

    portfolio = get_or_create_portfolio(talent_profile)

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        project_link = request.form.get("project_link")

        # ----- Image Upload -----
        image = request.files.get("image")
        image_path = None
        if image and image.filename != "":
            filename = secure_filename(image.filename)
            # store a forward-slash path (URL-friendly) but save using os.path.join
            image_path = f"uploads/portfolio_images/{filename}"
            save_path = os.path.join(current_app.static_folder, 'uploads', 'portfolio_images', filename)
            image.save(save_path)

        # ----- Save Item -----
        new_item = PortfolioItem(
            portfolio_id=portfolio.id,
            title=title,
            description=description,
            project_link=project_link,
            image_path=image_path
        )
        db.session.add(new_item)
        db.session.commit()

        flash("Portfolio item added!", "success")
        return redirect(url_for('talent_bp.portfolio'))

    return render_template("talents/add_item.html")


# ==========================================================================================
#   EDIT PORTFOLIO ITEM
#   /talent/portfolio/edit/<id>
# ==========================================================================================
@talent_bp.route('/portfolio/edit/<int:item_id>', methods=['GET', 'POST'])
@login_required
def edit_portfolio_item(item_id):
    item = PortfolioItem.query.get_or_404(item_id)

    if item.portfolio.talent_id != current_user.talent_profile.id:
        flash("Access denied.", "danger")
        return redirect(url_for('talent_bp.portfolio'))

    if request.method == "POST":
        item.title = request.form.get("title")
        item.description = request.form.get("description")
        item.project_link = request.form.get("project_link")

        image = request.files.get("image")
        if image and image.filename != "":
            filename = secure_filename(image.filename)
            image_path = f"uploads/portfolio_images/{filename}"
            save_path = os.path.join(current_app.static_folder, 'uploads', 'portfolio_images', filename)
            image.save(save_path)
            item.image_path = image_path

        db.session.commit()
        flash("Portfolio item updated!", "success")
        return redirect(url_for('talent_bp.portfolio'))

    return render_template("talents/edit_item.html", item=item)


# ==========================================================================================
#   DELETE PORTFOLIO ITEM
#   /talent/portfolio/delete/<id>
# ==========================================================================================
@talent_bp.route('/portfolio/delete/<int:item_id>')
@login_required
def delete_portfolio_item(item_id):
    item = PortfolioItem.query.get_or_404(item_id)

    if item.portfolio.talent_id != current_user.talent_profile.id:
        flash("Access denied.", "danger")
        return redirect(url_for('talent_bp.portfolio'))

    db.session.delete(item)
    db.session.commit()
    flash("Item deleted.", "info")
    return redirect(url_for('talent_bp.portfolio'))


# ==========================================================================================
#   TALENT PORTFOLIO LIST
#   /talent/portfolio
# ==========================================================================================
@talent_bp.route('/portfolio')
@login_required
def portfolio():
    if current_user.role != "Talent":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    talent_profile = current_user.talent_profile
    if not talent_profile:
        flash("Talent profile not found.", "danger")
        return redirect(url_for('talent_bp.edit_profile'))

    portfolio = talent_profile.portfolio
    portfolio_items = portfolio.items if portfolio else []

    return render_template("talents/portfolio.html",
                           user=current_user,
                           items=portfolio_items)

# ==========================================================================================
#   TALENT APPLICATIONS
#   /talent/applications
# ==========================================================================================
@talent_bp.route('/applications')
@login_required
def applications():
    if current_user.role != "Talent":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    # Fetch all applications by this user
    apps = current_user.applications  # Uses the relationship in User model

    return render_template("talents/applications.html",
                           user=current_user,
                           applications=apps)

# ==========================================================================================
#   BROWSE JOBS
#   /talent/jobs
# ==========================================================================================
@talent_bp.route('/jobs')
@login_required
def browse_jobs():
    if current_user.role != "Talent":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    # Fetch all active jobs
    jobs = Job.query.filter_by(status="active").all()

    return render_template("talents/browse_jobs.html",
                           user=current_user,
                           jobs=jobs)

# ==========================================================================================
#   APPLY FOR A JOB
#   /talent/jobs/apply/<job_id>
# ==========================================================================================
@talent_bp.route('/jobs/apply/<int:job_id>', methods=['POST'])
@login_required
def apply_job(job_id):
    if current_user.role != "Talent":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    job = Job.query.get_or_404(job_id)

    # Check if already applied
    existing_app = Application.query.filter_by(job_id=job.id, talent_id=current_user.id).first()
    if existing_app:
        flash("You have already applied for this job.", "info")
        return redirect(url_for('talent_bp.browse_jobs'))

    # Create a new application
    new_app = Application(
        job_id=job.id,
        talent_id=current_user.id,
        cover_letter="",  # optional: can add a form later
        resume_link=""    # optional: can add a form later
    )
    db.session.add(new_app)
    db.session.commit()

    flash("Application submitted successfully!", "success")
    return redirect(url_for('talent_bp.browse_jobs'))
