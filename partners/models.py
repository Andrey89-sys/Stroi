from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User


# ============================================================================
# СПРАВОЧНИКИ
# ============================================================================

class PartnerType(models.Model):
    """Тип партнёра (справочник)"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название типа')

    class Meta:
        db_table = 'partner_type'
        verbose_name = 'Тип партнёра'
        verbose_name_plural = 'Типы партнёров'

    def __str__(self):
        return self.name


class ProductType(models.Model):
    """Тип продукции (с коэффициентом для расчёта)"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название типа')
    coefficient = models.FloatField(verbose_name='Коэффициент')

    class Meta:
        db_table = 'product_type'
        verbose_name = 'Тип продукции'
        verbose_name_plural = 'Типы продукции'

    def __str__(self):
        return self.name


class MaterialType(models.Model):
    """Тип материала (с процентом брака)"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название типа')
    defect_percentage = models.FloatField(verbose_name='Процент брака')

    class Meta:
        db_table = 'material_type'
        verbose_name = 'Тип материала'
        verbose_name_plural = 'Типы материалов'

    def __str__(self):
        return self.name


# ============================================================================
# ОСНОВНЫЕ СУЩНОСТИ
# ============================================================================

class Partner(models.Model):
    """Партнёр производителя стройматериалов"""
    partner_type = models.ForeignKey(
        PartnerType,
        on_delete=models.RESTRICT,
        db_column='partner_type_id',
        verbose_name='Тип партнёра'
    )
    name = models.CharField(max_length=255, verbose_name='Наименование')
    director_name = models.CharField(max_length=255, blank=True, null=True, verbose_name='ФИО директора')
    address = models.TextField(blank=True, null=True, verbose_name='Адрес')
    phone = models.CharField(max_length=50, blank=True, null=True, verbose_name='Телефон')
    email = models.EmailField(blank=True, null=True, verbose_name='Email')
    rating = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name='Рейтинг'
    )

    class Meta:
        db_table = 'partner'
        verbose_name = 'Партнёр'
        verbose_name_plural = 'Партнёры'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_total_sales(self):
        """Общий объём продаж партнёра (линейный алгоритм через SQL SUM)"""
        from django.db.models import Sum
        result = self.sales.aggregate(total=Sum('quantity'))
        return result['total'] or 0

    def get_discount(self):
        """
        Расчёт индивидуальной скидки по градации (алгоритм с ветвлением).
        Градация:
        - до 10 000 руб. — 0%
        - от 10 000 до 50 000 руб. — 5%
        - от 50 000 до 300 000 руб. — 10%
        - более 300 000 руб. — 15%
        """
        total = self.get_total_sales()
        if total < 10000:
            return 0
        elif total < 50000:
            return 5
        elif total < 300000:
            return 10
        else:
            return 15


class Product(models.Model):
    """Продукция"""
    product_type = models.ForeignKey(
        ProductType,
        on_delete=models.RESTRICT,
        db_column='product_type_id',
        verbose_name='Тип продукции'
    )
    article = models.CharField(max_length=50, blank=True, null=True, verbose_name='Артикул')
    name = models.CharField(max_length=255, verbose_name='Наименование')

    class Meta:
        db_table = 'product'
        verbose_name = 'Продукция'
        verbose_name_plural = 'Продукция'

    def __str__(self):
        return self.name


class Material(models.Model):
    """Материал"""
    material_type = models.ForeignKey(
        MaterialType,
        on_delete=models.RESTRICT,
        db_column='material_type_id',
        verbose_name='Тип материала'
    )
    name = models.CharField(max_length=255, verbose_name='Наименование')

    class Meta:
        db_table = 'material'
        verbose_name = 'Материал'
        verbose_name_plural = 'Материалы'

    def __str__(self):
        return self.name


# ============================================================================
# СВЯЗУЮЩИЕ ТАБЛИЦЫ
# ============================================================================

class ProductMaterial(models.Model):
    """Рецептура производства (связь многие-ко-многим)"""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        db_column='product_id',
        verbose_name='Продукция'
    )
    material = models.ForeignKey(
        Material,
        on_delete=models.CASCADE,
        db_column='material_id',
        verbose_name='Материал'
    )

    class Meta:
        db_table = 'product_material'
        unique_together = ('product', 'material')
        verbose_name = 'Рецептура'
        verbose_name_plural = 'Рецептуры'

    def __str__(self):
        return f"{self.product.name} - {self.material.name}"


class Sale(models.Model):
    """История реализации (продажи)"""
    partner = models.ForeignKey(
        Partner,
        on_delete=models.CASCADE,
        related_name='sales',
        db_column='partner_id',
        verbose_name='Партнёр'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.RESTRICT,
        db_column='product_id',
        verbose_name='Продукция'
    )
    quantity = models.IntegerField(verbose_name='Количество')
    sale_date = models.DateField(verbose_name='Дата продажи')

    class Meta:
        db_table = 'sale'
        verbose_name = 'Продажа'
        verbose_name_plural = 'Продажи'
        ordering = ['-sale_date']

    def __str__(self):
        return f"{self.partner.name} - {self.product.name} ({self.quantity})"


# ============================================================================
# СИСТЕМА РОЛЕЙ И АВТОРИЗАЦИИ (День 4)
# ============================================================================

class UserRole(models.Model):
    """Роль пользователя (Администратор / Менеджер)"""
    ROLE_CHOICES = [
        ('admin', 'Администратор'),
        ('manager', 'Менеджер'),
    ]
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='role',
        verbose_name='Пользователь'
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='manager',
        verbose_name='Роль'
    )

    class Meta:
        db_table = 'user_role'
        verbose_name = 'Роль пользователя'
        verbose_name_plural = 'Роли пользователей'

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class LoginLog(models.Model):
    """Лог входов в административную панель"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='login_logs',
        verbose_name='Пользователь'
    )
    login_time = models.DateTimeField(auto_now_add=True, verbose_name='Время входа')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='IP-адрес')
    success = models.BooleanField(default=True, verbose_name='Успешный вход')

    class Meta:
        db_table = 'login_log'
        verbose_name = 'Лог входа'
        verbose_name_plural = 'Логи входов'
        ordering = ['-login_time']

    def __str__(self):
        status = 'успешно' if self.success else 'неудачно'
        return f"{self.user.username} - {self.login_time} ({status})"