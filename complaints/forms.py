from django import forms
from .models import Complaint, ComplaintUpdate, Category


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['category', 'title', 'description', 'location', 'ward_number',
                  'landmark', 'priority', 'image', 'document']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Describe the issue in detail...'}),
            'location': forms.TextInput(attrs={'placeholder': 'Full address of the issue location'}),
            'landmark': forms.TextInput(attrs={'placeholder': 'Nearby landmark for easy identification'}),
            'title': forms.TextInput(attrs={'placeholder': 'Brief title of the complaint'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(is_active=True)
        self.fields['priority'].initial = 'medium'


class ComplaintUpdateForm(forms.ModelForm):
    class Meta:
        model = ComplaintUpdate
        fields = ['new_status', 'remarks', 'attachment', 'is_public']
        widgets = {
            'remarks': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Add update remarks...'}),
            'new_status': forms.Select(),
        }

    def __init__(self, *args, **kwargs):
        self.complaint = kwargs.pop('complaint', None)
        super().__init__(*args, **kwargs)
        self.fields['new_status'].choices = Complaint.STATUS_CHOICES
        if self.complaint:
            self.fields['new_status'].initial = self.complaint.status


class AssignOfficerForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['assigned_officer', 'priority']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        self.fields['assigned_officer'].queryset = User.objects.filter(role='officer', is_active=True)


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['citizen_rating', 'citizen_feedback']
        widgets = {
            'citizen_feedback': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Share your experience...'}),
            'citizen_rating': forms.RadioSelect(),
        }


class ComplaintFilterForm(forms.Form):
    STATUS_ALL = ''
    status = forms.ChoiceField(
        choices=[('', 'All Status')] + Complaint.STATUS_CHOICES,
        required=False
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.filter(is_active=True),
        required=False,
        empty_label='All Categories'
    )
    priority = forms.ChoiceField(
        choices=[('', 'All Priorities')] + Complaint.PRIORITY_CHOICES,
        required=False
    )
    search = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Search by ID or title...'}))
    ward = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Ward no.'}))
