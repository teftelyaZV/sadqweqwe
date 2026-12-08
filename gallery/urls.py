from django.urls import path

from .views import (
    ExhibitCreateView,
    ExhibitDeleteView,
    ExhibitDetailView,
    ExhibitListView,
    ExhibitUpdateView,
    ExhibitionListView,
    HomeView,
    TourCreateView,
)

app_name = 'gallery'

urlpatterns = [
    path('', HomeView.as_view(), name='index'),
    path('exhibits/', ExhibitListView.as_view(), name='exhibit_list'),
    path('exhibits/create/', ExhibitCreateView.as_view(), name='exhibit_create'),
    path('exhibits/<int:pk>/', ExhibitDetailView.as_view(), name='exhibit_detail'),
    path('exhibits/<int:pk>/edit/', ExhibitUpdateView.as_view(), name='exhibit_update'),
    path('exhibits/<int:pk>/delete/', ExhibitDeleteView.as_view(), name='exhibit_delete'),
    path('exhibitions/', ExhibitionListView.as_view(), name='exhibition_list'),
    path('tours/create/', TourCreateView.as_view(), name='tour_create'),
]
