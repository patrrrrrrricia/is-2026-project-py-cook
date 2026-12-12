import json

from django.core.management.base import BaseCommand

from assistant.calorii import FISIER_CALORII, normalizeaza
from recipes.models import Ingredient


class Command(BaseCommand):
    help = "Încarcă caloriile din assistant/calorii.json în tabelul Ingredient (fără dubluri)"

    def handle(self, *args, **options):
        with open(FISIER_CALORII, encoding="utf-8") as f:
            date = json.load(f)

        # Ingredientele care există deja, căutate fără diacritice și litere mari:
        # "Unt" din rețetele de test e același ingredient cu "unt" din calorii.json
        existente = {normalizeaza(ing.nume): ing for ing in Ingredient.objects.all()}

        noi = completate = neschimbate = 0
        for nume, kcal in date.items():
            ing = existente.get(normalizeaza(nume))
            if ing is None:
                existente[normalizeaza(nume)] = Ingredient.objects.create(nume=nume, kcal_per_100g=kcal)
                noi += 1
            elif not ing.kcal_per_100g and kcal:
                # Există, dar fără calorii: le completăm
                ing.kcal_per_100g = kcal
                ing.save(update_fields=["kcal_per_100g"])
                completate += 1
            else:
                # Există deja cu calorii: nu le schimbăm
                neschimbate += 1

        self.stdout.write(self.style.SUCCESS(
            f"Gata: {noi} ingrediente noi, {completate} completate cu calorii, {neschimbate} existau deja."
        ))