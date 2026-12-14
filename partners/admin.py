from django.contrib import admin
from .models import (
    PartnerType, Partner, ProductType, Product,
    MaterialType, Material, ProductMaterial, Sale,
    UserRole, LoginLog
)


@admin.register(PartnerType)
class PartnerTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'partner_type', 'rating', 'director_name', 'email')
    list_filter = ('partner_type', 'rating')
    search_fields = ('name', 'director_name', 'email')


@admin.register(ProductType)
class ProductTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'coefficient')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'article', 'name', 'product_type')
    list_filter = ('product_type',)
    search_fields = ('name', 'article')


@admin.register(MaterialType)
class MaterialTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'defect_percentage')


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'material_type')
    list_filter = ('material_type',)


@admin.register(ProductMaterial)
class ProductMaterialAdmin(admin.ModelAdmin):
    list_display = ('product', 'material')


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('id', 'partner', 'product', 'quantity', 'sale_date')
    list_filter = ('sale_date', 'partner')


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')
    list_filter = ('role',)


@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'login_time', 'ip_address', 'success')
    list_filter = ('success', 'login_time')
    readonly_fields = ('user', 'login_time', 'ip_address', 'success')

    def has_add_permission(self, request):
        """Запрет ручного добавления записей — логи создаются автоматически"""
        return False

    def has_change_permission(self, request, obj=None):
        """Запрет редактирования логов"""
        return False