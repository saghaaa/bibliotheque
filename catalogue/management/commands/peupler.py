from datetime import date

from django.core.management.base import BaseCommand

from catalogue.models import Auteur, Lecteur, Livre


class Command(BaseCommand):
    help = "Remplit la base avec des auteurs, livres et lecteurs de démonstration."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Vide les tables avant de les remplir.")

    def handle(self, *args, reset=False, **options):
        if reset:
            Lecteur.objects.all().delete()
            Livre.objects.all().delete()
            Auteur.objects.all().delete()

        auteurs = {
            "hugo": ("Victor", "Hugo", date(1802, 2, 26), "Française", "Poète, dramaturge et romancier romantique."),
            "camus": ("Albert", "Camus", date(1913, 11, 7), "Française", "Écrivain et philosophe, prix Nobel de littérature 1957."),
            "verne": ("Jules", "Verne", date(1828, 2, 8), "Française", "Pionnier du roman d'aventures scientifiques."),
            "christie": ("Agatha", "Christie", date(1890, 9, 15), "Britannique", "Reine du roman policier."),
            "asimov": ("Isaac", "Asimov", date(1920, 1, 2), "Américaine", "Auteur majeur de la science-fiction."),
        }
        a = {}
        for cle, (prenom, nom, naissance, nat, bio) in auteurs.items():
            a[cle], _ = Auteur.objects.get_or_create(
                prenom=prenom, nom=nom,
                defaults={"date_naissance": naissance, "nationalite": nat, "biographie": bio},
            )

        livres = [
            ("Les Misérables", "hugo", 1862, "roman"),
            ("Notre-Dame de Paris", "hugo", 1831, "roman"),
            ("Les Contemplations", "hugo", 1856, "poesie"),
            ("L'Étranger", "camus", 1942, "roman"),
            ("La Peste", "camus", 1947, "roman"),
            ("Le Mythe de Sisyphe", "camus", 1942, "essai"),
            ("Vingt mille lieues sous les mers", "verne", 1870, "roman"),
            ("Le Tour du monde en quatre-vingts jours", "verne", 1872, "roman"),
            ("Le Crime de l'Orient-Express", "christie", 1934, "policier"),
            ("Ils étaient dix", "christie", 1939, "policier"),
            ("Fondation", "asimov", 1951, "sf"),
            ("Les Robots", "asimov", 1950, "sf"),
        ]
        l = {}
        for titre, auteur, annee, genre in livres:
            l[titre], _ = Livre.objects.get_or_create(
                titre=titre, auteur=a[auteur],
                defaults={"annee_publication": annee, "genre": genre},
            )

        lecteurs = [
            ("Alice", "Martin", "alice.martin@example.com", ["Les Misérables", "L'Étranger", "Fondation"]),
            ("Bruno", "Durand", "bruno.durand@example.com", ["La Peste", "L'Étranger", "Le Crime de l'Orient-Express"]),
            ("Chloé", "Bernard", "chloe.bernard@example.com", ["Vingt mille lieues sous les mers", "Fondation", "Les Robots"]),
            ("David", "Petit", "david.petit@example.com", ["Les Misérables"]),
            ("Emma", "Leroy", "emma.leroy@example.com", []),
        ]
        for prenom, nom, email, lus in lecteurs:
            lecteur, _ = Lecteur.objects.get_or_create(email=email, defaults={"prenom": prenom, "nom": nom})
            lecteur.livres.add(*[l[t] for t in lus])

        self.stdout.write(self.style.SUCCESS(
            f"Base remplie : {Auteur.objects.count()} auteurs, {Livre.objects.count()} livres, "
            f"{Lecteur.objects.count()} lecteurs."
        ))
