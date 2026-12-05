from django import forms

from posts.models import Post, Report
from tags.models import Tag
from tags.tools import parse_tags
from tags.validators import validate_tags


class SearchForm(forms.Form):
    query = forms.CharField(
        required=False,
        label='Search',
        help_text='Enter tags separated by commas.',
    )

    def get_tags(self):
        query = self.cleaned_data.get('query', '')
        return parse_tags(query)


class PostCreateForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['image']

    tags = forms.CharField(
        widget=forms.Textarea(),
        help_text='Enter tags separated by commas. (For example: bug, four_legs, pink)'
    )

    def clean_tags(self):
        tags = parse_tags(self.cleaned_data['tags'])
        if not tags:
            raise forms.ValidationError('Enter at least one tag!')
        validate_tags(tags)
        return tags

    def save(self, commit=True):
        post = super().save(commit=commit)

        if commit:
            tags = []
            for name in self.cleaned_data['tags']:
                tag = Tag.objects.get_or_create(name=name)[0]
                tags.append(tag)
            post.tags.set(tags)

        return post


class PostEditForm(PostCreateForm):
    class Meta(PostCreateForm.Meta):
        fields = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tags'].widget = forms.Textarea(attrs={'rows': 3})
        names = [tag.name for tag in self.instance.tags.all()]
        self.initial['tags'] = ', '.join(names)


class ReportCreateForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['reason', 'details']
        widgets = {
            'details': forms.Textarea(attrs={'rows': 3, 'maxlength': 200}),
        }
        labels = {
            'reason': 'Reason',
            'details': 'Details',
        }
        help_texts = {
            'details': 'Optional (max 200 characters).',
        }
        error_messages = {
            'reason': {'required': 'Select a reason.'},
        }


class ReportResolveForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['reason', 'details', 'is_resolved']
        widgets = {
            'details': forms.Textarea(attrs={'rows': 3, 'maxlength': 200, 'readonly': True}),
        }
        labels = {
            'is_resolved': 'Resolved',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['reason'].disabled = True
        self.fields['details'].disabled = True
