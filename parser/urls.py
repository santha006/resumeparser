from django.urls import path
from . import views

app_name = 'parser'

urlpatterns = [
    path('', views.index, name='index'),
    path('api/parse/', views.parse_resume_view, name='parse'),
    path('api/resumes/', views.get_resumes, name='resumes'),
    path('api/export/csv/', views.export_csv, name='export_csv'),
    path('api/export/json/', views.export_json, name='export_json'),
    path('api/resumes/<int:resume_id>/delete/', views.delete_resume, name='delete_resume'),
    path('api/resumes/clear/', views.clear_all, name='clear_all'),
]
