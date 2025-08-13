from rest_framework import serializers
from .models import User, Account

class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User(**validated_data)
        user.set_password(validated_data['password'])
        user.save()
        Account.objects.create(user=user)
        return user

class TransactionSerializer(serializers.Serializer):
    amount = serializers.FloatField()
