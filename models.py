from flask_sqlalchemy import SQLAlchemy  # Import de SQLAlchemy pour gérer la base de données
from datetime import datetime  # Import pour gérer les dates
from typing import Optional  # Import pour les types optionnels

# Création de l'instance SQLAlchemy
db: SQLAlchemy = SQLAlchemy()


class BMIRecord(db.Model):
    """
    Modèle représentant un enregistrement de calcul d'IMC dans la base de données.
    """
    __tablename__ = "bmi_records"  # Nom de la table dans la base de données

    # Identifiant unique de l'enregistrement
    id: int = db.Column(db.Integer, primary_key=True)

    # Informations d'identité de l'utilisateur
    first_name: str = db.Column(db.String(50), nullable=False)  # Prénom
    last_name: str = db.Column(db.String(50), nullable=False)   # Nom

    # Données saisies par l'utilisateur
    weight: float = db.Column(db.Float, nullable=False)         # Poids en kilogrammes
    height: float = db.Column(db.Float, nullable=False)         # Taille en mètres
    age: int = db.Column(db.Integer, nullable=False)            # Âge
    gender: str = db.Column(db.String(10), nullable=False)      # Sexe
    health_conditions: Optional[str] = db.Column(db.Text, nullable=True)  # Conditions médicales connues

    # Résultats calculés
    bmi: float = db.Column(db.Float, nullable=False)            # Indice de Masse Corporelle
    category: str = db.Column(db.String(50), nullable=False)    # Catégorie IMC
    advice: str = db.Column(db.Text, nullable=False)            # Conseils médicaux détaillés

    # Date et heure de création de l'enregistrement
    created_at: datetime = db.Column(db.DateTime, default=datetime.utcnow)
