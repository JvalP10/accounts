from django.urls import path
from crm1.views import *
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('register/',registerPage,name='register'),
    path('login/',loginPage,name='login'),
    path('', home,name='home'),
    path('products/',products,name='products'),
    path('customer/<str:pk_test>/',customer,name='customer'),
    path('create_order/<str:pk>',createOrder,name='create_order'),
    path('update_order/<str:pk>',updateOrder,name='update_order'),
    path('delete_order/<str:pk>/',deleteOrder, name="delete_order"),
    path('logout/',logoutUser,name='logout'),
    path('user-page/',userPage,name='user-page'),
    path('account/',account,name='account'),

    path('reset_password/', auth_views.PasswordResetView.as_view(), name="reset_password"),
    path('reset_password_sent/', auth_views.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path('reset/<uidb64>/<token>', auth_views.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path('reset_password_complete/', auth_views.PasswordResetCompleteView.as_view(), name="password_reset_complete"),
    

]