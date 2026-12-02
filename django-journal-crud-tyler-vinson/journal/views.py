from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import JournalEntryForm
from .models import JournalEntry


class OwnerScopedQuerysetMixin:
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.has_perm("journal.moderate_journal_entries"):
            return queryset
        return queryset.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_moderate"] = self.request.user.has_perm(
            "journal.moderate_journal_entries"
        )
        return context


class EntryListView(LoginRequiredMixin, OwnerScopedQuerysetMixin, ListView):
    model = JournalEntry
    template_name = "journal/entry_list.html"
    context_object_name = "entries"


class EntryDetailView(LoginRequiredMixin, OwnerScopedQuerysetMixin, DetailView):
    model = JournalEntry
    template_name = "journal/entry_detail.html"
    context_object_name = "entry"


class EntryCreateView(LoginRequiredMixin, CreateView):
    model = JournalEntry
    form_class = JournalEntryForm
    template_name = "journal/entry_form.html"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.get_absolute_url()


class EntryUpdateView(LoginRequiredMixin, OwnerScopedQuerysetMixin, UpdateView):
    model = JournalEntry
    form_class = JournalEntryForm
    template_name = "journal/entry_form.html"

    def get_success_url(self):
        return self.object.get_absolute_url()


class EntryDeleteView(LoginRequiredMixin, OwnerScopedQuerysetMixin, DeleteView):
    model = JournalEntry
    template_name = "journal/entry_confirm_delete.html"
    success_url = reverse_lazy("entry-list")
