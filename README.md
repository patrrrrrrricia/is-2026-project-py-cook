# PyCook

## Prezentare generală
O platformă web culinară dezvoltată în **Django** pentru descoperirea rapidă a rețetelor pe baza ingredientelor disponibile, calculul caloriilor, generarea de rețete cu asistent AI, gestionarea listei de cumpărături și moderarea conținutului. Construită pe o arhitectură **Python & Django** cu **SQLite**, transformă ingredientele zilnice într-o experiență practică și intuitivă.

---

## Tehnologii utilizate
- **Backend:** Python 3, Django, Django ORM
- **Frontend:** HTML5, CSS3, JavaScript, Django Templates
- **Bază de date:** SQLite
- **Integrări:** Google Maps Embed & Geolocation API, Asistent AI pentru rețete

![Python](https://img.shields.io/badge/Python-111111.svg?style=for-the-badge&logo=python&logoColor=FFFFFF) ![Django](https://img.shields.io/badge/Django-2B2B2B.svg?style=for-the-badge&logo=django&logoColor=FFFFFF) ![SQLite](https://img.shields.io/badge/SQLite-444444.svg?style=for-the-badge&logo=sqlite&logoColor=FFFFFF)

![HTML5](https://img.shields.io/badge/HTML5-1A1A1A.svg?style=for-the-badge&logo=html5&logoColor=FFFFFF) ![CSS3](https://img.shields.io/badge/CSS3-333333.svg?style=for-the-badge&logo=css3&logoColor=FFFFFF) ![JavaScript](https://img.shields.io/badge/JavaScript-4D4D4D.svg?style=for-the-badge&logo=javascript&logoColor=FFFFFF) ![Google Maps](https://img.shields.io/badge/Google_Maps-222222.svg?style=for-the-badge&logo=googlemaps&logoColor=FFFFFF)

---

## Funcționalități principale
- **Catalog de rețete & Filtrare (`HOME`):** Vizualizarea rețetelor aprobate cu filtrare după limita maximă de calorii (`MAX KCAL`).
- **Căutare după ingrediente & Asistent AI (`SEARCH INGREDIENTS`):** Identificarea rețetelor în funcție de ingredientele din frigider și generarea de idei noi cu ajutorul asistentului AI.
- **Pagină detaliată, Listă de cumpărături & Hartă:** Vizualizarea ingredientelor, pașilor de preparare, bifarea produselor disponibile, generarea automată a listei de cumpărături și localizarea magazinelor din apropiere pe hartă.
- **Adăugare rețete & Moderare (`ADD RECIPE` / `MODERARE`):** Formular pentru adăugarea de rețete noi (cu calcul automat al caloriilor dacă sunt lăsate necompletate), flux de aprobare/respingere și administrare bazată pe roluri.
- **Autentificare & Temă vizuală:** Pagini de `LOGIN` și `REGISTER`, acces la baza de date/moderare în funcție de rol și comutator de temă (`THEME`).

---

## Structura proiectului
Proiectul respectă o arhitectură modulară specifică aplicațiilor Django:
- **Models & Migrations (`recipes/models.py`, `accounts/models.py`)**: Definesc structura rețetelor, ingredientelor, utilizatorilor și rolurilor în baza de date.
- **Views & URLs (`recipes/views.py`, `config/urls.py`)**: Gestionează rutele aplicației, logica de filtrare, căutare, moderare și integrarea AI.
- **Forms (`recipes/forms.py`)**: Validează și procesează datele introduse pentru adăugarea și editarea rețetelor.
- **Templates & Static (`templates/`, `static/`)**: Oferă interfața web, stilizarea și interacțiunile din browser.

---

## Documentație vizuală
| Home | Recipe Detail | Search Ingredients |
| :---: | :---: | :---: |
| <img width="250" src="media/docs/home.png"> | <img width="250" src="media/docs/recipe_first.png"> | <img width="250" src="media/docs/search.png"> |
| **Search AI** | **AI Recipe** | **Add Recipe** |
| <img width="250" src="media/docs/ai_search.png"> | <img width="250" src="media/docs/ai_reteta.png"> | <img width="250" src="media/docs/add_recipe.png"> |
| **Moderare** | **Login** | **Register** |
| <img width="250" src="media/docs/moderare.png"> | <img width="250" src="media/docs/login.png"> | <img width="250" src="media/docs/register.png"> |

---

## Echipă
- [**Florean Emilia**](https://github.com/Emily-f2510)
- [**Moldovan Iuliana**](https://github.com/iulianamoldovan)
- [**Lupancu Gabriela**](https://github.com/gabrielalupancu)
- [**Leonte Patricia**](https://github.com/patrrrrrrricia)

---

© 2026 PyCook