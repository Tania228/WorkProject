from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import UserViewSet, AdminViewSet, MockBusinessViewSet



router = DefaultRouter()

router.register(r'users', UserViewSet, basename='user')
router.register(r'admins', AdminViewSet, basename='admin')
router.register(r'mocks', MockBusinessViewSet, basename='mock')

urlpatterns = [
    path('', include(router.urls)),
]