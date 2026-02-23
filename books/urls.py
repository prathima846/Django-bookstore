from django.contrib import admin
from django.urls import path, include
from books import views 

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='book_list'),  
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),  # ✅ ADD THIS LINE
    path('signup/', views.register, name='register'),
    path('product_details/<int:id>/', views.product_details, name='product_details'),
    path('api/', include('books.api_urls')), 
]