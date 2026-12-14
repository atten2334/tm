from django.urls import path
from rest_framework import routers

from .views import TaskViewSet, CategoryViewSet

router = routers.DefaultRouter()
router.register(r'api/categories', CategoryViewSet, basename='category')
router.register(r'api/tasks', TaskViewSet, basename="task")
urlpatterns = router.urls
