from django.urls import path
from .views import home

urlpatterns = [
    path("", home, name="home"),
]
# Este é o urls.py PRINCIPAL do projeto (a pasta que tem o settings.py)
# Ajuste os imports conforme o nome real do seu app

from django.contrib import admin
from django.urls import path, include
from notas import views  # troque "notas" pelo nome real do seu app

urlpatterns = [
    path('admin/', admin.site.urls),

    # URLs prontas do Django: login, logout, reset de senha, etc.
    # Isso cria automaticamente:
    #   /accounts/login/
    #   /accounts/logout/
    #   /accounts/password_change/
    #   /accounts/password_reset/
    path('accounts/', include('django.contrib.auth.urls')),

    # Nossa view customizada de cadastro (o Django não tem uma pronta)
    path('accounts/cadastro/', views.cadastro, name='cadastro'),

    # Suas outras páginas do site
    path('', views.home, name='home'),
    path('nota/nova/', views.escrever_nota, name='escrever_nota'),
]
