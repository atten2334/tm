from rest_framework import serializers
from .models import Category, Task

from django.utils import timezone


class CategorySerializer(serializers.ModelSerializer):

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Category
        fields = ["id", "name", "description", "user", "created_at"]
        read_only_fields = ["created_at"]
        validators = [
            serializers.UniqueTogetherValidator(
                queryset=Category.objects.all(),
                fields=["name", "user"],
                message="Category name must be unique."
            )
        ]

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Category name cannot be empty.")
        return value


class TaskSerializer(serializers.ModelSerializer):

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source="category",
        write_only=True,
        required=False,
        allow_null=True
    )
    validators = [
        serializers.UniqueTogetherValidator(
            queryset=Task.objects.all(),
            fields=["title", "user"],
            message="Task name must be unique."
        )
    ]

    class Meta:
        model = Task
        fields = ["id", "title", "description", "user", "created_at",
                  "updated_at", "category", "category_id", "due_date", "priority", "status"]
        read_only_fields = ["created_at", "updated_at"]

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            fields["category_id"].queryset = Category.objects.filter(
                user=request.user)
        else:
            fields["category_id"].queryset = Category.objects.none()
        return fields

    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Task title cannot be empty.")
        return value

    def validate_due_date(self, value):
        if value and value < timezone.now().date():
            raise serializers.ValidationError(
                "Due date cannot be lower than current time")
        return value
