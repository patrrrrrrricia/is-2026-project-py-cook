from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

# Register your models here.
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    #coloanele din lista de utilizatori
    list_display=(
        'username',
        'email',
        'rol',
        'is_staff')
    list_filter=(
        'rol',
        'is_staff')

    #campul 'rol' apare si cand se editeaza, si cand se creeaza un utilizator
    fieldsets = UserAdmin.fieldsets + (('Rol in aplicatie', {'fields':('rol',)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Rol in aplicatie', {'fields':('rol',)}),)
    #UserAdmin e pagina gata facuta de Django pt utilizatori
    #noi doar ii adaugam campul rol