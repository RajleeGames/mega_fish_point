from django import forms
from django.contrib.auth.models import User
from .models import Category, Product, ProductUnit, Expense, ShopSettings, Purchase, Customer


class CleanModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault('class', 'toggle-input')
            elif isinstance(widget, forms.FileInput):
                widget.attrs.setdefault('class', 'file-input')
            else:
                widget.attrs.setdefault('class', 'form-control')


class ProductForm(CleanModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category', 'base_unit', 'low_stock_level', 'is_active']
        widgets = {
            'low_stock_level': forms.NumberInput(attrs={'step': 'any', 'inputmode': 'decimal'}),
        }


class ProductUnitForm(CleanModelForm):
    class Meta:
        model = ProductUnit
        fields = ['name', 'symbol', 'conversion_to_base', 'selling_price', 'is_default', 'is_active']
        widgets = {
            'conversion_to_base': forms.NumberInput(attrs={'step': 'any', 'inputmode': 'decimal'}),
            'selling_price': forms.NumberInput(attrs={'step': 'any', 'inputmode': 'decimal'}),
        }


class CategoryForm(CleanModelForm):
    class Meta:
        model = Category
        fields = ['name', 'is_active']


class ExpenseForm(CleanModelForm):
    class Meta:
        model = Expense
        fields = ['category', 'description', 'amount', 'expense_date']
        widgets = {
            'amount': forms.NumberInput(attrs={'step': 'any', 'inputmode': 'decimal'}),
            'expense_date': forms.DateInput(attrs={'type': 'date'}),
        }


class CustomerForm(CleanModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'phone', 'email', 'notes', 'is_active']
        widgets = {'notes': forms.Textarea(attrs={'rows': 3})}


class PurchaseMetaForm(CleanModelForm):
    """Only purchase metadata is editable. Quantity/cost stay immutable after stock receipt."""
    class Meta:
        model = Purchase
        fields = ['supplier_name', 'invoice_number', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class ShopSettingsForm(CleanModelForm):
    class Meta:
        model = ShopSettings
        fields = ['name', 'logo', 'phone', 'address', 'receipt_footer', 'currency', 'low_stock_default']
        widgets = {
            'logo': forms.FileInput(attrs={'accept': 'image/*'}),
            'low_stock_default': forms.NumberInput(attrs={'step': 'any', 'inputmode': 'decimal'}),
        }


ROLE_CHOICES = [('admin', 'Admin'), ('cashier', 'Cashier')]


class UserCreateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'password', 'is_active']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault('class', 'toggle-input')
            else:
                field.widget.attrs.setdefault('class', 'form-control')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
            user.profile.role = self.cleaned_data['role']
            user.profile.save(update_fields=['role'])
        return user


class UserEditForm(forms.ModelForm):
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Leave blank to keep current password'}),
        help_text='Leave blank if you do not want to change the password.'
    )
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'is_active']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['role'].initial = getattr(self.instance.profile, 'role', 'cashier')
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault('class', 'toggle-input')
            else:
                field.widget.attrs.setdefault('class', 'form-control')

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
            user.profile.role = self.cleaned_data['role']
            user.profile.save(update_fields=['role'])
        return user
