from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login, authenticate, logout
from .models import Book

# For API Views
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializer import BookSerializer


# Homepage: Show all books
def home(request):
    books = Book.objects.all()
    return render(request, "index.html", {'books': books})


# Product Details Page
def product_details(request, id):
    book = get_object_or_404(Book, id=id)
    return render(request, "products_details.html", {'book': book})


# Login View - FIXED
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Authenticate user
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Login successful
            auth_login(request, user)
            messages.success(request, f"Welcome back, {username}!")
            return redirect('book_list')
        else:
            # Login failed
            messages.error(request, "Invalid username or password")
            return redirect('login')
    
    # GET request - show login form
    return render(request, "login.html")


# Logout View - NEW
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully")
    return redirect('book_list')


# Register View - FIXED
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmpassword')  # Fixed field name

        # Validation
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('register')

        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        
        # Auto-login after registration
        auth_login(request, user)
        messages.success(request, "Registration successful! Welcome to Bookstore!")
        return redirect('book_list')

    return render(request, "register.html")


#************************ API VIEWS ****************************

@api_view(['GET'])
def get_books(request):
    books = Book.objects.all()
    serializer = BookSerializer(books, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_book_detail(request, pk):
    try:
        book = Book.objects.get(id=pk)
    except Book.DoesNotExist:
        return Response({"error": "Book not found"}, status=404)
    serializer = BookSerializer(book)
    return Response(serializer.data)


@api_view(['POST'])
def api_register(request):
    username = request.data.get('username')
    password = request.data.get('password')
    email = request.data.get('email')

    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(username=username, password=password, email=email)
    return Response({'message': 'User registered successfully'}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def api_login(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(request, username=username, password=password)
    if user is not None:
        auth_login(request, user)
        return Response({'message': 'Login successful'}, status=status.HTTP_200_OK)
    else:
        return Response({'error': 'Invalid Credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
def api_logout(request):
    if request.user.is_authenticated:
        logout(request)
        return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)
    else:
        return Response({'error': 'User not logged in'}, status=status.HTTP_400_BAD_REQUEST)