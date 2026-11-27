from django import forms

class VideoUploadForm(forms.Form):
    video = forms.FileField(label='Upload Video')

class FeedbackForm(forms.Form):
    feedback_text = forms.CharField(widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter your feedback here...'}))