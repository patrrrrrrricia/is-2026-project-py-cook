from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import RetetaForm, citeste_ingrediente
from .models import Favorite, Ingredient, Recipe
from .service import salveaza_reteta as creeaza_reteta
from assistant.calorii import normalizeaza
from assistant.filtre import citeste_max_kcal, filtreaza_dupa_calorii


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


def recipe_detail_view(request, pk):
    """Pagina unei rețete: poză, ingrediente cu grame, pașii de preparare și butonul de favorite."""
    reteta = get_object_or_404(Recipe, pk=pk)

    # rețetele neaprobate le vede doar autorul lor sau un admin
    este_admin = getattr(request.user, 'rol', None) == 'admin'
    este_autor = request.user.is_authenticated and reteta.autor_id == request.user.id
    if reteta.status != 'APPROVED' and not (este_admin or este_autor):
        raise Http404

    ingrediente = list(reteta.ingrediente_reteta.select_related('ingredient').order_by('-cantitate_grame'))

    # dacă venim din căutare (?am=oua,spanac), bifăm din start ce ai deja
    ce_am = [normalizeaza(x) for x in request.GET.get('am', '').split(',') if x.strip()]
    for ri in ingrediente:
        nume = normalizeaza(ri.ingredient.nume)
        ri.am = bool(ce_am) and any(x in nume or nume in x for x in ce_am)

    return render(request, 'recipe_detail.html', {
        'reteta': reteta,
        'ingrediente': ingrediente,
        'pasi': reteta.lista_pasi(),
        'din_cautare': bool(ce_am),
        # e deja la favorite? (ca butonul să arate ❤️ sau 🤍)
        'e_favorit': request.user.is_authenticated and reteta.aprecieri.filter(utilizator=request.user).exists(),
    })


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
    recipes = filtreaza_dupa_calorii(Recipe.objects.filter(status='APPROVED'), max_kcal).order_by('-data_crearii')
    return render(request, 'home.html', {'recipes': recipes, 'max_kcal': max_kcal})


# ===================== FAVORITE =====================
@login_required
@require_POST
def favorit_view(request, pk):
    """Apeși ❤️ pe o rețetă: dacă nu era la favorite o adaugă, dacă era o scoate."""
    reteta = get_object_or_404(Recipe, pk=pk, status='APPROVED')
    favorit, nou = Favorite.objects.get_or_create(utilizator=request.user, reteta=reteta)
    if nou:
        messages.success(request, 'Rețeta a fost adăugată la favorite ❤️')
    else:
        favorit.delete()
        messages.info(request, 'Rețeta a fost scoasă de la favorite.')
    return redirect('recipe_detail', pk=pk)


@login_required
def favorite_view(request):
    """Pagina „Favoritele mele”: rețetele la care utilizatorul a apăsat ❤️."""
    recipes = Recipe.objects.filter(aprecieri__utilizator=request.user, status='APPROVED').order_by('-aprecieri__data_adaugarii')
    return render(request, 'favorite.html', {'recipes': recipes})