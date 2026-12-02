from django import forms

from tags.tools import parse_tags


class SearchForm(forms.Form):
    query = forms.CharField(
        required=False,
        label='Search',
        help_text='Enter tags separated by commas.',
    )

    def get_tags(self):
        query = self.cleaned_data.get('query', '')
        return parse_tags(query)
