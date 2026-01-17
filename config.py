import os  # Import du module os pour accéder aux variables d'environnement


class Config:
    """
    Classe de configuration de l'application Flask.
    """

    # Clé secrète utilisée pour sécuriser les formulaires (CSRF)
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "cle_secrete_de_developpement")

    # URI de connexion à la base de données SQLite
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///bmi.db"

    # Désactivation du suivi des modifications pour améliorer les performances
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
