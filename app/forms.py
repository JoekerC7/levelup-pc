from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Contato, Servico

User = get_user_model()


class FormCadastro(UserCreationForm):
    email = forms.EmailField(label="E-mail")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class FormPerfil(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {"first_name": "Nome", "last_name": "Sobrenome", "email": "E-mail"}


class FormContato(forms.ModelForm):
    class Meta:
        model = Contato
        fields = ("nome", "telefone", "email", "mensagem")
        widgets = {"mensagem": forms.Textarea(attrs={"rows": 6})}


class FormServico(forms.ModelForm):
    class Meta:
        model = Servico
        fields = ("nome", "descricao", "preco", "categoria", "imagem", "ativo")
        widgets = {"descricao": forms.Textarea(attrs={"rows": 5})}


class FormIntegrante(forms.Form):
    nome = forms.CharField(label="Nome completo", max_length=120)
    cargo = forms.CharField(max_length=80)
    biografia = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}))
    foto_url = forms.URLField(
        label="Foto (URL)",
        required=False,
        help_text="Informe o endereço de uma imagem pública.",
    )
