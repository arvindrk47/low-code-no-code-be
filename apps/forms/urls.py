from django.urls import path
from .views import (
    FormDefinitionListCreateView, FormDefinitionDetailView, FormPublishView,
    FormSubmissionListView, PublicFormView, PublicFormSubmitView,
)

urlpatterns = [
    path('forms/', FormDefinitionListCreateView.as_view()),
    path('forms/<uuid:form_id>/', FormDefinitionDetailView.as_view()),
    path('forms/<uuid:form_id>/publish/', FormPublishView.as_view()),
    path('forms/<uuid:form_id>/submissions/', FormSubmissionListView.as_view()),
    path('forms/public/<slug:slug>/', PublicFormView.as_view()),
    path('forms/public/<slug:slug>/submit/', PublicFormSubmitView.as_view()),
]
