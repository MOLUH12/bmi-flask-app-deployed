from flask_wtf import FlaskForm  # Import de FlaskForm pour créer des formulaires sécurisés
from wtforms import FloatField, IntegerField, SelectField, TextAreaField, SubmitField, StringField
from wtforms.validators import DataRequired, NumberRange, Length


class BMIForm(FlaskForm):
    """
    Formulaire pour la saisie des données nécessaires au calcul de l'IMC.
    """

    # Champ pour le prénom
    first_name: StringField = StringField(
        "Prénom",
        validators=[
            DataRequired(),  # Le champ est obligatoire
            Length(min=2, max=50, message="Le prénom doit contenir entre 2 et 50 caractères.")
        ]
    )

    # Champ pour le nom
    last_name: StringField = StringField(
        "Nom",
        validators=[
            DataRequired(),  # Le champ est obligatoire
            Length(min=2, max=50, message="Le nom doit contenir entre 2 et 50 caractères.")
        ]
    )

    # Champ pour le poids
    weight: FloatField = FloatField(
        "Poids (kg)",
        validators=[
            DataRequired(),  # Le champ est obligatoire
            NumberRange(min=1, max=500, message="Le poids doit être compris entre 1 et 500 kg.")
        ]
    )

    # Champ pour la taille
    height: FloatField = FloatField(
        "Taille (mètres)",
        validators=[
            DataRequired(),  # Le champ est obligatoire
            NumberRange(min=0.5, max=2.5, message="La taille doit être comprise entre 0,5 et 2,5 mètres.")
        ]
    )

    # Champ pour l'âge
    age: IntegerField = IntegerField(
        "Âge",
        validators=[
            DataRequired(),  # Le champ est obligatoire
            NumberRange(min=1, max=120, message="L'âge doit être compris entre 1 et 120 ans.")
        ]
    )

    # Champ pour le sexe
    gender: SelectField = SelectField(
        "Sexe",
        choices=[
            ("male", "Homme"),
            ("female", "Femme"),
            ("other", "Autre")
        ],
        validators=[DataRequired()]  # Le champ est obligatoire
    )

    # Champ pour les conditions médicales connues
    health_conditions: TextAreaField = TextAreaField(
        "Conditions médicales connues (facultatif)"
    )

    # Bouton de soumission du formulaire
    submit: SubmitField = SubmitField("Calculer l’IMC")
