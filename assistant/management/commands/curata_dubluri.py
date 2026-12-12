from collections import defaultdict

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count

from assistant.calorii import normalizeaza
from recipes.models import Ingredient, RecipeIngredient


class Command(BaseCommand):
    help = "Unește ingredientele scrise de mai multe ori (ex: 'unt' și 'Unt') într-unul singur"

    def add_arguments(self, parser):
        parser.add_argument("--verifica", action="store_true",
                            help="Doar afișează dublurile, fără să schimbe nimic")

    @transaction.atomic
    def handle(self, *args, **options):
        # Grupăm după numele fără diacritice; în fiecare grup, primul e cel folosit în cele mai multe rețete
        grupe = defaultdict(list)
        for ing in Ingredient.objects.annotate(nr_retete=Count("in_retete")).order_by("-nr_retete", "id"):
            grupe[normalizeaza(ing.nume)].append(ing)
        dubluri = {cheie: lista for cheie, lista in grupe.items() if len(lista) > 1}

        if not dubluri:
            self.stdout.write(self.style.SUCCESS("Nu există ingrediente dublate."))
            return

        for lista in dubluri.values():
            pastrat, restul = lista[0], lista[1:]
            descriere = ", ".join(f"'{i.nume}' ({i.kcal_per_100g:g} kcal)" for i in lista)
            if options["verifica"]:
                self.stdout.write(f"{descriere}  ->  ar rămâne '{pastrat.nume}'")
                continue

            if not pastrat.kcal_per_100g:
                cu_calorii = [i for i in restul if i.kcal_per_100g]
                if cu_calorii:
                    pastrat.kcal_per_100g = cu_calorii[0].kcal_per_100g
                    pastrat.save(update_fields=["kcal_per_100g"])

            retete_afectate = set()
            for dublura in restul:
                for ri in RecipeIngredient.objects.filter(ingredient=dublura):
                    retete_afectate.add(ri.reteta)
                    existent = RecipeIngredient.objects.filter(reteta=ri.reteta, ingredient=pastrat).first()
                    if existent:  # rețeta avea deja ingredientul păstrat: adunăm gramele
                        existent.cantitate_grame += ri.cantitate_grame
                        existent.save(update_fields=["cantitate_grame"])
                        ri.delete()
                    else:
                        ri.ingredient = pastrat
                        ri.save(update_fields=["ingredient"])
                dublura.delete()

            # Recalculăm caloriile rețetelor care foloseau dublurile
            for reteta in retete_afectate:
                total = sum(ri.ingredient.kcal_per_100g * ri.cantitate_grame / 100
                            for ri in reteta.ingrediente_reteta.select_related("ingredient"))
                reteta.calorii_totale = round(total, 1)
                reteta.save(update_fields=["calorii_totale"])

            self.stdout.write(f"{descriere}  ->  păstrat '{pastrat.nume}'")

        if options["verifica"]:
            self.stdout.write(self.style.WARNING(
                f"{len(dubluri)} grupe de dubluri. Rulează fără --verifica ca să le unești."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Gata: am unit {len(dubluri)} grupe de dubluri."))