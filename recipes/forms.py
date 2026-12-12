from django import forms

MAX_POZA_MB = 5  # limita pentru mărimea pozei


# 1. FORMULARUL: ce câmpuri acceptăm și ce reguli au
class RetetaForm(forms.Form):
    titlu = forms.CharField(max_length=200)                              # obligatoriu, max 200 caractere
    descriere = forms.CharField(max_length=500, required=False)          # opțional
    timp_preparare_min = forms.IntegerField(min_value=1, max_value=1440) # număr între 1 și 1440 (o zi)
    portii = forms.IntegerField(min_value=1, max_value=50, required=False)
    calorii = forms.FloatField(min_value=0, required=False)              # gol = se calculează automat
    pasi_preparare = forms.CharField()                                   # obligatoriu
    imagine = forms.ImageField(required=False)                           # trebuie să fie o poză reală

    # 2. REGULĂ ÎN PLUS pentru poză (Django o apelează singur, după nume: clean_ + numele câmpului)
    def clean_imagine(self):
        poza = self.cleaned_data.get('imagine')
        if poza and poza.size > MAX_POZA_MB * 1024 * 1024:               # size e în bytes
            raise forms.ValidationError(f'Poza poate avea cel mult {MAX_POZA_MB} MB.')
        return poza


# 3. INGREDIENTELE: rândurile din formular nu sunt câmpuri fixe, așa că le citim separat
def citeste_ingrediente(post):
    nume_lista = post.getlist('ingredient_nume')     # ['Roșii', 'Ceapă', '']
    grame_lista = post.getlist('ingredient_grame')   # ['300',   '80',    '']

    ingrediente, erori, randuri = [], [], []
    for nume, grame in zip(nume_lista, grame_lista):  # împerechem: ('Roșii','300'), ('Ceapă','80')...
        nume, grame = nume.strip(), grame.strip().replace(',', '.')   # „2,5” devine „2.5”
        if not nume and not grame:
            continue                                   # rând gol → îl sărim
        randuri.append({'nume': nume, 'grame': grame}) # ținem minte ce a scris, ca să reafișăm la eroare
        if not nume:
            erori.append('Ai completat grame fără numele ingredientului.')
            continue
        try:
            cantitate = float(grame)                   # „abc” aici aruncă ValueError
            if cantitate <= 0:
                raise ValueError
        except ValueError:
            erori.append(f'Cantitatea pentru „{nume}” trebuie să fie un număr de grame mai mare ca 0.')
            continue
        ingrediente.append({'nume': nume[:100], 'cantitate_grame': cantitate})  # rând bun

    if not ingrediente and not erori:
        erori.append('Adaugă cel puțin un ingredient.')
    return ingrediente, erori, randuri