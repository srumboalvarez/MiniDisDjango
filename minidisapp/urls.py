from django.urls import path
from . import views

urlpatterns = [
    
    # HOME
    path('', views.home, name='home'),

    # URLS DE CLIENTS
    path('clients/', views.clients_list, name='clients_list'),
    path('clients/<int:pk>/', views.client_detail, name='client_detail'),
    path('clients/<int:pk>/editar/', views.client_edit, name='client_edit'),
    path('clients/nou/', views.client_create, name='client_create'),

    # URLS ALBARANS
    path('albarans/', views.albarans_list, name='albarans_list'),
    path('albarans/nova/', views.albara_create, name='albara_create'),
    path('albarans/nou-per-client/<int:client_pk>/', views.albara_create_for_client, name='albara_create_for_client'),
    path('albarans/<int:pk>/', views.albara_detail, name='albara_detail'),
    path('albarans/<int:pk>/afegir-linia/', views.linia_albara_add, name='linia_albara_add'),
    path('albarans/<int:pk>/estat/<str:nou_estat>/', views.albara_change_estat, name='albara_change_estat'),
    path('albarans/linia/<int:pk>/editar/', views.linia_albara_edit, name='linia_albara_edit'),

    # CONSULTA
    path('consulta/', views.consulta_form, name='consulta_form'),
    path('consulta/<str:numero_albara>/', views.consulta_resultat, name='consulta_resultat'),

    # CATALEF
    path('cataleg/', views.cataleg, name= "cataleg")
]
