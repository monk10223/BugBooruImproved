from django.shortcuts import render
from django.views.generic import UpdateView, DeleteView, ListView


# Create your views here.
class CommentEditView(UpdateView):
    pass


class CommentDeleteView(DeleteView):
    pass


class RecentCommentsView(ListView):
    pass