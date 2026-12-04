from django import forms
from django.forms.models import ModelForm

from comments.models import Comment


class CommentForm(ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'maxlength': 200}),
        }
        labels = {'text': 'Message'}
        error_messages = {
            'text': {'required': 'Write a message.'},
        }


class CommentEditForm(ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'maxlength': 200}),
        }
        labels = {'text': 'Message'}
        error_messages = {
            'text': {'required': 'Write a message.'},
        }