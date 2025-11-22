from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import User, TalentProfile, EmployerProfile, db
from werkzeug.security import generate_password_hash

admin_bp = Blueprint('admin_bp', __name__, url_prefix='/admin')

# ----------------------------
# Dashboard
# ----------------------------
@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'Admin':
        flash("Access denied.", "danger")
        return redirect(url_for('general_bp.index'))

    total_users = User.query.count()
    total_talents = User.query.filter_by(role='talent').count()
    total_employers = User.query.filter_by(role='employer').count()
    
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                           total_users=total_users,
                           total_talents=total_talents,
                           total_employers=total_employers,
                           recent_users=recent_users)


# ----------------------------
# Manage Users
# ----------------------------
@admin_bp.route('/manage-users')
@login_required
def manage_users():
    if current_user.role != 'Admin':
        flash("Access denied.", "danger")
        return redirect(url_for('general_bp.index'))

    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/manage_users.html', users=users)


# ----------------------------
# Profile view
# ----------------------------
@admin_bp.route('/profile')
@login_required
def profile():
    return render_template('admin/profile.html', user=current_user)


# ----------------------------
# Edit Profile
# ----------------------------
@admin_bp.route('/edit-profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        if not name or not email:
            flash("Name and Email are required.", "danger")
            return redirect(url_for('admin_bp.edit_profile'))

        existing_email = User.query.filter(User.email == email, User.id != current_user.id).first()
        if existing_email:
            flash("Email already in use.", "danger")
            return redirect(url_for('admin_bp.edit_profile'))

        current_user.name = name
        current_user.email = email
        if password:
            current_user.password = generate_password_hash(password)

        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for('admin_bp.profile'))

    return render_template('admin/edit_profile.html', user=current_user)

# ----------------------------
#  Update Status
# ----------------------------
@admin_bp.route('/update-status/<int:user_id>', methods=['POST'])
@login_required
def update_status(user_id):
    if current_user.role != 'Admin':
        flash("Access denied.", "danger")
        return redirect(url_for('general_bp.index'))

    user = User.query.get_or_404(user_id)

    if user.id == current_user.id:
        flash("You cannot change your own status.", "warning")
        return redirect(url_for('admin_bp.manage_users'))

    new_status = request.form.get('status')
    if new_status not in ['Active', 'Suspended', 'Banned']:
        flash("Invalid status.", "danger")
        return redirect(url_for('admin_bp.manage_users'))

    user.status = new_status
    db.session.commit()
    flash(f"{user.name}'s status updated to {new_status}.", "success")
    return redirect(url_for('admin_bp.manage_users'))



# ----------------------------
# Register New Admin
# ----------------------------
@admin_bp.route('/register', methods=['GET', 'POST'])
@login_required
def register_admin():
    if current_user.role != 'Admin':
        flash("Access denied.", "danger")
        return redirect(url_for('general_bp.index'))

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for('admin_bp.register_admin'))

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already exists.", "danger")
            return redirect(url_for('admin_bp.register_admin'))

        new_admin = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role='Admin'
        )
        db.session.add(new_admin)
        db.session.commit()
        flash("New admin registered successfully.", "success")
        return redirect(url_for('admin_bp.manage_users'))

    return render_template('admin/register_admin.html')


# ----------------------------
# Site Settings placeholder
# ----------------------------
# Since we removed SiteSettings table, we can keep a simple route if needed
@admin_bp.route('/site-settings')
@login_required
def site_settings():
    flash("Site settings page placeholder (no database).", "info")
    return render_template('admin/site_settings.html')
