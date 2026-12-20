from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Auteur(models.Model):
    """Un auteur peut avoir écrit plusieurs livres (relation 1-N)."""

    prenom = models.CharField("prénom", max_length=100)
    nom = models.CharField("nom", max_length=100)
    date_naissance = models.DateField("date de naissance", null=True, blank=True)
    nationalite = models.CharField("nationalité", max_length=100, blank=True)
    biographie = models.TextField("biographie", blank=True)

    class Meta:
        ordering = ["nom", "prenom"]
        verbose_name = "auteur"
        verbose_name_plural = "auteurs"

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def get_absolute_url(self):
        return reverse("catalogue:auteur_detail", args=[self.pk])


class Livre(models.Model):
    """Un livre est écrit par un auteur (ForeignKey) et lu par plusieurs lecteurs (ManyToMany)."""

    GENRES = [
        ("roman", "Roman"),
        ("poesie", "Poésie"),
        ("theatre", "Théâtre"),
        ("essai", "Essai"),
        ("sf", "Science-fiction"),
        ("policier", "Policier"),
        ("bd", "Bande dessinée"),
        ("autre", "Autre"),
    ]

    titre = models.CharField("titre", max_length=200)
    auteur = models.ForeignKey(
        Auteur,
        on_delete=models.CASCADE,
        related_name="livres",
        verbose_name="auteur",
    )
    annee_publication = models.PositiveIntegerField(
        "année de publication",
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(2100)],
    )
    genre = models.CharField("genre", max_length=20, choices=GENRES, default="roman")
    isbn = models.CharField("ISBN", max_length=17, unique=True, null=True, blank=True)
    resume = models.TextField("résumé", blank=True)

    class Meta:
        ordering = ["titre"]
        verbose_name = "livre"
        verbose_name_plural = "livres"

    def __str__(self):
        return f"{self.titre} ({self.auteur})"

    def get_absolute_url(self):
        return reverse("catalogue:livre_detail", args=[self.pk])


class Lecteur(models.Model):
    """Un lecteur peut lire plusieurs livres, et un livre peut être lu par plusieurs lecteurs."""

    prenom = models.CharField("prénom", max_length=100)
    nom = models.CharField("nom", max_length=100)
    email = models.EmailField("e-mail", unique=True)
    date_inscription = models.DateField("date d'inscription", auto_now_add=True)
    livres = models.ManyToManyField(
        Livre,
        related_name="lecteurs",
        blank=True,
        verbose_name="livres lus",
    )

    class Meta:
        ordering = ["nom", "prenom"]
        verbose_name = "lecteur"
        verbose_name_plural = "lecteurs"

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def get_absolute_url(self):
        return reverse("catalogue:lecteur_detail", args=[self.pk])
