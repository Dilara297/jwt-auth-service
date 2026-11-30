# JWT Authentication & RBAC Microservice

Django REST Framework (DRF), SimpleJWT, Pytest ve OpenAPI/Swagger kullanılarak geliştirilmiş; Rol Bazlı Erişim Kontrolü (RBAC), Token Blacklist güvenliği ve GitHub Actions CI/CD otomasyonuna sahip kimlik doğrulama servisi.

## Mimari ve Öne Çıkan Özellikler

- **Özelleştirilmiş Kullanıcı Modeli (`AbstractUser`):** E-posta tabanlı kimlik doğrulama ve veritabanı seviyesinde rol yönetimi (`ADMIN`, `EDITOR`, `USER`).
- **JWT Token Yaşam Döngüsü:** Kısa ömürlü Access Token (15 dk) ve Refresh Token (7 gün) rotasyonu.
- **Token Blacklist Güvenliği:** Çıkış (Logout) işlemlerinde ve token yenilemelerinde eski Refresh Token'ların kara listeye alınarak tekrar kullanımının engellenmesi.
- **Özel Yetkilendirme Katmanı (Custom Permissions):** `BasePermission` sınıfları ile rol bazlı endpoint koruması (`401 Unauthorized` vs `403 Forbidden` ayrımı).
- **İnteraktif API Dokümantasyonu:** `drf-spectacular` (OpenAPI 3.0) ile tarayıcı üzerinden doğrudan test edilebilir Swagger UI arayüzü.
- **Otomatik Test ve CI/CD:** `pytest-django` ile yazılmış entegrasyon testleri ve her `push` işleminde otomatik tetiklenen GitHub Actions hattı.

## API Endpoint'leri

| Metot | Endpoint | Açıklama | Yetki |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | Yeni kullanıcı kaydı (PBKDF2 şifreleme) | Herkese Açık |
| `POST` | `/api/auth/login/` | Access ve Refresh token üretimi | Herkese Açık |
| `POST` | `/api/auth/token/refresh/` | Yeni Access token alma ve eskiyi iptal etme | Herkese Açık |
| `POST` | `/api/auth/logout/` | Refresh token'ı kara listeye alma | Giriş Yapmış Kullanıcı |
| `GET` | `/api/auth/admin-area/` | Yönetici paneli testi | Sadece `ADMIN` |
| `GET` | `/api/auth/editor-area/` | Editör paneli testi | `ADMIN` ve `EDITOR` |
| `GET` | `/api/docs/` | İnteraktif Swagger UI API dokümantasyonu | Herkese Açık |

## Kurulum ve Çalıştırma

Projeyi klonlayın, sanal ortamı oluşturun ve bağımlılıkları yükleyin:

```bash
git clone https://github.com/Dilara297/jwt-auth-service.git
cd jwt-auth-service
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Proje kök dizininde `.env` dosyası oluşturun:

```env
SECRET_KEY=en-az-32-karakterlik-rastgele-bir-anahtar
DEBUG=True
```

Veritabanı tablolarını oluşturun:

```bash
python manage.py migrate
```

Rol atama (`ADMIN` / `EDITOR`):

```bash
python manage.py createsuperuser
```

Komutuyla yönetici hesabı oluşturun, ardından /admin/ panelinden ilgili kullanıcının Rol Yönetimi alanından rolünü güncelleyin.

## Sunucuyu Başlatma ve Canlı Test (Swagger UI)

```bash
python manage.py runserver
```

Sunucu ayağa kalktıktan sonra tarayıcıdan <http://127.0.0.1:8000/api/docs/> adresine giderek tüm endpoint'leri interaktif olarak test edebilirsiniz.

## Otomatik Entegrasyon Testlerini Çalıştırma

```bash
pytest -v
```