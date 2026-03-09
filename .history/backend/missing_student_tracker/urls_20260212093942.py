from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("admin/missing", MissingPersonAdminView)
router.register("admin/students", StudentAdminView)
router.register("admin/cctv", CCTVAdminView)

urlpatterns += router.urls

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
from rest_framework_simplejwt.views import TokenObtainPairView

urlpatterns += [
    path("api/admin/login/", TokenObtainPairView.as_view()),
]
