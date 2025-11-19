# app/serializers.py
from rest_framework import serializers
from .models import CustomUser
from django.contrib.auth import authenticate
from .models import Progreso, Leccion

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['name', 'email', 'password', 'confirm_password']

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Las contraseñas no coinciden")
        return data

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        user = CustomUser.objects.create_user(
            email=validated_data['email'],
            username=validated_data['email'],  
            name=validated_data['name'],
            password=validated_data['password']
        )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        user = authenticate(username=data['email'], password=data['password'])
        if not user:
            raise serializers.ValidationError("Credenciales incorrectas")
        return user

class ProgresoSerializer(serializers.ModelSerializer):
    leccion_id = serializers.IntegerField(write_only=True, required=True)

    leccion_id = serializers.PrimaryKeyRelatedField(
        source='leccion', 
        read_only=True
    )

    class Meta:
        model = Progreso
        # Los campos que maneja el serializador
        fields = ['leccion_id', 'completado', 'usuario', 'fecha_ultimo_acceso']
        read_only_fields = ['usuario', 'fecha_ultimo_acceso'] 

    def validate_leccion_id(self, value):
            if not Leccion.objects.filter(pk=value).exists():
                raise serializers.ValidationError("La lección con este ID no existe.")
            return value