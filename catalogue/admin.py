from django.contrib import admin

from .models import Auteur, Lecteur, Livre


class LivreInline(admin.TabularInline):
    model = Livre
    extra = 0
    fields = ["titre", "annee_publication", "genre"]


@admin.register(Auteur)
class AuteurAdmin(admin.ModelAdmin):
    list_display = ["nom", "prenom", "nationalite", "date_naissance", "nombre_livres"]
    search_fields = ["nom", "prenom"]
    list_filter = ["nationalite"]
    inlines = [LivreInline]

    @admin.display(description="Livres")
    def nombre_livres(self, obj):
        return obj.livres.count()


@admin.register(Livre)
class LivreAdmin(admin.ModelAdmin):
    list_display = ["titre", "auteur", "genre", "annee_publication", "isbn"]
    list_filter = ["genre", "auteur"]
    search_fields = ["titre", "auteur__nom", "isbn"]
    autocomplete_fields = ["auteur"]


@admin.register(Lecteur)
class LecteurAdmin(admin.ModelAdmin):
    list_display = ["nom", "prenom", "email", "date_inscription"]
    search_fields = ["nom", "prenom", "email"]
    filter_horizontal = ["livres"]
