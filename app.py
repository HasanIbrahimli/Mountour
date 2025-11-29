from flask import Flask, render_template, redirect, request, url_for, flash
from flask_login import LoginManager, login_user, login_required, current_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, InfluencerProfile, AgencyProfile, Campaign, CollaborationRequest
from forms import RegisterForm, LoginForm, InfluencerForm, AgencyForm, CampaignForm
from sqlalchemy.exc import SQLAlchemyError
from flask import redirect, url_for, session, jsonify
from models import db, User

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"
app.config["SECRET_KEY"] = "supersecretkey123"

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        user = User(email=form.email.data, password=hashed_pw, account_type=form.account_type.data)
        db.session.add(user)
        db.session.commit()

        if form.account_type.data == "influencer":
            profile = InfluencerProfile(user_id=user.id)
        else:
            profile = AgencyProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()

        flash("Account created, please log in.")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid login credentials")
    return render_template("login.html", form=form)


@app.route("/logout")
def logout():
    logout_user()
    return redirect("/")


@app.route("/dashboard")
@login_required
def dashboard():
    # Simple dashboard listing depending on account type
    if current_user.account_type == "influencer":
        return render_template("influencer_profile.html", profile=current_user.influencer)
    return render_template("agency_profile.html", profile=current_user.agency)


@app.route("/edit_profile", methods=["GET", "POST"])
@login_required
def edit_profile():
    if current_user.account_type == "influencer":
        form = InfluencerForm(obj=current_user.influencer)
        if form.validate_on_submit():
            form.populate_obj(current_user.influencer)
            db.session.commit()
            flash("Profile updated.")
            return redirect(url_for("dashboard"))
        return render_template("edit_influencer.html", form=form)
    else:
        form = AgencyForm(obj=current_user.agency)
        if form.validate_on_submit():
            form.populate_obj(current_user.agency)
            db.session.commit()
            flash("Profile updated.")
            return redirect(url_for("dashboard"))
        return render_template("edit_agency.html", form=form)


@app.route("/create_campaign", methods=["GET", "POST"])
@login_required
def create_campaign():
    if current_user.account_type != "agency":
        flash("Only agencies can create campaigns.")
        return redirect(url_for("dashboard"))
    form = CampaignForm()
    if form.validate_on_submit():
        c = Campaign(
            agency_id=current_user.agency.id,
            title=form.title.data,
            destination=form.destination.data,
            budget=form.budget.data,
            description=form.description.data
        )
        db.session.add(c)
        db.session.commit()
        flash("Campaign created.")
        return redirect(url_for("manage_campaigns"))
    return render_template("create_campaign.html", form=form)


@app.route("/search", methods=["GET", "POST"])
@login_required
def search():
    results = None
    keyword = request.form.get("keyword", "")

    if keyword:
        if current_user.account_type == "influencer":
            results = Campaign.query.filter(Campaign.destination.contains(keyword)).all()
        else:
            results = InfluencerProfile.query.filter(
                InfluencerProfile.niche.contains(keyword) |
                InfluencerProfile.interests.contains(keyword)
            ).all()

    return render_template("search.html", results=results)


@app.route("/send_request/<int:receiver_id>", methods=["POST"])
@login_required
def send_request(receiver_id):
    msg = request.form.get("message", "")
    campaign_id = request.form.get("campaign_id")
    try:
        req = CollaborationRequest(sender_id=current_user.id, receiver_id=receiver_id, message=msg, campaign_id=campaign_id if campaign_id else None)
        db.session.add(req)
        db.session.commit()
        flash("Request sent.")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Failed to send request.")
    return redirect(url_for("dashboard"))


@app.route("/requests")
@login_required
def requests_page():
    incoming = CollaborationRequest.query.filter_by(receiver_id=current_user.id).order_by(CollaborationRequest.id.desc()).all()
    outgoing = CollaborationRequest.query.filter_by(sender_id=current_user.id).order_by(CollaborationRequest.id.desc()).all()
    return render_template("requests.html", incoming=incoming, outgoing=outgoing)


@app.route("/requests/update/<int:req_id>/<string:action>", methods=["POST"])
@login_required
def update_request(req_id, action):
    req = CollaborationRequest.query.get_or_404(req_id)
    if req.receiver_id != current_user.id:
        flash("Not authorized.")
        return redirect(url_for("requests_page"))
    if action not in ("accept", "decline"):
        flash("Invalid action.")
        return redirect(url_for("requests_page"))

    req.status = "accepted" if action == "accept" else "declined"
    db.session.commit()
    flash("Request updated.")
    return redirect(url_for("requests_page"))


@app.route("/campaigns/manage")
@login_required
def manage_campaigns():
    if current_user.account_type != "agency":
        return redirect(url_for("dashboard"))
    campaigns = Campaign.query.filter_by(agency_id=current_user.agency.id).order_by(Campaign.id.desc()).all()
    return render_template("manage_campaigns.html", campaigns=campaigns)


@app.route("/campaigns/edit/<int:camp_id>", methods=["GET", "POST"])
@login_required
def edit_campaign(camp_id):
    if current_user.account_type != "agency":
        return redirect(url_for("dashboard"))
    campaign = Campaign.query.get_or_404(camp_id)
    if campaign.agency_id != current_user.agency.id:
        flash("Not authorized to edit this campaign.")
        return redirect(url_for("manage_campaigns"))
    form = CampaignForm(obj=campaign)
    if form.validate_on_submit():
        campaign.title = form.title.data
        campaign.destination = form.destination.data
        campaign.budget = form.budget.data
        campaign.description = form.description.data
        db.session.commit()
        flash("Campaign updated.")
        return redirect(url_for("manage_campaigns"))
    return render_template("edit_campaign.html", form=form, campaign=campaign)


@app.route("/campaigns/delete/<int:camp_id>", methods=["POST"])
@login_required
def delete_campaign(camp_id):
    if current_user.account_type != "agency":
        return redirect(url_for("dashboard"))
    campaign = Campaign.query.get_or_404(camp_id)
    if campaign.agency_id != current_user.agency.id:
        flash("Not authorized to delete this campaign.")
        return redirect(url_for("manage_campaigns"))
    db.session.delete(campaign)
    db.session.commit()
    flash("Campaign deleted.")
    return redirect(url_for("manage_campaigns"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
@app.route("/delete-account", methods=["POST"])
def delete_account():
    if not current_user.is_authenticated:
        return jsonify({"error": "Not logged in"}), 401

    user = current_user


    if user:
        db.session.delete(user)
        db.session.commit()

    session.clear()
    return jsonify({"message": "Account deleted"}), 200