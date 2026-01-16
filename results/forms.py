from django import forms
from .models import County


class CountyForm(forms.ModelForm):
    class Meta:
        model = County
        fields = ["name", "state"]

    def clean(self):
        cleaned = super().clean()
        name = cleaned.get("name")
        state = cleaned.get("state")
        if name and state:
            qs = County.objects.filter(name=name, state=state)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("Округ с таким именем уже существует в выбранном штате.")
        return cleaned
