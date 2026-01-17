from flask import Flask, render_template, redirect, url_for, flash  # Import des fonctions Flask
from typing import Tuple  # Pour les types de retour multiples
import os  # Pour accéder aux variables d'environnement

from config import Config  # Configuration de l'application
from models import db, BMIRecord  # Base de données et modèle
from forms import BMIForm  # Formulaire Flask-WTF

# ---------------------------------------------------
# Création de l'application Flask
# ---------------------------------------------------
app: Flask = Flask(__name__)

# ---------------------------------------------------
# Configuration de l'application
# ---------------------------------------------------
# On charge depuis Config ou variables d'environnement
app.config.from_object(Config)

# Pour Render, si on veut utiliser PostgreSQL, DATABASE_URL doit être défini
# Sinon on utilise SQLite temporaire dans /tmp
database_url = os.environ.get("DATABASE_URL")
if database_url:
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    # SQLite temporaire (Render permet d'écrire dans /tmp)
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///tmp/data.db"

# Désactive les notifications de modification
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Clé secrète pour les formulaires
app.config['SECRET_KEY'] = os.environ.get("SECRET_KEY", "dev_secret_key")

# ---------------------------------------------------
# Initialisation de la base de données avec Flask
# ---------------------------------------------------
db.init_app(app)

# ---------------------------------------------------
# Fonctions pour calculer l'IMC et générer les conseils
# ---------------------------------------------------
def calculate_bmi(weight: float, height: float) -> float:
    """Calcul de l'IMC"""
    return weight / (height ** 2)

def generate_detailed_advice(bmi: float, age: int, gender: str, conditions: str | None) -> Tuple[str, str]:
    """Retourne la catégorie d'IMC et des conseils détaillés"""
    if bmi < 18.5:
        category = "Insuffisance pondérale"
        advice = "Votre IMC indique une insuffisance pondérale..."
    elif 18.5 <= bmi < 25:
        category = "Poids normal"
        advice = "Votre IMC est normal..."
    elif 25 <= bmi < 30:
        category = "Surpoids"
        advice = "Votre IMC indique un surpoids..."
    else:
        category = "Obésité"
        advice = "Votre IMC indique une obésité..."

    if conditions:
        advice += f"\n⚠️ Conditions déclarées : {conditions}"

    return category, advice

# ---------------------------------------------------
# Route principale : formulaire et historique
# ---------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    form: BMIForm = BMIForm()
    if form.validate_on_submit():
        # Récupération des données
        first_name = form.first_name.data
        last_name = form.last_name.data
        weight = form.weight.data
        height = form.height.data
        age = form.age.data
        gender = form.gender.data
        health_conditions = form.health_conditions.data

        # Calcul de l'IMC et génération des conseils
        bmi_value = round(calculate_bmi(weight, height), 2)
        category, advice = generate_detailed_advice(bmi_value, age, gender, health_conditions)

        # Création et sauvegarde du record
        record = BMIRecord(
            first_name=first_name,
            last_name=last_name,
            weight=weight,
            height=height,
            age=age,
            gender=gender,
            health_conditions=health_conditions,
            bmi=bmi_value,
            category=category,
            advice=advice
        )
        db.session.add(record)
        db.session.commit()

        flash("Calcul de l’IMC effectué et enregistré avec succès.", "success")
        return redirect(url_for("result", record_id=record.id))

    # Affichage de la page principale
    return render_template(
        "index.html",
        form=form,
        records=BMIRecord.query.order_by(BMIRecord.created_at.desc()).all()
    )

# ---------------------------------------------------
# Route pour afficher le détail d'un record
# ---------------------------------------------------
@app.route("/record/<int:record_id>")
def result(record_id: int):
    record = BMIRecord.query.get_or_404(record_id)
    return render_template("record_detail.html", record=record)

# ---------------------------------------------------
# Crée les tables si elles n'existent pas (au démarrage)
# ---------------------------------------------------
with app.app_context():
    db.create_all()

# ---------------------------------------------------
# Export pour Render / gunicorn
# ---------------------------------------------------
# Render s'attend à trouver l'objet Flask nommé "app" ou "application"
application = app
