from rest_framework.routers import DefaultRouter
from .api import DeliveryViewSet
router = DefaultRouter()
router.register('deliveries', DeliveryViewSet, basename='delivery')
urlpatterns = router.urls
