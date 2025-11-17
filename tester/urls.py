from django.urls import path
from . import views

app_name = 'tester'

urlpatterns = [
    path('', views.index, name='index'),
    path('run/<int:run_id>/', views.view_run, name='view_run'),
]
