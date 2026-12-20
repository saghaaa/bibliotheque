# Bibliothèque — gestion des auteurs, des livres et des lecteurs

Application web Django (modèles, vues, URLs, templates) mise en forme avec Bootstrap 5.

## Installation et lancement

```bash
python -m venv venv
source venv/bin/activate          # Windows : venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate          # crée la base SQLite (db.sqlite3)
python manage.py peupler          # (facultatif) données de démonstration
python manage.py createsuperuser  # compte pour l'administration Django
python manage.py runserver
```

- Site : http://127.0.0.1:8000/
- Administration : http://127.0.0.1:8000/admin/
- Tests : `python manage.py test catalogue`

`python manage.py peupler --reset` vide les tables avant de les remplir à nouveau.

## Modèle de données

```
Auteur 1 ────< N Livre N >────< N Lecteur
        ForeignKey        ManyToManyField
```

| Modèle  | Champs principaux | Relation |
|---------|-------------------|----------|
| `Auteur`  | prénom, nom, date de naissance, nationalité, biographie | — |
| `Livre`   | titre, année, genre (choix), ISBN (unique), résumé | `auteur = ForeignKey(Auteur, related_name="livres")` |
| `Lecteur` | prénom, nom, e-mail (unique), date d'inscription | `livres = ManyToManyField(Livre, related_name="lecteurs")` |

Supprimer un auteur supprime ses livres (`on_delete=CASCADE`).

## Fonctionnalités

- **CRUD complet** (liste, détail, ajout, modification, suppression avec confirmation) pour les auteurs, les livres et les lecteurs.
- **Associations** : depuis la fiche d'un livre, ajout ou retrait d'un lecteur ; depuis la fiche d'un lecteur, ajout ou retrait d'un livre ; cases à cocher des livres lus dans le formulaire lecteur.
- **Formulaires** : `ModelForm` avec validation (champs obligatoires, e-mail unique, format ISBN, dates et années pas dans le futur), méthode POST, jeton `{% csrf_token %}`, erreurs affichées sous les champs en style Bootstrap.
- **Affichage dynamique** : compteurs (`annotate(Count(...))`), recherche et filtre par genre, listes vides gérées avec `{% empty %}`.
- **Accueil** : statistiques, derniers livres ajoutés, livres les plus lus.
- **Administration Django** : recherche, filtres, livres en ligne dans la fiche auteur, `filter_horizontal` pour les lectures.
- **Messages flash** après chaque action (framework `messages`).

## Organisation du code

```
bibliotheque/              configuration du projet (settings, urls racine)
catalogue/
    models.py              Auteur, Livre, Lecteur
    forms.py               ModelForm + formulaires d'association
    views.py               vues fonctionnelles (GET / POST)
    urls.py                routes de l'application (namespace « catalogue »)
    admin.py               configuration de l'administration
    tests.py               tests des modèles, vues, formulaires et CSRF
    management/commands/peupler.py   données de démonstration
    templates/catalogue/   pages de l'application (héritent de base.html)
templates/base.html        gabarit commun : navigation, messages, pied de page
```

Les templates héritent tous de `base.html` (`{% extends %}` / `{% block %}`) ; la barre de recherche est un fragment réutilisé avec `{% include %}`, et un seul template `form.html` sert à tous les formulaires.
