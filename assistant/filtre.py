import math


def citeste_max_kcal(request):
    """
    Citește limita de calorii din adresă (?max_kcal=500).
    Întoarce un număr pozitiv sau None dacă câmpul e gol sau greșit.
    """
    valoare = request.GET.get("max_kcal", "").strip().replace(",", ".")
    try:
        numar = float(valoare)
    except ValueError:
        return None
    if not math.isfinite(numar) or numar <= 0:
        return None
    return numar


def filtreaza_dupa_calorii(retete, max_kcal):
    """Păstrează doar rețetele cu cel mult max_kcal calorii (dacă e dată o limită)."""
    if max_kcal is None:
        return retete
    return retete.filter(calorii_totale__lte=max_kcal)