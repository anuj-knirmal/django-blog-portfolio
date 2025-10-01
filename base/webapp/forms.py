from django import forms
from .models import Comment, ReplyComment,Blog

from ckeditor_uploader.widgets import CKEditorUploadingWidget

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['comment']
        
class ReplyCommentForm(forms.ModelForm):
    class Meta:
        model = ReplyComment
        fields = ['reply_comment']   
        
        
class SearchForm(forms.Form):
    query = forms.CharField(label='Search', max_length=100)       
    
    

# userforms


class BlogForm(forms.ModelForm):
    body = forms.CharField(widget=CKEditorUploadingWidget())

    class Meta:
        model = Blog
        fields = ['title', 'content', 'body', 'category_new', 'img']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'bg-gray-700 text-white rounded-lg px-4 py-3 w-full border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Enter title',
            }),
            'content': forms.Textarea(attrs={
                'class': 'bg-gray-700 text-white rounded-lg px-4 py-3 w-full border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 resize-y',
                'rows': 5,
                'placeholder': 'Enter short content',
            }),
            'category_new': forms.Select(attrs={
                'class': 'bg-gray-700 text-white rounded-lg px-4 py-3 w-full border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
            'img': forms.ClearableFileInput(attrs={
                'class': 'bg-gray-700 text-white rounded-lg px-4 py-2 w-full border border-gray-600 cursor-pointer focus:outline-none focus:ring-2 focus:ring-blue-500',
            }),
        }




# 1 Form to collect user's email for password reset
class ForgotPasswordEmailForm(forms.Form):
    email = forms.EmailField(
        label='Your Email',
        max_length=254,
        widget=forms.EmailInput(attrs={
            'class': 'w-full p-3 mt-3 bg-gray-800 text-white rounded border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-400',
            'placeholder': 'Enter your registered email',
        })
    )


# 2 Form to verify OTP
class OTPForm(forms.Form):
    otp = forms.CharField(
        label='Enter OTP',
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': 'w-full p-3 mt-3 bg-gray-800 text-white rounded border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-400',
            'placeholder': '6-digit OTP',
        })
    )


# 3 Form to reset the password
class ResetPasswordForm(forms.Form):
    new_password = forms.CharField(
        label='New Password',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full p-3 mt-3 bg-gray-800 text-white rounded border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-400',
            'placeholder': 'Enter new password',
        })
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full p-3 mt-3 bg-gray-800 text-white rounded border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-400',
            'placeholder': 'Confirm new password',
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")

        if new_password and confirm_password and new_password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
