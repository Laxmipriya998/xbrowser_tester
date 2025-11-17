from django import forms

BROWSER_CHOICES = (
    ('chrome', 'Chrome'),
    ('firefox', 'Firefox'),
)

class TestRequestForm(forms.Form):
    url = forms.URLField(label='Target URL', widget=forms.URLInput(attrs={'class':'form-control','placeholder':'https://example.com'}))
    browsers = forms.MultipleChoiceField(
        choices=BROWSER_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        initial=['chrome'],
        required=True,
        label='Select browsers'
    )
