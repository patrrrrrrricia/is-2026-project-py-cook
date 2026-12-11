from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model, authenticate, login as auth_login, logout as auth_logout
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import CustomUser
from .serializers import RegisterSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from recipes.models import Recipe
from .permissions import IsAdminRole
from django.http import HttpResponseForbidden
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = CustomUser.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

#functia care preia datele din formularul HTML de inregistrare
def register_page_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    error=None
    if request.method == 'POST':
        username = request.POST.get('username','').strip() #strip() scoate spatiile de la capete
        email = request.POST.get('email','').strip() #optional: gol daca nu e completat
        password = request.POST.get('password','')

        if not username or not password:
            error='Completeaza username-ul si parola!'
        elif User.objects.filter(username=username).exists():
            error='Acest username este deja folosit!'
        else:
            try:
                validate_password(password) #aplica regula django pt parole
                User.objects.create_user(username=username, email=email, password=password)
                return redirect('login')
            except ValidationError as e:
                error=' '.join(e.messages) #toate motivele, intr un singur mesaj
    return render(request, 'register.html', {'error': error})

#functia care preia datele din formularul HTML de login
def login_page_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    error=None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        #autentificam utilizatorul folosind modelul CustomUser
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('home')  #dupa un login reusit duce pe pagina principala
        error='Username sau parola gresita!'

    return render(request, 'login.html', {'error': error})

class LogoutView(APIView):
    permission_classes = (IsAuthenticated,) #doar cine e autentificat

    def post(self, request):
        refresh=request.data.get('refresh')
        if not refresh:
            return Response({'detail': 'Trimite token-ul refresh!'}, status=400)
        try:
            RefreshToken(refresh).blacklist()
        except TokenError:
            return Response({'detail': 'Token invalid sau deja folosit!'}, status=400)
        return Response({'detail': 'Logout reusit!'}, status=200)

class PendingRecipesView(APIView):
    #logat (401), admin (403)
    permission_classes = (IsAuthenticated, IsAdminRole)

    def get(self, request):
        retete=Recipe.objects.filter(status='PENDING').values(
            'id',
            'titlu',
            'calorii_totale',
            'sursa',
            'data_crearii'
        )
        return Response(list(retete))

class ModerateRecipeView(APIView):
    permission_classes = (IsAuthenticated, IsAdminRole)

    def post(self, request, pk, actiune):
        reteta=get_object_or_404(Recipe, pk=pk) #404 daca nu exista
        if actiune=='aproba':
            reteta.status = 'APPROVED'
        elif actiune=='respinge':
            reteta.status='REJECTED'
        else:
            return Response({'detail': 'Actiune necunoscuta!'}, status=400)
        reteta.save(update_fields=['status'])
        return Response({'id': reteta.id, 'status': reteta.status})

def moderare_page_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.rol!='admin':
        return HttpResponseForbidden('Doar administratorii au acces aici!')

    if request.method == 'POST':
        reteta=get_object_or_404(Recipe, pk=request.POST.get('reteta_id'))
        actiune=request.POST.get('actiune')
        if actiune=='aproba':
            reteta.status = 'APPROVED'
        elif actiune=='respinge':
            reteta.status = 'REJECTED'
        reteta.save(update_fields=['status'])
        return redirect('moderare')

    retete=Recipe.objects.filter(status='PENDING')
    return render(request, 'moderare.html', {'retete': retete})

#functia care inchide sesiunea din browser
def logout_page_view(request):
    auth_logout(request)        # browserul uita cine esti
    return redirect('login')