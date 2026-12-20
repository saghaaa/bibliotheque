import re
from datetime import date

from django import forms

from .models import Auteur, Lecteur, Livre


class BootstrapMixin:
    """Ajoute automatiquement les classes CSS Bootstrap aux champs du formulaire."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxSelectMultiple):
                continue
            css = "form-select" if isinstance(widget, (forms.Select, forms.SelectMultiple)) else "form-control"
            widget.attrs["class"] = f"{widget.attrs.get('class', '')} {css}".strip()

    def full_clean(self):
        """Après validation, marque les champs en erreur avec la classe Bootstrap « is-invalid »."""
        super().full_clean()
        for name in self.errors:
            if name in self.fields:
                widget = self.fields[name].widget
                widget.attrs["class"] = f"{widget.attrs.get('class', '')} is-invalid".strip()


class AuteurForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Auteur
        fields = ["prenom", "nom", "date_naissance", "nationalite", "biographie"]
        widgets = {
            "date_naissance": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "biographie": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_date_naissance(self):
        d = self.cleaned_data.get("date_naissance")
        if d and d > date.today():
            raise forms.ValidationError("La date de naissance ne peut pas être dans le futur.")
        return d


class LivreForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Livre
        fields = ["titre", "auteur", "annee_publication", "genre", "isbn", "resume"]
        widgets = {"resume": forms.Textarea(attrs={"rows": 4})}

    def clean_isbn(self):
        isbn = self.cleaned_data.get("isbn")
        if not isbn:
            return None  # plusieurs livres peuvent ne pas avoir d'ISBN
        chiffres = re.sub(r"[-\s]", "", isbn)
        if not re.fullmatch(r"\d{9}[\dXx]|\d{13}", chiffres):
            raise forms.ValidationError("L'ISBN doit comporter 10 ou 13 chiffres (tirets autorisés).")
        return isbn

    def clean_annee_publication(self):
        annee = self.cleaned_data.get("annee_publication")
        if annee and annee > date.today().year:
            raise forms.ValidationError("L'année de publication ne peut pas être dans le futur.")
        return annee


class LecteurForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Lecteur
        fields = ["prenom", "nom", "email", "livres"]
        widgets = {"livres": forms.CheckboxSelectMultiple}


class AjoutLivreForm(BootstrapMixin, forms.Form):
    """Formulaire simple pour associer un livre existant à un lecteur."""

    livre = forms.ModelChoiceField(queryset=Livre.objects.none(), label="Livre")

    def __init__(self, *args, lecteur=None, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Livre.objects.select_related("auteur")
        if lecteur is not None:
            qs = qs.exclude(lecteurs=lecteur)
        self.fields["livre"].queryset = qs


class AjoutLecteurForm(BootstrapMixin, forms.Form):
    """Formulaire simple pour associer un lecteur existant à un livre."""

    lecteur = forms.ModelChoiceField(queryset=Lecteur.objects.none(), label="Lecteur")

    def __init__(self, *args, livre=None, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Lecteur.objects.all()
        if livre is not None:
            qs = qs.exclude(livres=livre)
        self.fields["lecteur"].queryset = qs
