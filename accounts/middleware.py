from django.shortcuts import redirect

# paginile care se pot deschide fara cont
PAGINI_PUBLICE = ('/login/', '/register/')
# zone cu verificare proprie (admin, API cu token) sau fisiere de design
PREFIXE_PUBLICE = ('/admin/', '/api/', '/static/')


class LoginObligatoriuMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        cale = request.path
        este_publica = cale in PAGINI_PUBLICE or cale.startswith(PREFIXE_PUBLICE)

        # cine nu e logat si cere o pagina protejata e trimis la login
        if not request.user.is_authenticated and not este_publica:
            return redirect('login')

        return self.get_response(request)