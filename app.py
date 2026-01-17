from flask import Flask, render_template, redirect, url_for, flash  # Import des fonctions Flask nécessaires
from typing import Tuple  # Import pour les types de retour multiples

from config import Config  # Import de la configuration de l'application
from models import db, BMIRecord  # Import de la base de données et du modèle BMI
from forms import BMIForm  # Import du formulaire


# Création de l'application Flask
app: Flask = Flask(__name__)

# Chargement de la configuration depuis la classe Config
app.config.from_object(Config)

# Initialisation de la base de données avec l'application Flask
db.init_app(app)


def calculate_bmi(weight: float, height: float) -> float:
    """
    Fonction qui calcule l'Indice de Masse Corporelle (IMC).
    Formule : IMC = poids (kg) / (taille (m))²
    """
    return weight / (height ** 2)  # Retourne le calcul de l'IMC


def generate_detailed_advice(bmi: float, age: int, gender: str, conditions: str | None) -> Tuple[str, str]:
    """
    Génère une catégorie d'IMC et des conseils médicaux détaillés
    en fonction de l'IMC et du profil de l'utilisateur.
    """

    # Cas : IMC inférieur à 18.5 → Insuffisance pondérale
    if bmi < 18.5:
        category: str = "Insuffisance pondérale"
        advice: str = (
            "Votre IMC indique une insuffisance pondérale. Sur le plan médical, cela peut être associé à des "
            "carences nutritionnelles, une diminution de l'immunité et un risque accru d'ostéoporose.\n\n"
            "Recommandations médicales :\n"
            "- Augmenter l'apport calorique avec des aliments riches en nutriments (céréales complètes, protéines maigres, bonnes graisses).\n"
            "- Prendre des repas plus fréquents si l'appétit est réduit.\n"
            "- Pratiquer des exercices de renforcement musculaire.\n"
            "- Consulter un médecin ou un nutritionniste en cas de perte de poids inexpliquée.\n\n"
            f"Considérations particulières : Âge {age}, Sexe {gender.capitalize()}."
        )

    # Cas : IMC entre 18.5 et 24.9 → Poids normal
    elif 18.5 <= bmi < 25:
        category = "Poids normal"
        advice = (
            "Votre IMC se situe dans la plage normale, ce qui est associé à un faible risque de maladies "
            "cardiovasculaires, de diabète de type 2 et de troubles musculo-squelettiques.\n\n"
            "Recommandations médicales :\n"
            "- Maintenir une alimentation équilibrée.\n"
            "- Pratiquer au moins 150 minutes d'activité physique modérée par semaine.\n"
            "- Effectuer des bilans de santé réguliers selon votre âge.\n\n"
            f"Considérations particulières : Âge {age}, Sexe {gender.capitalize()}."
        )

    # Cas : IMC entre 25 et 29.9 → Surpoids
    elif 25 <= bmi < 30:
        category = "Surpoids"
        advice = (
            "Votre IMC indique un surpoids, ce qui augmente le risque d'hypertension, de diabète de type 2, "
            "et de maladies cardiovasculaires.\n\n"
            "Recommandations médicales :\n"
            "- Viser une perte de poids progressive (5 à 10 % du poids corporel).\n"
            "- Adopter une alimentation équilibrée pauvre en calories.\n"
            "- Augmenter l'activité physique régulière.\n"
            "- Surveiller la tension artérielle, la glycémie et le cholestérol.\n\n"
            f"Considérations particulières : Âge {age}, Sexe {gender.capitalize()}."
        )

    # Cas : IMC ≥ 30 → Obésité
    else:
        category = "Obésité"
        advice = (
            "Votre IMC indique une obésité, ce qui augmente fortement le risque de maladies cardiovasculaires, "
            "de diabète, d'apnée du sommeil, d'arthrose et de certains cancers.\n\n"
            "Recommandations médicales :\n"
            "- Un programme de prise en charge médicale est fortement recommandé.\n"
            "- Mettre en place une réduction calorique durable.\n"
            "- Introduire progressivement une activité physique adaptée.\n"
            "- Réaliser un dépistage des complications liées à l'obésité.\n"
            "- Dans certains cas, un traitement médicamenteux ou chirurgical peut être envisagé.\n\n"
            f"Considérations particulières : Âge {age}, Sexe {gender.capitalize()}."
        )

    # Si l'utilisateur a indiqué des conditions médicales
    if conditions:
        advice += (
            "\n\n⚠️ Information importante :\n"
            "Vous avez déclaré des conditions médicales existantes. Toute modification de votre mode de vie "
            "doit être réalisée sous la supervision d’un professionnel de santé.\n"
            f"Conditions déclarées : {conditions}"
        )

    # Retourne la catégorie et les conseils
    return category, advice


@app.route("/", methods=["GET", "POST"])
def index():
    """
    Route principale qui affiche le formulaire et traite sa soumission.
    """
    form: BMIForm = BMIForm()  # Création du formulaire

    # Si le formulaire est soumis et valide
    if form.validate_on_submit():
        # Récupération des données validées du formulaire
        first_name: str = form.first_name.data
        last_name: str = form.last_name.data
        weight: float = form.weight.data
        height: float = form.height.data
        age: int = form.age.data
        gender: str = form.gender.data
        health_conditions: str | None = form.health_conditions.data

        # Calcul de l'IMC
        bmi_value: float = round(calculate_bmi(weight, height), 2)

        # Génération de la catégorie et des conseils médicaux détaillés
        category, advice = generate_detailed_advice(bmi_value, age, gender, health_conditions)

        # Création d'un nouvel enregistrement en base de données
        record: BMIRecord = BMIRecord(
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

        # Sauvegarde de l'enregistrement dans la base de données
        db.session.add(record)
        db.session.commit()

        # Message de confirmation pour l'utilisateur
        flash("Calcul de l’IMC effectué et enregistré avec succès.", "success")

        # Redirection vers la page de résultat pour vider automatiquement le formulaire
        return redirect(url_for("result", record_id=record.id))

    # Affichage de la page principale avec l'historique des calculs
    return render_template(
        "index.html",
        form=form,
        records=BMIRecord.query.order_by(BMIRecord.created_at.desc()).all()
    )


@app.route("/record/<int:record_id>")
def result(record_id: int):
    """
    Route qui affiche le détail d'un calcul d'IMC spécifique.
    """
    # Récupération de l'enregistrement correspondant ou erreur 404
    record: BMIRecord | None = BMIRecord.query.get_or_404(record_id)

    # Affichage de la page de détail
    return render_template(
        "record_detail.html",
        record=record
    )


if __name__ == "__main__":
    # Création des tables de la base de données si elles n'existent pas
    with app.app_context():
        db.create_all()

    # Lancement du serveur Flask en mode développement
    app.run(debug=True)
