# ISEP-AT - Gestion scolaire

Application Django de gestion scolaire avec un tableau de bord et des espaces pour les etudiants, les cours, les professeurs, les absences, les paiements et les inscriptions.

## Demarrage local

Depuis le dossier du projet, installez les dependances, activez votre environnement virtuel puis lancez :

```powershell
python -m pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py setup_roles
python manage.py createsuperuser
python manage.py runserver
```

La commande `setup_roles` crée les groupes **CONSULTATION**, **ENSEIGNANTS** et **DIRECTION**, puis leur attribue les permissions sur les étudiants et la consultation des enseignants, y compris le modèle historique `professeur` affiché dans l'administration. Affectez ensuite chaque utilisateur au groupe correspondant dans `/admin/`.

Le site sera disponible sur http://127.0.0.1:8000/.

## Interface

Les pages partagent `templates/base.html` et la feuille de style `static/css/style.css`; les interactions et graphiques sont dans `static/js/script.js`. Bootstrap CSS reste utilisé pour les formulaires et utilitaires déjà présents, et Chart.js est chargé par CDN. Le thème clair/sombre et la navigation responsive sont gérés côté navigateur. La page `404.html` personnalisée s'affiche lorsque `DEBUG=False`.

La liste des inscriptions permet de rechercher un étudiant, de filtrer par filière et de parcourir les résultats page par page. Les graphiques utilisent uniquement les données déjà rendues par leurs pages : l’évolution des encaissements figure dans **Paiements**, et le graphique du tableau de bord porte sur les dix dernières inscriptions. Le taux d’absence et les statistiques mensuelles du tableau de bord restent indiqués comme indisponibles, car les données existantes ne permettent pas de les calculer sans modifier le back-end.

## Paiements

La rubrique **Paiements** permet d'enregistrer un paiement avec le nom de l'etudiant, le montant en FCFA, le mode de paiement et son statut. L'historique calcule le total des paiements confirmes et chaque transaction dispose d'un recu imprimable.

Les paiements sont saisis manuellement : aucun paiement en ligne n'est traite par l'application.

## Configuration

Pour un deploiement, configurez les variables d'environnement `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False` et `DJANGO_ALLOWED_HOSTS` avec les noms d'hote autorises. La cle de developpement de secours ne doit jamais etre utilisee en production.
