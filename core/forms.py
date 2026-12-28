from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from . import turnstile
from .models import User, Entity, KnowledgeBase, Announcement

class EntityForm(forms.ModelForm):
    position = forms.CharField(label='Contact position', max_length=200, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initial.setdefault('position', (self.instance.additional_info or {}).get('position', ''))
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.update({'class': 'form-select rounded-pill px-4'})
            else:
                field.widget.attrs.update({'class': 'form-control rounded-pill px-4'})

    class Meta:
        model = Entity
        fields = [
            'entity_type', 'name', 'phone', 'phone2', 'phone3', 'city', 'woreda', 'region',
            'location', 'registration_id', 'tvet_type', 'labor_id'
        ]

    def save(self, commit=True):
        # Other keys already stored in additional_info are left as they are.
        info = dict(self.instance.additional_info or {})
        position = self.cleaned_data.get('position')
        if position:
            info['position'] = position
        else:
            info.pop('position', None)
        self.instance.additional_info = info
        return super().save(commit)


class KnowledgeBaseForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
                field.widget.attrs.update({'class': 'form-select rounded-pill px-4'})
            else:
                field.widget.attrs.update({'class': 'form-control rounded-pill px-4'})

    class Meta:
        model = KnowledgeBase
        fields = ['question', 'answer', 'category']

class AnnouncementForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control rounded-pill px-4'})

    class Meta:
        model = Announcement
        fields = ['title', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control rounded-4 px-4'}),
        }

class LoginForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        'invalid_login': 'The username or password is incorrect. Please try again.',
    }

    def clean(self):
        # Checked first, so a bot never gets to test a password.
        if not turnstile.passed(self.request):
            raise forms.ValidationError(turnstile.FAILED_MESSAGE)
        return super().clean()


class AgentRegistrationForm(forms.ModelForm):
    """Short sign-up: one password field (the page has a Show button instead of a confirm box)."""
    email = forms.EmailField(required=True)
    password = forms.CharField(strip=False, widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('username', 'email')

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('That username is taken. Try another one.')
        return username

    def _post_clean(self):
        super()._post_clean()  # fills self.instance, so the validators can compare with it
        password = self.cleaned_data.get('password')
        if password:
            try:
                validate_password(password, self.instance)
            except forms.ValidationError as error:
                self.add_error('password', error)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        user.role = 'agent'
        if commit:
            user.save()
        return user
from django import forms

class AgencyUploadForm(forms.Form):
    file = forms.FileField(
        label='Excel file',
        help_text='Upload an Excel (.xlsx) file with columns: Name, Phone1, Phone2, City, Woreda'
    )    
class OSSCUploadForm(forms.Form):
    file = forms.FileField(
        label='Excel file',
        help_text='Upload an Excel (.xlsx) file with columns: Region, Zone/City, Woreda/Sub-City, OSSC Name'
    )    

class TVETUploadForm(forms.Form):
    file = forms.FileField(
        label='Excel file',
        help_text='Upload an Excel (.xlsx) file with columns: Institution Name, Region, Zone/ Town/ Sub city, Woreda, Type, labor id, phone no, phone no2, phone no3, Position'
    )