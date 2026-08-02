from rest_framework import generics, permissions, response, status, views
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import LoginSerializer, RegisterSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        refresh = RefreshToken.for_user(serializer.validated_data["user"])
        return response.Response({"access": str(refresh.access_token), "refresh": str(refresh)})


class MeView(views.APIView):
    def get(self, request):
        return response.Response({"id": request.user.id, "email": request.user.email, "phone": request.user.phone, "is_staff": request.user.is_staff})

