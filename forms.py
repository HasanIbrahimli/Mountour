from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email

class RegisterForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    account_type = SelectField("Account Type", choices=[("influencer", "Influencer"), ("agency", "Agency")])
    submit = SubmitField("Register")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")

class InfluencerForm(FlaskForm):
    name = StringField("Name")
    niche = StringField("Niche")
    audience_size = IntegerField("Audience Size")
    languages = StringField("Languages")
    interests = StringField("Interests")
    social_links = StringField("Social Links")
    submit = SubmitField("Save")

class AgencyForm(FlaskForm):
    company_name = StringField("Company Name")
    country = StringField("Country")
    website = StringField("Website")
    submit = SubmitField("Save")

class CampaignForm(FlaskForm):
    title = StringField("Title")
    destination = StringField("Destination")
    budget = IntegerField("Budget")
    description = TextAreaField("Description")
    submit = SubmitField("Create Campaign")
