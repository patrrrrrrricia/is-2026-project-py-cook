from django.shortcuts import render

from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from recipes.models import Recipe

from .ai import EroareAI, genereaza_reteta
from .servicii import salveaza_reteta_ai

MAX_INGREDIENTE = 10      # câte ingrediente trimitem cel mult la AI
MAX_LUNGIME_NUME = 40     # câte caractere poate avea un ingredient


@login_required(login_url="login")
@require_POST
def genereaza_reteta_ai_view(request):
    """Butonul „Generează cu AI” din pagina de căutare."""
    text = request.POST.get("ingredients", "")
    ingrediente = [x.strip()[:MAX_LUNGIME_NUME] for x in text.split(",") if x.strip()]
    ingrediente = ingrediente[:MAX_INGREDIENTE]

    # Dacă ceva nu merge, ne întoarcem la căutare, cu ingredientele completate
    inapoi = reverse("search_ingredients") + "?" + urlencode({"ingredients": text})

    if not ingrediente:
        messages.error(request, "Scrie cel puțin un ingredient.")
        return redirect(inapoi)

    try:
        reteta = genereaza_reteta(ingrediente)
        obiect, necunoscute = salveaza_reteta_ai(reteta, autor=request.user)
    except EroareAI as exc:
        print("EroareAI:", repr(exc))
        messages.error(request, "Asistentul AI e ocupat momentan. Încearcă din nou în câteva secunde.")
        return redirect(inapoi)

    messages.success(request, "Rețeta a fost generată și trimisă la aprobare.")
    if necunoscute:
        messages.warning(request, "Nu avem încă valorile calorice pentru: " + ", ".join(necunoscute)
                         + ". Caloriile totale pot fi mai mici decât în realitate.")
    return redirect("reteta_ai", pk=obiect.pk)


@login_required(login_url="login")
def reteta_ai_view(request, pk):
    """Pagina cu rețeta generată. O vede doar autorul ei sau un admin."""
    reteta = get_object_or_404(Recipe, pk=pk, sursa="AI")
    este_admin = getattr(request.user, "rol", None) == "admin"
    if reteta.autor_id != request.user.id and not este_admin:
        raise Http404
    ingrediente = reteta.ingrediente_reteta.select_related("ingredient")
    return render(request, "assistant/reteta_ai.html", {"reteta": reteta, "ingrediente": ingrediente})