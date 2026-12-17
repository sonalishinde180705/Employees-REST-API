from django.urls import path
from . import views
from rest_framework_simplejwt.views import( TokenRefreshView, )
urlpatterns = [
    path('employees/',views.employee_list,name='employee_list'),
    path('employees/<int:pk>/', views.employee_datail, name='employee_detail'),
    path('employees/<int:pk>/update/', views.employee_update, name='employee_update'),
    path('employees/<int:pk>/delete/', views.employee_delete, name='employee_delete'),
    path('register/',views.register_user,name='register_user'),
    path('login/',views.login_user, name='login_user'),
    path('token/refresh/', TokenRefreshView.as_view()),
]
