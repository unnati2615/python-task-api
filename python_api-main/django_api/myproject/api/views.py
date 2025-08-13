from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Account
from .serializers import UserRegisterSerializer, TransactionSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    serializer = UserRegisterSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "User  created"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user = User.objects.filter(username=username).first()
    if user and user.check_password(password):
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def deposit(request):
    serializer = TransactionSerializer(data=request.data)
    if serializer.is_valid():
        amount = serializer.validated_data['amount']
        if amount <= 0:
            return Response({"detail": "Amount must be positive"}, status=status.HTTP_400_BAD_REQUEST)
        account = Account.objects.get(user=request.user)
        account.balance += amount
        account.save()
        return Response({"message": "Deposited", "balance": account.balance})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def withdraw(request):
    serializer = TransactionSerializer(data=request.data)
    if serializer.is_valid():
        amount = serializer.validated_data['amount']
        account = Account.objects.get(user=request.user)
        if amount <= 0:
            return Response({"detail": "Amount must be positive"}, status=status.HTTP_400_BAD_REQUEST)
        if amount > account.balance:
            return Response({"detail": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)
        account.balance -= amount
        account.save()
        return Response({"message": "Withdrawn", "balance": account.balance})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_balance(request):
    account = Account.objects.get(user=request.user)
    return Response({"user_id": str(request.user.id), "balance": account.balance})
