from django.contrib import messages                                   # NOU
from django.http import Http404                                       # NOU
from django.shortcuts import get_object_or_404, redirect, render      # NOU: get_object_or_404

from .forms import RetetaForm, citeste_ingrediente                    # NOU
from .models import Ingredient, Recipe                                # NOU: Ingredient
from .service import salveaza_reteta as creeaza_reteta                # NOU
from assistant.calorii import normalizeaza
from assistant.filtre import citeste_max_kcal, filtreaza_dupa_calorii


# NOU: funcția rescrisă
def salveaza_reteta(request):
    """Pagina „Add recipe”: titlu, poză, timp, ingrediente cu grame și pașii de preparare."""
    ingrediente_existente = Ingredient.objects.order_by('nume').values_list('nume', flat=True)
    form = RetetaForm()
    randuri = []
    erori_ingrediente = []

    if request.method == 'POST':
        # 1. verificăm datele cu formularul
        form = RetetaForm(request.POST, request.FILES)
        ingrediente, erori_ingrediente, randuri = citeste_ingrediente(request.POST)

        if form.is_valid() and not erori_ingrediente:
            date = form.cleaned_data

            # 2. „rosii” scris de utilizator se leagă de „Roșii” din tabel (fără diacritice / litere mari)
            nume_din_tabel = {normalizeaza(n): n for n in ingrediente_existente}
            cantitati = {}
            for item in ingrediente:
                nume = nume_din_tabel.get(normalizeaza(item['nume']), item['nume'])
                cantitati[nume] = cantitati.get(nume, 0) + item['cantitate_grame']
            necunoscute = [n for n in cantitati if normalizeaza(n) not in nume_din_tabel]

            # 3. salvăm rețeta + ingredientele prin service.py (calculează și caloriile)
            reteta = creeaza_reteta(
                titlu=date['titlu'],
                descriere=date['descriere'],
                pasi_preparare=date['pasi_preparare'],
                timp_preparare_min=date['timp_preparare_min'],
                ingrediente=[{'nume': n, 'cantitate_grame': g} for n, g in cantitati.items()],
                autor=request.user if request.user.is_authenticated else None,
                status='PENDING',
                sursa='USER',
            )

            # 4. câmpurile pe care service.py nu le știe: calorii scrise de mână, porții, poză
            campuri = []
            if date['calorii'] is not None:  # caloriile scrise de mână au prioritate
                reteta.calorii_totale = date['calorii']
                campuri.append('calorii_totale')
            if date['portii']:
                reteta.portii = date['portii']
                campuri.append('portii')
            if date['imagine']:
                reteta.imagine = date['imagine']
                campuri.append('imagine')
            if campuri:
                reteta.save(update_fields=campuri)

            # 5. mesaje + trimitem utilizatorul pe pagina rețetei noi
            messages.success(request, 'Rețeta a fost salvată și așteaptă aprobarea unui administrator.')
            if necunoscute and date['calorii'] is None:
                messages.warning(request, 'Nu avem încă valorile calorice pentru: ' + ', '.join(necunoscute)
                                 + '. Caloriile totale pot fi mai mici decât în realitate.')
            return redirect('recipe_detail', pk=reteta.pk)

    # GET (sau formular cu erori): afișăm pagina, cu 3 rânduri goale de ingrediente
    if not randuri:
        randuri = [{'nume': '', 'grame': ''}] * 3

    return render(request, 'add_recipe.html', {
        'form': form,
        'randuri': randuri,
        'erori_ingrediente': erori_ingrediente,
        'ingrediente_existente': ingrediente_existente,
    })


# NOU: pagina unei rețete
def recipe_detail_view(request, pk):
    """Pagina unei rețete: poză, ingrediente cu grame și pașii de preparare."""
    reteta = get_object_or_404(Recipe, pk=pk)

    # rețetele neaprobate le vede doar autorul lor sau un admin
    este_admin = getattr(request.user, 'rol', None) == 'admin'
    este_autor = request.user.is_authenticated and reteta.autor_id == request.user.id
    if reteta.status != 'APPROVED' and not (este_admin or este_autor):
        raise Http404

    ingrediente = reteta.ingrediente_reteta.select_related('ingredient').order_by('-cantitate_grame')
    return render(request, 'recipe_detail.html', {
        'reteta': reteta,
        'ingrediente': ingrediente,
        'pasi': reteta.lista_pasi(),
    })


# neschimbată
def search_ingredients_view(request):
    query = request.GET.get('ingredients', '')
    max_kcal = citeste_max_kcal(request)
    ce_am = [normalizeaza(x) for x in query.split(',') if x.strip()]
    recipes = []

    if ce_am:
        toate = filtreaza_dupa_calorii(
            Recipe.objects.filter(status='APPROVED'), max_kcal
        ).prefetch_related('ingrediente_reteta__ingredient')
        for recipe in toate:
            recipe.potrivite, recipe.lipsa = [], []
            for ri in recipe.ingrediente_reteta.all():
                nume = normalizeaza(ri.ingredient.nume)
                # "oua" se potrivește cu "ou", "branza" cu "branza telemea"
                if any(x in nume or nume in x for x in ce_am):
                    recipe.potrivite.append(ri.ingredient.nume)
                else:
                    recipe.lipsa.append(ri.ingredient.nume)
            if recipe.potrivite:
                recipes.append(recipe)
        # Întâi rețetele la care ai cele mai multe ingrediente
        recipes.sort(key=lambda r: (-len(r.potrivite), len(r.lipsa)))

    return render(request, 'search_ingredients.html', {'recipes': recipes, 'query': query, 'max_kcal': max_kcal})


def home_view(request):
    max_kcal = citeste_max_kcal(request)
    recipes = filtreaza_dupa_calorii(Recipe.objects.filter(status='APPROVED'), max_kcal).order_by('-data_crearii')  # NOU: order_by
    return render(request, 'home.html', {'recipes': recipes, 'max_kcal': max_kcal})