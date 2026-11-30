from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, 
        min_length=8,
        required=True,
        validators=[validate_password]
        )

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'role')
        read_only_fields = ['role']

    def create(self, validated_data):
        # ÖNEMLİ: User.objects.create() kullanırsak şifreyi düz metin kaydeder (güvenlik açığı).
        # create_user() şifreyi otomatik olarak PBKDF2 algoritmasıyla hash'ler.
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )
        return user


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate(self, attrs):
        self.token = attrs['refresh']
        return attrs

    def save(self, **kwargs):
        # Kullanıcının gönderdiği refresh token'ı kara listeye (Blacklist) alır.
        # Böylece token süresi dolmamış olsa bile bir daha kullanılamaz.
        try:
            token = RefreshToken(self.token)
            token.blacklist()
        except Exception:
            self.fail('bad_token')