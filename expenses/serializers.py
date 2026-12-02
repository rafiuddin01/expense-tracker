from rest_framework import serializers

from .models import Category, Expense

class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']

        from .models import Expense


class ExpenseSerializer(serializers.ModelSerializer):

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Amount must be greater than zero."
            )
        return value

    def validate_category(self, value):
        request = self.context.get('request')

        if request and value.user_id != request.user.id:
            raise serializers.ValidationError(
                "You cannot use another user's category."
            )

        return value
    class Meta:
        model = Expense
        fields = [
            'id',
            'title',
            'amount',
            'description',
            'category',
            'date',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

        