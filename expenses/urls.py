from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, ExpenseViewSet
from .views import CategoryViewSet, ExpenseViewSet, IncomeViewSet
router = DefaultRouter()

router.register('categories', CategoryViewSet, basename='category')
router.register('expenses', ExpenseViewSet, basename='expense')
router.register('incomes', IncomeViewSet, basename='income')
urlpatterns = router.urls