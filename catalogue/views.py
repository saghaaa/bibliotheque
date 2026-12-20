from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AjoutLecteurForm, AjoutLivreForm, AuteurForm, LecteurForm, LivreForm
from .models import Auteur, Lecteur, Livre

from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import LivreSerializer
from rest_framework.generics import ListAPIView, RetrieveAPIView
# --------------------------------------------------------------------------- #
# Accueil
# --------------------------------------------------------------------------- #
def accueil(request):
    context = {
        "nb_auteurs": Auteur.objects.count(),
        "nb_livres": Livre.objects.count(),
        "nb_lecteurs": Lecteur.objects.count(),
        "derniers_livres": Livre.objects.select_related("auteur").order_by("-id")[:5],
        "livres_populaires": Livre.objects.annotate(nb=Count("lecteurs"))
        .filter(nb__gt=0)
        .select_related("auteur")
        .order_by("-nb", "titre")[:5],
    }
    return render(request, "catalogue/accueil.html", context)


# --------------------------------------------------------------------------- #
# Auteurs
# --------------------------------------------------------------------------- #
def auteur_liste(request):
    q = request.GET.get("q", "").strip()
    auteurs = Auteur.objects.annotate(nb_livres=Count("livres"))
    if q:
        auteurs = auteurs.filter(Q(nom__icontains=q) | Q(prenom__icontains=q))
    return render(request, "catalogue/auteur_liste.html", {"auteurs": auteurs, "q": q})


def auteur_detail(request, pk):
    auteur = get_object_or_404(Auteur, pk=pk)
    livres = auteur.livres.annotate(nb_lecteurs=Count("lecteurs"))
    return render(request, "catalogue/auteur_detail.html", {"auteur": auteur, "livres": livres})


def auteur_creer(request):
    if request.method == "POST":
        form = AuteurForm(request.POST)
        if form.is_valid():
            auteur = form.save()
            messages.success(request, f"L'auteur « {auteur} » a été ajouté.")
            return redirect(auteur)
    else:
        form = AuteurForm()
    return render(request, "catalogue/form.html", {"form": form, "titre": "Ajouter un auteur", "retour": "catalogue:auteur_liste"})


def auteur_modifier(request, pk):
    auteur = get_object_or_404(Auteur, pk=pk)
    if request.method == "POST":
        form = AuteurForm(request.POST, instance=auteur)
        if form.is_valid():
            form.save()
            messages.success(request, f"L'auteur « {auteur} » a été modifié.")
            return redirect(auteur)
    else:
        form = AuteurForm(instance=auteur)
    return render(request, "catalogue/form.html", {"form": form, "titre": f"Modifier « {auteur} »", "objet": auteur})


def auteur_supprimer(request, pk):
    auteur = get_object_or_404(Auteur, pk=pk)
    if request.method == "POST":
        nom = str(auteur)
        auteur.delete()
        messages.success(request, f"L'auteur « {nom} » et ses livres ont été supprimés.")
        return redirect("catalogue:auteur_liste")
    return render(
        request,
        "catalogue/confirmer_suppression.html",
        {
            "objet": auteur,
            "type": "l'auteur",
            "avertissement": f"Ses {auteur.livres.count()} livre(s) seront également supprimés.",
        },
    )


# --------------------------------------------------------------------------- #
# Livres
# --------------------------------------------------------------------------- #
def livre_liste(request):
    q = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "")
    livres = Livre.objects.select_related("auteur").annotate(nb_lecteurs=Count("lecteurs"))
    if q:
        livres = livres.filter(Q(titre__icontains=q) | Q(auteur__nom__icontains=q) | Q(auteur__prenom__icontains=q))
    if genre:
        livres = livres.filter(genre=genre)
    return render(
        request,
        "catalogue/livre_liste.html",
        {"livres": livres, "q": q, "genre": genre, "genres": Livre.GENRES},
    )


def livre_detail(request, pk):
    livre = get_object_or_404(Livre.objects.select_related("auteur"), pk=pk)
    return render(
        request,
        "catalogue/livre_detail.html",
        {
            "livre": livre,
            "lecteurs": livre.lecteurs.all(),
            "form_ajout": AjoutLecteurForm(livre=livre),
        },
    )


def livre_creer(request):
    initial = {}
    if "auteur" in request.GET:  # pré-remplissage depuis la fiche d'un auteur
        initial["auteur"] = request.GET["auteur"]
    if request.method == "POST":
        form = LivreForm(request.POST)
        if form.is_valid():
            livre = form.save()
            messages.success(request, f"Le livre « {livre.titre} » a été ajouté.")
            return redirect(livre)
    else:
        form = LivreForm(initial=initial)
    return render(request, "catalogue/form.html", {"form": form, "titre": "Ajouter un livre", "retour": "catalogue:livre_liste"})


def livre_modifier(request, pk):
    livre = get_object_or_404(Livre, pk=pk)
    if request.method == "POST":
        form = LivreForm(request.POST, instance=livre)
        if form.is_valid():
            form.save()
            messages.success(request, f"Le livre « {livre.titre} » a été modifié.")
            return redirect(livre)
    else:
        form = LivreForm(instance=livre)
    return render(request, "catalogue/form.html", {"form": form, "titre": f"Modifier « {livre.titre} »", "objet": livre})


