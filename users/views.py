from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import RegisterSerializer, LogoutSerializer
from .permissions import IsAdminRole, IsEditorOrAdmin

# 1. Kayıt Olma Endpoint'i (Herkese açık: AllowAny)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


# 2. Çıkış Yapma Endpoint'i (Sadece giriş yapmış kullanıcılar token iptal edebilir)
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "Başarıyla çıkış yapıldı, token kara listeye alındı."}, status=status.HTTP_205_RESET_CONTENT)
        return Response({"detail": "Geçersiz veya süresi dolmuş token."}, status=status.HTTP_400_BAD_REQUEST)


# 3. Rol Test Endpoint'leri (RBAC doğrulaması için)
class AdminOnlyView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        return Response({"message": f"Hoş geldin Yönetici {request.user.username}! Bu alana sadece ADMIN erişebilir."})


class EditorDashboardView(APIView):
    permission_classes = [IsEditorOrAdmin]

    def get(self, request):
        return Response({"message": f"Hoş geldin {request.user.username} ({request.user.role}). İçerik yönetim panelindesin."})