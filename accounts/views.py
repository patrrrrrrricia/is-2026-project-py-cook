from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from .models import CustomUser
from .serializers import RegisterSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = CustomUser.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

#functia care preia datele din formularul HTML de inregistrare
def register_page_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if username and password:
            User.objects.create_user(username=username, password=password)
            return redirect('login')

    return render(request, 'register.html')
from django.contrib.auth import authenticate, login as auth_login

#functia care preia datele din formularul HTML de login
def login_page_view(request):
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