def livre_supprimer(request, pk):
    livre = get_object_or_404(Livre, pk=pk)
    if request.method == "POST":
        titre = livre.titre
        livre.delete()
        messages.success(request, f"Le livre « {titre} » a été supprimé.")
        return redirect("catalogue:livre_liste")
    return render(request, "catalogue/confirmer_suppression.html", {"objet": livre, "type": "le livre"})


@require_POST
def livre_ajouter_lecteur(request, pk):
    livre = get_object_or_404(Livre, pk=pk)
    form = AjoutLecteurForm(request.POST, livre=livre)
    if form.is_valid():
        lecteur = form.cleaned_data["lecteur"]
        livre.lecteurs.add(lecteur)
        messages.success(request, f"{lecteur} a été ajouté aux lecteurs de « {livre.titre} ».")
    else:
        messages.error(request, "Sélection invalide.")
    return redirect(livre)


@require_POST
def livre_retirer_lecteur(request, pk, lecteur_pk):
    livre = get_object_or_404(Livre, pk=pk)
    lecteur = get_object_or_404(Lecteur, pk=lecteur_pk)
    livre.lecteurs.remove(lecteur)
    messages.info(request, f"{lecteur} a été retiré des lecteurs de « {livre.titre} ».")
    return redirect(livre)


# --------------------------------------------------------------------------- #
# Lecteurs
# --------------------------------------------------------------------------- #
def lecteur_liste(request):
    q = request.GET.get("q", "").strip()
    lecteurs = Lecteur.objects.annotate(nb_livres=Count("livres"))
    if q:
        lecteurs = lecteurs.filter(Q(nom__icontains=q) | Q(prenom__icontains=q) | Q(email__icontains=q))
    return render(request, "catalogue/lecteur_liste.html", {"lecteurs": lecteurs, "q": q})


def lecteur_detail(request, pk):
    lecteur = get_object_or_404(Lecteur, pk=pk)
    return render(
        request,
        "catalogue/lecteur_detail.html",
        {
            "lecteur": lecteur,
            "livres": lecteur.livres.select_related("auteur"),
            "form_ajout": AjoutLivreForm(lecteur=lecteur),
        },
    )


def lecteur_creer(request):
    if request.method == "POST":
        form = LecteurForm(request.POST)
        if form.is_valid():
            lecteur = form.save()  # save() enregistre aussi les relations ManyToMany
            messages.success(request, f"Le lecteur « {lecteur} » a été inscrit.")
            return redirect(lecteur)
    else:
        form = LecteurForm()
    return render(request, "catalogue/form.html", {"form": form, "titre": "Inscrire un lecteur", "retour": "catalogue:lecteur_liste"})


def lecteur_modifier(request, pk):
    lecteur = get_object_or_404(Lecteur, pk=pk)
    if request.method == "POST":
        form = LecteurForm(request.POST, instance=lecteur)
        if form.is_valid():
            form.save()
            messages.success(request, f"Le lecteur « {lecteur} » a été modifié.")
            return redirect(lecteur)
    else:
        form = LecteurForm(instance=lecteur)
    return render(request, "catalogue/form.html", {"form": form, "titre": f"Modifier « {lecteur} »", "objet": lecteur})


def lecteur_supprimer(request, pk):
    lecteur = get_object_or_404(Lecteur, pk=pk)
    if request.method == "POST":
        nom = str(lecteur)
        lecteur.delete()
        messages.success(request, f"Le lecteur « {nom} » a été supprimé.")
        return redirect("catalogue:lecteur_liste")
    return render(request, "catalogue/confirmer_suppression.html", {"objet": lecteur, "type": "le lecteur"})


@require_POST
def lecteur_ajouter_livre(request, pk):
    lecteur = get_object_or_404(Lecteur, pk=pk)
    form = AjoutLivreForm(request.POST, lecteur=lecteur)
    if form.is_valid():
        livre = form.cleaned_data["livre"]
        lecteur.livres.add(livre)
        messages.success(request, f"« {livre.titre} » a été ajouté aux lectures de {lecteur}.")
    else:
        messages.error(request, "Sélection invalide.")
    return redirect(lecteur)


@require_POST
def lecteur_retirer_livre(request, pk, livre_pk):
    lecteur = get_object_or_404(Lecteur, pk=pk)
    livre = get_object_or_404(Livre, pk=livre_pk)
    lecteur.livres.remove(livre)
    messages.info(request, f"« {livre.titre} » a été retiré des lectures de {lecteur}.")
    return redirect(lecteur)

class LivreDetailApi(APIView):
    def get(self, request, pk):
        livre = get_object_or_404(Livre, pk=pk)    # 1. chercher le livre
        serializer = LivreSerializer(livre)        # 2. le transformer en JSON
        return Response(serializer.data)           # 3. le renvoyer


class LivreDetailApi(APIView):
    def get(self, request, pk):
        livre = get_object_or_404(Livre, pk=pk)    # 1. chercher le livre
        serializer = LivreSerializer(livre)        # 2. le transformer en JSON
        return Response(serializer.data)           # 3. le renvoyer


class LivreListApi(ListAPIView):
    serializer_class = LivreSerializer

    def get_queryset(self):
        livres = Livre.objects.all()
        annee_max = self.request.query_params.get("annee_max")
        if annee_max is not None:
            livres = livres.filter(annee_publication__lt=annee_max)
        return livres


class LivreDetailGenApi(RetrieveAPIView):
    queryset = Livre.objects.all()
    serializer_class = LivreSerializer