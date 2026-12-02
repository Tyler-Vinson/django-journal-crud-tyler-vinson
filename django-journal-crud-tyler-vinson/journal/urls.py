from django.urls import path

from .views import (
    EntryCreateView,
    EntryDeleteView,
    EntryDetailView,
    EntryListView,
    EntryUpdateView,
)


urlpatterns = [
    path("", EntryListView.as_view(), name="entry-list"),
    path("new/", EntryCreateView.as_view(), name="entry-create"),
    path("<int:pk>/", EntryDetailView.as_view(), name="entry-detail"),
    path("<int:pk>/edit/", EntryUpdateView.as_view(), name="entry-update"),
    path("<int:pk>/delete/", EntryDeleteView.as_view(), name="entry-delete"),
]
