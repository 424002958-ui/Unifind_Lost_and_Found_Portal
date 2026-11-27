from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.password_validation import validate_password

from .models import ClaimRequest, Item, StudentProfile

User = get_user_model()

INPUT_CSS = (
    'w-full rounded-xl border border-slate-300 dark:border-slate-700 '
    'bg-white dark:bg-slate-900 px-3.5 py-2.5 text-sm '
    'text-slate-900 dark:text-slate-100 placeholder-slate-400 '
    'focus:outline-none focus:border-indigo-600 focus:ring-2 focus:ring-indigo-500/20'
)


class RoleLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Student ID',
        widget=forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'e.g. 424002958', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': INPUT_CSS + ' pr-11', 'placeholder': 'Password'}),
    )


class StudentRegisterForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'First name'}),
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'Last name'}),
    )
    student_id = forms.CharField(
        max_length=30,
        label='Student ID',
        widget=forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'e.g. 424002958'}),
    )
    contact = forms.CharField(
        max_length=120,
        label='Contact Info',
        widget=forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'Shared only after a claim is approved'}),
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'student_id', 'contact', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': INPUT_CSS + ' pr-11', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': INPUT_CSS + ' pr-11', 'placeholder': 'Confirm password'})

    def clean_student_id(self):
        sid = self.cleaned_data['student_id'].strip()
        if User.objects.filter(username__iexact=sid).exists() or StudentProfile.objects.filter(student_id__iexact=sid).exists():
            raise forms.ValidationError('An account with this Student ID already exists.')
        return sid

    def save(self, commit=True):
        user = super().save(commit=False)
        sid = self.cleaned_data['student_id'].strip()
        user.username = sid
        user.first_name = self.cleaned_data['first_name'].strip()
        user.last_name = self.cleaned_data['last_name'].strip()
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                student_id=sid,
                contact=self.cleaned_data['contact'].strip(),
            )
        return user


class StudentPasswordResetForm(forms.Form):
    student_id = forms.CharField(
        max_length=30,
        label='Student ID',
        widget=forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'e.g. 424002958', 'autofocus': True}),
    )
    contact = forms.CharField(
        max_length=120,
        label='Registered Contact Info',
        widget=forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'Phone number or contact used at signup'}),
    )
    new_password1 = forms.CharField(
        label='New password',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': INPUT_CSS + ' pr-11', 'placeholder': 'Enter new password'}),
    )
    new_password2 = forms.CharField(
        label='Confirm new password',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': INPUT_CSS + ' pr-11', 'placeholder': 'Confirm new password'}),
    )

    def clean(self):
        cleaned = super().clean()
        sid = cleaned.get('student_id', '').strip()
        contact = cleaned.get('contact', '').strip()
        pw1 = cleaned.get('new_password1')
        pw2 = cleaned.get('new_password2')

        if sid and contact:
            profile = StudentProfile.objects.select_related('user').filter(
                student_id__iexact=sid,
                contact__iexact=contact,
            ).first()
            if not profile:
                raise forms.ValidationError('No student account matched that Student ID and Contact Info.')
            cleaned['target_user'] = profile.user

        if pw1 and pw2:
            if pw1 != pw2:
                raise forms.ValidationError('The two password fields did not match.')
            validate_password(pw1, cleaned.get('target_user'))

        return cleaned

    def save(self):
        user = self.cleaned_data['target_user']
        user.set_password(self.cleaned_data['new_password1'])
        user.save(update_fields=['password'])
        return user


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ('item_type', 'title', 'category', 'location', 'description', 'image')
        widgets = {
            'item_type': forms.Select(attrs={'class': INPUT_CSS}),
            'title': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'e.g. Black leather wallet'}),
            'category': forms.Select(attrs={'class': INPUT_CSS}),
            'location': forms.TextInput(attrs={'class': INPUT_CSS, 'placeholder': 'e.g. Main Library, 2nd floor'}),
            'description': forms.Textarea(attrs={'class': INPUT_CSS, 'rows': 4, 'placeholder': 'Add helpful details (color, brand, distinguishing marks)...'}),
        }


class ClaimForm(forms.ModelForm):
    class Meta:
        model = ClaimRequest
        fields = ('verification_answer',)
        widgets = {
            'verification_answer': forms.Textarea(attrs={
                'class': INPUT_CSS,
                'rows': 3,
                'placeholder': 'Describe specific details to prove ownership or confirm where/when you found it...',
            }),
        }

    def __init__(self, *args, item=None, **kwargs):
        super().__init__(*args, item=item, **kwargs)
        if item and item.item_type == Item.ItemType.LOST:
            self.fields['verification_answer'].label = 'Where and when did you find this item?'
        else:
            self.fields['verification_answer'].label = 'Describe a unique detail to prove ownership'