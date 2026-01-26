from django import forms
from .models import Client, Albara, LiniaAlbara


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            'codi_client', 'nom_comercial', 'cif', 'persona_contacte',
            'telefon', 'email', 'adreca_entrega', 'poblacio',
            'codi_postal', 'actiu'
        ]

class AlbaraForm(forms.ModelForm):
    class Meta:
        model = Albara
        fields = ['client', 'data_entrega_prevista', 'observacions']


class LiniaAlbaraForm(forms.ModelForm):
    class Meta:
        model = LiniaAlbara
        fields = ['nom_producte', 'quantitat', 'preu_unitari', 'notes']


class ConsultaForm(forms.Form):
    numero_albara = forms.CharField(label='Número d\'albarà')