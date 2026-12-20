from django.urls import path

from . import views

app_name = "catalogue"

urlpatterns = [
    path("", views.accueil, name="accueil"),
    # Auteurs
    path("auteurs/", views.auteur_liste, name="auteur_liste"),
    path("auteurs/ajouter/", views.auteur_creer, name="auteur_creer"),
    path("auteurs/<int:pk>/", views.auteur_detail, name="auteur_detail"),
    path("auteurs/<int:pk>/modifier/", views.auteur_modifier, name="auteur_modifier"),
    path("auteurs/<int:pk>/supprimer/", views.auteur_supprimer, name="auteur_supprimer"),
    # Livres
    path("livres/", views.livre_liste, name="livre_liste"),
    path("livres/ajouter/", views.livre_creer, name="livre_creer"),
    path("livres/<int:pk>/", views.livre_detail, name="livre_detail"),
    path("livres/<int:pk>/modifier/", views.livre_modifier, name="livre_modifier"),
    path("livres/<int:pk>/supprimer/", views.livre_supprimer, name="livre_supprimer"),
    path("livres/<int:pk>/lecteurs/ajouter/", views.livre_ajouter_lecteur, name="livre_ajouter_lecteur"),
    path("livres/<int:pk>/lecteurs/<int:lecteur_pk>/retirer/", views.livre_retirer_lecteur, name="livre_retirer_lecteur"),
    # Lecteurs
    path("lecteurs/", views.lecteur_liste, name="lecteur_liste"),
    path("lecteurs/ajouter/", views.lecteur_creer, name="lecteur_creer"),
    path("lecteurs/<int:pk>/", views.lecteur_detail, name="lecteur_detail"),
    path("lecteurs/<int:pk>/modifier/", views.lecteur_modifier, name="lecteur_modifier"),
    path("lecteurs/<int:pk>/supprimer/", views.lecteur_supprimer, name="lecteur_supprimer"),
    path("lecteurs/<int:pk>/livres/ajouter/", views.lecteur_ajouter_livre, name="lecteur_ajouter_livre"),
    path("lecteurs/<int:pk>/livres/<int:livre_pk>/retirer/", views.lecteur_retirer_livre, name="lecteur_retirer_livre"),
    path("api/livres/<int:pk>/", views.LivreDetailApi.as_view(), name="api_livre_detail"),
    path("api/livres/", views.LivreListApi.as_view(), name="api_livre_liste"),
    path("api/gen/livres/<int:pk>/", views.LivreDetailGenApi.as_view(), name="api_livre_detail_gen"),
]
