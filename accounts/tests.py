from datetime import timedelta
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.settings import api_settings
from .models import CustomUser


class SecuritateTests(APITestCase):

    def setUp(self):
        # Pregatire: baza de date de test este goala la fiecare test,
        # asa ca se creeaza un utilizator obisnuit (rol 'user') si un administrator (rol 'admin').
        self.user = CustomUser.objects.create_user(username='user1', password='Parola123!')
        self.admin = CustomUser.objects.create_user(username='admin1', password='Parola123!', rol='admin')

    def autentifica(self, cont):
        # Functie ajutatoare: genereaza un token JWT de acces pentru contul primit
        # si il adauga in header-ul Authorization al cererilor urmatoare.
        token = AccessToken.for_user(cont)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_parola_salvata_ca_hash(self):
        # Scenariul 1: parola NU este salvata in clar in baza de date,
        # ci ca hash PBKDF2-SHA256, iar verificarea parolei corecte functioneaza.
        self.assertNotEqual(self.user.password, 'Parola123!')
        self.assertTrue(self.user.password.startswith('pbkdf2_sha256$'))
        self.assertTrue(self.user.check_password('Parola123!'))

    def test_register_nu_accepta_rol_admin(self):
        # Scenariul 2: la inregistrare prin API, un utilizator care trimite "rol": "admin"
        # primeste totusi rolul 'user' (rolul nu poate fi ales la inregistrare).
        r = self.client.post('/api/accounts/register/',
                             {'username': 'hacker', 'password': 'Parola123!', 'rol': 'admin'},
                             format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(CustomUser.objects.get(username='hacker').rol, 'user')

    def test_token_valabil_30_minute(self):
        # Scenariul 3: token-ul de acces este configurat sa expire dupa 30 de minute.
        self.assertEqual(api_settings.ACCESS_TOKEN_LIFETIME, timedelta(minutes=30))

    def test_token_expirat_e_refuzat(self):
        # Scenariul 4: un token de acces expirat este refuzat de server (401),
        # chiar daca apartine unui administrator.
        token = AccessToken.for_user(self.admin)
        token.set_exp(lifetime=-timedelta(minutes=1))
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        self.assertEqual(self.client.get('/api/accounts/moderare/').status_code, 401)

    def test_fara_token_401(self):
        # Scenariul 5: o cerere fara token catre ruta de moderare este refuzata (401 - neautentificat).
        self.assertEqual(self.client.get('/api/accounts/moderare/').status_code, 401)

    def test_user_obisnuit_403(self):
        # Scenariul 6: un utilizator autentificat, dar cu rol 'user', nu are acces
        # la ruta de moderare (403 - fara permisiune).
        self.autentifica(self.user)
        self.assertEqual(self.client.get('/api/accounts/moderare/').status_code, 403)

    def test_admin_200(self):
        # Scenariul 7: un utilizator autentificat cu rol 'admin' are acces la ruta de moderare (200).
        self.autentifica(self.admin)
        self.assertEqual(self.client.get('/api/accounts/moderare/').status_code, 200)

    def test_register_pagina_username_duplicat(self):
        # Scenariul 8: inregistrarea din pagina web cu un username deja folosit
        # nu creeaza un al doilea cont si ramane pe pagina (200), cu mesaj de eroare.
        r = self.client.post('/register/', {'username': 'user1', 'password': 'Parola123!'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(CustomUser.objects.filter(username='user1').count(), 1)

    def test_register_api_parola_slaba(self):
        # Scenariul 9: inregistrarea prin API cu o parola slaba ("123") este refuzata (400)
        # si contul nu se creeaza.
        r = self.client.post('/api/accounts/register/',
                             {'username': 'slab1', 'password': '123'},
                             format='json')
        self.assertEqual(r.status_code, 400)
        self.assertFalse(CustomUser.objects.filter(username='slab1').exists())

    def test_register_pagina_parola_slaba(self):
        # Scenariul 10: inregistrarea din pagina web cu o parola slaba ramane pe pagina (200),
        # cu mesaj de eroare, si contul nu se creeaza.
        r = self.client.post('/register/', {'username': 'slab2', 'password': '123'})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(CustomUser.objects.filter(username='slab2').exists())

    def test_pagina_principala_cere_login(self):
        # Scenariul 11: un vizitator neautentificat care deschide pagina principala
        # este redirectionat la pagina de login.
        r = self.client.get('/')
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r.url, '/login/')

    def test_logout_din_browser(self):
        # Scenariul 12: dupa logout din browser, utilizatorul este trimis la login,
        # iar pagina principala ii cere din nou autentificarea.
        self.client.login(username='user1', password='Parola123!')
        r = self.client.get('/logout/')
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r.url, '/login/')
        self.assertEqual(self.client.get('/').url, '/login/')