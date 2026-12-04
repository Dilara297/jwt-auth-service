import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

# Fixture: Her testten önce bize temiz bir API istemcisi verir
@pytest.fixture
def api_client():
    return APIClient()

# Fixture: Testlerde kullanacağımız standart bir kullanıcı oluşturur
@pytest.fixture
def create_user(db):
    def make_user(**kwargs):
        kwargs.setdefault('username', 'testuser')
        kwargs.setdefault('email', 'test@example.com')
        kwargs.setdefault('password', 'StrongPass123!')
        kwargs.setdefault('role', 'USER')
        return User.objects.create_user(**kwargs)
    return make_user


@pytest.mark.django_db
def test_user_registration_hashes_password(api_client):
    """Kayıt olan kullanıcının şifresi hash'lenmeli ve varsayılan rolü USER olmalı."""
    url = reverse('auth_register')
    payload = {
        'username': 'dilara',
        'email': 'dilara@example.com',
        'password': 'SecurePassword123!'
    }
    response = api_client.post(url, payload, format='json')
    
    assert response.status_code == status.HTTP_201_CREATED
    user = User.objects.get(email='dilara@example.com')
    assert user.password != 'SecurePassword123!'
    assert user.check_password('SecurePassword123!') is True
    assert user.role == 'USER'


@pytest.mark.django_db
def test_privilege_escalation_on_registration_blocked(api_client):
    """Kayıt isteğinde role='ADMIN' gönderilse bile kullanıcı rolü USER kalmalı."""
    url = reverse('auth_register')
    payload = {
        'username': 'hacker',
        'email': 'hacker@example.com',
        'password': 'StrongPassword123!',
        'role': 'ADMIN'
    }
    response = api_client.post(url, payload, format='json')
    
    assert response.status_code == status.HTTP_201_CREATED
    user = User.objects.get(email='hacker@example.com')
    assert user.role == 'USER'

@pytest.mark.django_db
def test_login_and_jwt_token_generation(api_client, create_user):
    """Doğru bilgilerle giriş yapıldığında access ve refresh token dönmeli."""
    create_user(email='login@example.com', password='MySecretPassword1')
    url = reverse('token_obtain_pair')
    
    response = api_client.post(url, {
        'email': 'login@example.com',
        'password': 'MySecretPassword1'
    }, format='json')
    
    assert response.status_code == status.HTTP_200_OK
    assert 'access' in response.data
    assert 'refresh' in response.data


@pytest.mark.django_db
def test_rbac_permissions_for_roles(api_client, create_user):
    """Standart USER admin alanına girememeli (403), ADMIN girebilmeli (200)."""
    normal_user = create_user(username='user1', email='user@example.com', role='USER')
    admin_user = create_user(username='admin1', email='admin@example.com', role='ADMIN')
    admin_url = reverse('admin_area')

    # 1. Standart kullanıcı ile dene -> 403 Forbidden bekleriz
    api_client.force_authenticate(user=normal_user)
    res_user = api_client.get(admin_url)
    assert res_user.status_code == status.HTTP_403_FORBIDDEN

    # 2. Admin kullanıcı ile dene -> 200 OK bekleriz
    api_client.force_authenticate(user=admin_user)
    res_admin = api_client.get(admin_url)
    assert res_admin.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(api_client, create_user):
    """Logout sonrası aynı refresh token ile yeni access token alınamamalı."""
    create_user(email='logout@example.com', password='Password123!')
    
    # Önce giriş yap ve token'ları al
    login_res = api_client.post(reverse('token_obtain_pair'), {
        'email': 'logout@example.com',
        'password': 'Password123!'
    }, format='json')
    access_token = login_res.data['access']
    refresh_token = login_res.data['refresh']

    # Logout isteği at (Header'a access token koyarak)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
    logout_res = api_client.post(reverse('auth_logout'), {'refresh': refresh_token}, format='json')
    assert logout_res.status_code == status.HTTP_200_OK

    # Kara listeye alınan refresh token ile tekrar yeni token almayı dene -> 401 Unauthorized bekleriz
    refresh_res = api_client.post(reverse('token_refresh'), {'refresh': refresh_token}, format='json')
    assert refresh_res.status_code == status.HTTP_401_UNAUTHORIZED
    
    
@pytest.mark.django_db
def test_logout_with_invalid_refresh_token_returns_400(api_client, create_user):
    """Geçersiz refresh token ile logout isteği 500 yerine 400 dönmeli."""
    user = create_user(email='badlogout@example.com')
    api_client.force_authenticate(user=user)

    response = api_client.post(
        reverse('auth_logout'),
        {'refresh': 'gecersiz-bozuk-bir-token'},
        format='json'
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert 'refresh' in response.data


@pytest.mark.django_db
def test_token_rotation_blacklists_old_refresh_token(api_client, create_user):
    """Token yenilendiğinde yeni refresh token dönmeli ve eski token kara listeye alınmalı."""
    create_user(email='rotate@example.com', password='Password123!')

    # 1. Giriş yap ve ilk refresh token'ı al
    login_res = api_client.post(reverse('token_obtain_pair'), {
        'email': 'rotate@example.com',
        'password': 'Password123!'
    }, format='json')
    old_refresh = login_res.data['refresh']

    # 2. Yenileme isteği at -> yeni access ve yeni refresh dönmeli
    rotate_res = api_client.post(
        reverse('token_refresh'),
        {'refresh': old_refresh},
        format='json'
    )
    assert rotate_res.status_code == status.HTTP_200_OK
    assert 'access' in rotate_res.data
    assert 'refresh' in rotate_res.data
    assert rotate_res.data['refresh'] != old_refresh

    # 3. Eski refresh token'ı tekrar kullanmayı dene -> 401 dönmeli
    reuse_res = api_client.post(
        reverse('token_refresh'),
        {'refresh': old_refresh},
        format='json'
    )
    assert reuse_res.status_code == status.HTTP_401_UNAUTHORIZED