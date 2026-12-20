from django.test import Client, TestCase
from django.urls import reverse

from .models import Auteur, Lecteur, Livre


class ModelesTests(TestCase):
    def setUp(self):
        self.auteur = Auteur.objects.create(prenom="Albert", nom="Camus")
        self.livre = Livre.objects.create(titre="La Peste", auteur=self.auteur, annee_publication=1947)
        self.lecteur = Lecteur.objects.create(prenom="Alice", nom="Martin", email="alice@example.com")

    def test_foreign_key(self):
        self.assertEqual(self.auteur.livres.count(), 1)
        self.assertEqual(self.livre.auteur, self.auteur)

    def test_many_to_many(self):
        self.lecteur.livres.add(self.livre)
        self.assertIn(self.lecteur, self.livre.lecteurs.all())

    def test_suppression_auteur_supprime_livres(self):
        self.auteur.delete()
        self.assertFalse(Livre.objects.exists())


class VuesTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.auteur = Auteur.objects.create(prenom="Victor", nom="Hugo")
        self.livre = Livre.objects.create(titre="Les Misérables", auteur=self.auteur)
        self.lecteur = Lecteur.objects.create(prenom="Bruno", nom="Durand", email="bruno@example.com")

    def test_pages_repondent(self):
        urls = [
            reverse("catalogue:accueil"),
            reverse("catalogue:auteur_liste"), reverse("catalogue:auteur_creer"),
            reverse("catalogue:auteur_detail", args=[self.auteur.pk]),
            reverse("catalogue:auteur_modifier", args=[self.auteur.pk]),
            reverse("catalogue:auteur_supprimer", args=[self.auteur.pk]),
            reverse("catalogue:livre_liste"), reverse("catalogue:livre_creer"),
            reverse("catalogue:livre_detail", args=[self.livre.pk]),
            reverse("catalogue:livre_modifier", args=[self.livre.pk]),
            reverse("catalogue:livre_supprimer", args=[self.livre.pk]),
            reverse("catalogue:lecteur_liste"), reverse("catalogue:lecteur_creer"),
            reverse("catalogue:lecteur_detail", args=[self.lecteur.pk]),
            reverse("catalogue:lecteur_modifier", args=[self.lecteur.pk]),
            reverse("catalogue:lecteur_supprimer", args=[self.lecteur.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_listes_vides(self):
        Lecteur.objects.all().delete()
        Auteur.objects.all().delete()
        self.assertContains(self.client.get(reverse("catalogue:auteur_liste")), "Aucun auteur enregistré")
        self.assertContains(self.client.get(reverse("catalogue:livre_liste")), "Aucun livre enregistré")
        self.assertContains(self.client.get(reverse("catalogue:lecteur_liste")), "Aucun lecteur inscrit")

    def test_creation_auteur_post(self):
        r = self.client.post(reverse("catalogue:auteur_creer"), {"prenom": "Jules", "nom": "Verne"})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(Auteur.objects.filter(nom="Verne").exists())

    def test_validation_formulaire(self):
        r = self.client.post(reverse("catalogue:livre_creer"), {"titre": "", "auteur": self.auteur.pk, "genre": "roman", "isbn": "abc"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "is-invalid")
        self.assertContains(r, "ISBN doit comporter")

    def test_email_unique(self):
        r = self.client.post(reverse("catalogue:lecteur_creer"), {"prenom": "X", "nom": "Y", "email": "bruno@example.com"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Lecteur.objects.count(), 1)

    def test_creation_lecteur_avec_livres(self):
        self.client.post(reverse("catalogue:lecteur_creer"),
                         {"prenom": "Chloé", "nom": "B", "email": "c@example.com", "livres": [self.livre.pk]})
        self.assertIn(self.livre, Lecteur.objects.get(email="c@example.com").livres.all())

    def test_ajout_et_retrait_lecture(self):
        self.client.post(reverse("catalogue:lecteur_ajouter_livre", args=[self.lecteur.pk]), {"livre": self.livre.pk})
        self.assertIn(self.livre, self.lecteur.livres.all())
        self.client.post(reverse("catalogue:livre_retirer_lecteur", args=[self.livre.pk, self.lecteur.pk]))
        self.assertNotIn(self.livre, self.lecteur.livres.all())

    def test_ajout_refuse_en_get(self):
        r = self.client.get(reverse("catalogue:lecteur_ajouter_livre", args=[self.lecteur.pk]))
        self.assertEqual(r.status_code, 405)

    def test_suppression_post(self):
        self.client.post(reverse("catalogue:livre_supprimer", args=[self.livre.pk]))
        self.assertFalse(Livre.objects.exists())

    def test_csrf_obligatoire(self):
        client = Client(enforce_csrf_checks=True)
        r = client.post(reverse("catalogue:auteur_creer"), {"prenom": "A", "nom": "B"})
        self.assertEqual(r.status_code, 403)
