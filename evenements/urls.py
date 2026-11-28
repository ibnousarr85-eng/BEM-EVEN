
from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),

    path(
        'evenement/<int:id>/',
        views.detail_evenement,
        name='detail_evenement'
    ),

    path(
        'billet/<str:reference>/',
        views.billet,
        name='billet'
    ),

    path(
        'controle-billets/',
        views.controle_billets,
        name='controle_billets'
    ),

    path(
        'tableau-de-bord/',
        views.tableau_de_bord,
        name='tableau_de_bord'
    ),

    path(
        'espace-organisateur/',
        views.espace_organisateur,
        name='espace_organisateur'
    ),

    path(
    'espace-participant/',
    views.espace_participant,
    name='espace_participant'
),
]
