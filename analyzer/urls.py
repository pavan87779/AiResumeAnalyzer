from django.urls import path
from . import views

urlpatterns = [

    path('', views.home, name='home'),

    path(
        'upload/',
        views.upload_resume,
        name='upload_resume'
    ),

    path(
        'resumes/',
        views.resume_list,
        name='resume_list'
    ),

    path(
        'job-match/<int:resume_id>/',
        views.job_match,
        name='job_match'
    ),

    path(
    'analytics/',
    views.analytics_dashboard,
    name='analytics_dashboard'
    ),

    path(
    'api/resumes/',
    views.resumes_api,
    name='resumes_api'
    ),

    path(
    'api/resume/<int:resume_id>/',
    views.single_resume_api,
    name='single_resume_api'
    ),

    path(
    'api/analytics/',
    views.analytics_api,
    name='analytics_api'
    ),

    path(
    'edit-resume/<int:resume_id>/',
    views.edit_resume,
    name='edit_resume'
    ),

    path(
    'delete-resume/<int:resume_id>/',
    views.delete_resume,
    name='delete_resume'
    ),

    path(
    'reanalyze/<int:resume_id>/',
    views.reanalyze_resume,
    name='reanalyze_resume'
    ),

]