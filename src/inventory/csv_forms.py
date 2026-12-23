from django import forms

MAX_BYTES = 1024 * 1024


class UploadForm(forms.Form):
    file = forms.FileField(label="Opening stock CSV")

    def clean_file(self):
        upload = self.cleaned_data["file"]
        if not upload.name.lower().endswith(".csv"):
            raise forms.ValidationError("Choose a .csv file")
        if upload.size > MAX_BYTES:
            raise forms.ValidationError("The file is larger than 1 MB")
        try:
            return upload.read().decode("utf-8-sig")
        except UnicodeDecodeError:
            raise forms.ValidationError('Save the file as "CSV UTF-8" and try again')
