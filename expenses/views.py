
from django.db.models import Sum

from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Expense, Income
from .serializers import (
    CategorySerializer,
    ExpenseSerializer,
    IncomeSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Category.objects.none()

        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "date"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Expense.objects.none()

        return Expense.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class IncomeViewSet(viewsets.ModelViewSet):
    serializer_class = IncomeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Income.objects.none()

        return Income.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        total_income = (
            Income.objects.filter(user=request.user)
            .aggregate(total=Sum("amount"))["total"] or 0
        )

        total_expenses = (
            Expense.objects.filter(user=request.user)
            .aggregate(total=Sum("amount"))["total"] or 0
        )

        balance = total_income - total_expenses

        return Response({
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": balance,
        })


class MonthlyReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        month_value = request.query_params.get("month")
        year_value = request.query_params.get("year")

        if not month_value or not year_value:
            return Response(
                {"error": "Month and year are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            month_value = int(month_value)
            year_value = int(year_value)
        except ValueError:
            return Response(
                {"error": "Month and year must be numbers."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            not 1 <= month_value <= 12
            or not 1 <= year_value <= 9999
        ):
            return Response(
                {"error": "Invalid month or year."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        total_income = (
            Income.objects.filter(
                user=request.user,
                date__month=month_value,
                date__year=year_value,
            ).aggregate(total=Sum("amount"))["total"] or 0
        )

        total_expenses = (
            Expense.objects.filter(
                user=request.user,
                date__month=month_value,
                date__year=year_value,
            ).aggregate(total=Sum("amount"))["total"] or 0
        )

        balance = total_income - total_expenses

        return Response({
            "month": month_value,
            "year": year_value,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": balance,
        })
