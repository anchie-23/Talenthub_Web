from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os

from app.models import db, Job, EmployerProfile

employer_bp = Blueprint('employer_bp', __name__, url_prefix='/employer')


# ------------------------------
# DASHBOARD
# /employer/dashboard
# ------------------------------
@employer_bp.route('/dashboard')
@login_required
def dashboard():
    # Only allow Employers to access
    if current_user.role != "Employer":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    employer = current_user
    recent_jobs = Job.query.filter_by(employer_id=employer.id)\
                           .order_by(Job.posted_at.desc())\
                           .limit(5)\
                           .all()

    return render_template("employers/dashboard.html",  # updated template path
                           employer=employer,
                           recent_jobs=recent_jobs)

# ===============================
# Add New Job (Create Job Posting)
# ===============================
@employer_bp.route('/add-job', methods=['GET', 'POST'])
@login_required
def add_job():
    from app.models import db, Job

    if current_user.role != "Employer":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        salary = request.form.get("salary")
        requirements = request.form.get("requirements")
        deadline = request.form.get("deadline")  # expects YYYY-MM-DD format

        if not title or not description:
            flash("Title and description are required.", "danger")
            return redirect(url_for('employer_bp.add_job'))

        # Convert deadline string to datetime object if provided
        from datetime import datetime
        deadline_date = datetime.strptime(deadline, "%Y-%m-%d") if deadline else None

        new_job = Job(
            title=title,
            description=description,
            salary=salary,
            requirements=requirements,
            deadline=deadline_date,
            employer_id=current_user.id
        )

        db.session.add(new_job)
        db.session.commit()
        flash("Job posted successfully!", "success")
        return redirect(url_for('employer_bp.dashboard'))

    return render_template("employers/add_job.html")


# ------------------------------
# VIEW ALL JOBS
# /employer/jobs
# ------------------------------
@employer_bp.route('/jobs')
@login_required
def jobs():
    if current_user.role != "Employer":
        flash("Access denied.", "danger")
        return redirect(url_for("general_bp.index"))

    # Fetch all jobs created by this employer
    all_jobs = Job.query.filter_by(employer_id=current_user.id).order_by(Job.posted_at.desc()).all()

    return render_template("employers/jobs.html", jobs=all_jobs)

# ------------------------------
# VIEW JOB DETAILS
# /employer/job/<int:job_id>
# ------------------------------

@employer_bp.route('/job/<int:job_id>')
@login_required
def view_job(job_id):
    # Get the job
    job = Job.query.get(job_id)

    # If the job doesn't exist
    if not job:
        flash("Job not found.", "error")
        return redirect(url_for('employer_bp.jobs'))

    # Optional: Check if this job belongs to the logged-in employer
    if current_user.role == "Employer" and job.employer_id != current_user.id:
        flash("You are not allowed to view this job.", "error")
        return redirect(url_for('employer_bp.jobs'))

    return render_template('employers/view_job.html', job=job)


# ----------------------------
# Profile view
# ----------------------------

@employer_bp.route('/profile')
@login_required
def profile():
    employer = current_user  # assuming employers are users
    return render_template('employers/profile.html', employer=employer)

# ----------------------------
# Edit Profile
@employer_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    employer = current_user

    # Make sure they have a profile entry
    if not employer.employer_profile:
        # Create a blank profile row if missing
        new_profile = EmployerProfile(
            user_id=employer.id,
            company_name="",
            location="",
            website=""
        )
        db.session.add(new_profile)
        db.session.commit()

    profile = employer.employer_profile

    if request.method == 'POST':
        profile.company_name = request.form.get('company_name')
        profile.location = request.form.get('location')
        profile.website = request.form.get('website')

        # OPTIONAL: Update profile photo
        profile_photo = request.files.get('profile_photo')
        cover_photo = request.files.get('cover_photo')

        if profile_photo:
            filename = secure_filename(profile_photo.filename)
            save_path = os.path.join(current_app.static_folder, 'uploads', filename)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            profile_photo.save(save_path)
            employer.profile_photo = f"uploads/{filename}"

        if cover_photo:
            filename = secure_filename(cover_photo.filename)
            save_path = os.path.join(current_app.static_folder, 'uploads', filename)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            cover_photo.save(save_path)
            employer.cover_photo = f"uploads/{filename}"

        db.session.commit()

        flash("Profile updated successfully!", "success")
        return redirect(url_for('employer_bp.profile'))

    return render_template('employers/edit_profile.html', employer=employer, profile=profile)

