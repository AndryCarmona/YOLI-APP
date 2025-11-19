from rest_framework.views import APIView
from rest_framework.response import Response
from .services.gemini_service import NahuatlChatbot
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.contrib.auth import login
from .serializers import RegisterSerializer, LoginSerializer, ProgresoSerializer
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from .models import Progreso, Leccion



def get_chat_history(request):
    """Obtiene o inicializa el historial del chat en la sesión."""
    if 'history' not in request.session:
        request.session['history'] = []
    return request.session['history']

class ChatView(APIView):
    """Endpoint del chatbot YOLI."""

    def post(self, request):
        message = request.data.get('message')

        if not message:
            return Response({"error": "No se proporcionó mensaje"}, status=400)

        try:
            chatbot = NahuatlChatbot()
            history = get_chat_history(request)

            response_text, new_history = chatbot.send_message(message, history)

            request.session['history'] = new_history
            request.session.modified = True

            return Response({"response": response_text})

        except ValueError as e:
            return Response({"error": str(e)}, status=500)
        except Exception as e:
            print(f"Error interno: {e}")
            return Response({"error": "Error interno del chatbot"}, status=500)

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Registro exitoso'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data
            login(request, user)
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                "message": "Inicio de sesión exitoso",
                "token": token.key
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        
        try:
            token = Token.objects.get(user=request.user)
            token.delete()
        except Token.DoesNotExist:
            return Response({'error': 'Token no encontrado'}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'message': 'Sesión cerrada correctamente'}, status=status.HTTP_200_OK)
    

class ProgresoListCreateView(generics.ListCreateAPIView):
    serializer_class = ProgresoSerializer 
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Progreso.objects.filter(usuario=self.request.user)
    
    def perform_create(self, serializer):
        leccion_id = serializer.validated_data.get('leccion_id')
        completado = serializer.validated_data.get('completado')
        usuario = self.request.user

# Usamos update_or_create para manejar la clave única
        # y pasamos los IDs directamente.
        progreso_instance, created = Progreso.objects.update_or_create(
            usuario=usuario, 
            leccion_id=leccion_id, # Buscamos y actualizamos por el ID
            defaults={'completado': completado}
        )

        # Asigna la instancia actualizada/creada para que DRF la devuelva en la respuesta (200/201)
        serializer.instance = progreso_instance