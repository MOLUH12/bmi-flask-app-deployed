# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, IntegerField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange
from datetime import datetime
import os

# ---------------------------------------------------
# Création de l'application Flask
# ---------------------------------------------------
app = Flask(__name__)

# ---------------------------------------------------
# Configuration de la clé secrète pour la sécurité des formulaires
# ---------------------------------------------------
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_secret_key')

# ---------------------------------------------------
# Configuration de la base de données SQLite temporaire
# Utilisation de /tmp sur Vercel (fonction serverless)
# ---------------------------------------------------
db_path = os.path.join("/tmp", "bmi.db")
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ---------------------------------------------------
# Création de l'objet SQLAlchemy
# ---------------------------------------------------
db = SQLAlchemy(app)

# ---------------------------------------------------
# Modèle de données pour stocker l'historique des IMC
# ---------------------------------------------------
class BMIRecord(db.Model):
    __tablename__ = "bmi_records"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    health_conditions = db.Column(db.String(200))
    weight = db.Column(db.Float)
    height = db.Column(db.Float)
    bmi = db.Column(db.Float)
    category = db.Column(db.String(50))
    advice = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ---------------------------------------------------
# Formulaire Flask-WTF
# ---------------------------------------------------
class BMIForm(FlaskForm):
    first_name = StringField("Prénom", validators=[DataRequired()])
    last_name = StringField("Nom", validators=[DataRequired()])
    age = IntegerField("Âge", validators=[DataRequired(), NumberRange(min=1, max=120)])
    gender = SelectField("Sexe", choices=[("Homme", "Homme"), ("Femme", "Femme")], validators=[DataRequired()])
    health_conditions = TextAreaField("Conditions de santé particulières (optionnel)")
    weight = FloatField("Poids (kg)", validators=[DataRequired(), NumberRange(min=1, max=500)])
    height = FloatField("Taille (m)", validators=[DataRequired(), NumberRange(min=0.5, max=3)])
    submit = SubmitField("Calculer l'IMC")

# ---------------------------------------------------
# Fonction pour calculer l'IMC
# ---------------------------------------------------
def calculate_bmi(weight: float, height: float) -> float:
    return weight / (height ** 2)

# ---------------------------------------------------
# Fonction pour classer l'IMC et donner des conseils détaillés
# ---------------------------------------------------
def classify_bmi(bmi: float) -> tuple[str, str]:
    if bmi < 18.5:
        return (
            "Maigreur",
            "Vous êtes en dessous de la normale. Une alimentation riche en nutriments et un suivi médical sont recommandés."
        )
    elif 18.5 <= bmi < 25:
        return (
            "Poids normal",
            "Votre poids est sain. Maintenez un mode de vie équilibré et continuez les activités physiques régulières."
        )
    elif 25 <= bmi < 30:
        return (
            "Surpoids",
            "Vous êtes en surpoids. Il est conseillé de suivre un régime équilibré et de pratiquer une activité physique régulière."
        )
    else:
        return (
            "Obésité",
            "Vous êtes obèse. Il est fortement recommandé de consulter un professionnel de santé pour un suivi adapté."
        )

# ---------------------------------------------------
# Route principale
# ---------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    form = BMIForm()
    bmi = None
    category = None
    advice = None

    if form.validate_on_submit():
        # Récupération des valeurs du formulaire
        first_name = form.first_name.data
        last_name = form.last_name.data
        age = form.age.data
        gender = form.gender.data
        health_conditions = form.health_conditions.data
        weight = form.weight.data
        height = form.height.data

        # Calcul de l'IMC
        bmi = round(calculate_bmi(weight, height), 2)

        # Classification et conseils
        category, advice = classify_bmi(bmi)

        # Enregistrement dans la base de données
        record = BMIRecord(
            first_name=first_name,
            last_name=last_name,
            age=age,
            gender=gender,
            health_conditions=health_conditions,
            weight=weight,
            height=height,
            bmi=bmi,
            category=category,
            advice=advice
        )
        db.session.add(record)
        db.session.commit()

        # Redirection pour vider le formulaire après soumission
        return redirect(url_for('index'))

    # Récupération de l'historique pour affichage
    records = BMIRecord.query.order_by(BMIRecord.created_at.desc()).all()

    return render_template("index.html", form=form, records=records, bmi=bmi, category=category, advice=advice)

# ---------------------------------------------------
# Création des tables si elles n'existent pas
# ---------------------------------------------------
with app.app_context():
    db.create_all()

# ---------------------------------------------------
# Export de l'application pour Vercel
# ---------------------------------------------------
application = app
