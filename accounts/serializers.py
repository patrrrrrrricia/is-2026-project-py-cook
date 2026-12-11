from rest_framework import serializers
from .models import CustomUser
from django.contrib.auth.password_validation import validate_password

class RegisterSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = CustomUser
        fields=('username','email', 'password') #fara rol

    def create(self, validated_data):
        #fct create_user face hash la parola (securizat)
        #rolul primeste automat 'user' din model
        user=CustomUser.objects.create_user(
            username=validated_data['username'], #camp ogligatoriu
            email=validated_data.get('email', ''), #camp optional
            password=validated_data['password'],
        )
        return user