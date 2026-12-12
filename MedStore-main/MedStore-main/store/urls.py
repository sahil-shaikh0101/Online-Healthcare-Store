# store/urls.py
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('add/', views.add_medicine, name='add_medicine'),
    path('update/<int:id>/', views.update_medicine, name='update_medicine'),
    path('delete/<int:pk>/', views.delete_medicine, name='delete_medicine'),
    path('add-to-cart/<int:med_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='cart'),  # ✅ FIX HERE
    path('remove-from-cart/<int:med_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('buy-now/<int:medicine_id>/', views.buy_now, name='buy_now'),
    path('checkout/<int:medicine_id>/', views.checkout, name='checkout'),
    path('payment/form/', views.payment_form, name='payment_form'),
    path('payment/success/<int:payment_id>/', views.payment_success, name='payment_success'),
    path('payment/history/', views.payment_history, name='payment_history'),
    path('cart/increase/<int:med_id>/', views.increase_quantity, name='increase_quantity'),
    path('cart/decrease/<int:med_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('cart/', views.view_cart, name='view_cart')  ,
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register, name='register'),
    path('invoice/download/<int:payment_id>/', views.download_invoice, name='download_invoice'),
    path('chatbot-response/', views.chatbot_response, name='chatbot_response'),
    path('payment/form/', views.payment_form, name='payment_form'),
    path('pay/dummy/', views.dummy_payment, name='dummy_payment'),
    path('payment/success/<int:payment_id>/', views.payment_success, name='payment_success'),


]

