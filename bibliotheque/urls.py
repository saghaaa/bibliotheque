from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Bibliothèque — administration"
admin.site.site_title = "Bibliothèque"
admin.site.index_title = "Gestion des auteurs, livres et lecteurs"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("catalogue.urls")),
]
