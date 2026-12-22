
from django import forms
from .models import Comment


class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ['name', 'body']

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'نام شما',
                'class': 'form-control',
                'maxlength': 255,
            }),

            'body': forms.Textarea(attrs={
                'placeholder': 'نظر خود را بنویسید...',
                'class': 'form-control',
                'rows': 4,
            }),
        }

    def clean_name(self):
        name = self.cleaned_data['name'].strip()

        if len(name) < 2:
            raise forms.ValidationError('نام باید حداقل ۲ کاراکتر باشد.')
        if len(name) > 255:
            raise forms.ValidationError('نام باید حدکثر 255 کاراکتر باشد.')

        return name

    def clean_body(self):
        body = self.cleaned_data['body'].strip()

        if len(body) < 5:
            raise forms.ValidationError('متن نظر باید حداقل ۵ کاراکتر باشد.')
        if len(body) > 5001:
            raise forms.ValidationError('متن نظر باید حداکثر 5 هزار کاراکتر باشد.')

        return body
