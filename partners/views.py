from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from functools import wraps
import csv

from .models import Partner, PartnerType, Sale, ProductType, MaterialType, UserRole
from .forms import PartnerForm
from .algorithms import calculate_discount, calculate_material


# ============================================================================
# СИСТЕМА РОЛЕЙ
# ============================================================================

def is_admin(user):
    """Проверка, является ли пользователь администратором"""
    if not user.is_authenticated:
        return False
    try:
        return user.role.role == 'admin'
    except UserRole.DoesNotExist:
        return False


def admin_required(view_func):
    """Декоратор для ограничения доступа только администраторам"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/admin/login/')
        if not is_admin(request.user):
            messages.error(request, 'У вас нет прав для выполнения этого действия')
            return redirect('partner_list')
        return view_func(request, *args, **kwargs)
    return wrapper


# ============================================================================
# ГЛАВНАЯ СТРАНИЦА — СПИСОК ПАРТНЁРОВ
# ============================================================================

def partner_list(request):
    """Главная страница: список партнёров с поиском и фильтрацией"""
    partners = Partner.objects.select_related('partner_type').all()

    # Поиск по наименованию или ФИО директора
    search_query = request.GET.get('search', '')
    if search_query:
        partners = partners.filter(
            Q(name__icontains=search_query) |
            Q(director_name__icontains=search_query)
        )

    # Фильтрация по типу партнёра
    type_filter = request.GET.get('type', '')
    if type_filter:
        partners = partners.filter(partner_type_id=type_filter)

    # Сообщение, если ничего не найдено
    if not partners.exists() and (search_query or type_filter):
        messages.warning(request, 'Партнёры по заданным критериям не найдены')

    partner_types = PartnerType.objects.all()

    return render(request, 'partners/partner_list.html', {
        'partners': partners,
        'partner_types': partner_types,
        'search_query': search_query,
        'type_filter': type_filter,
        'title': 'Список партнёров'
    })


# ============================================================================
# ДОБАВЛЕНИЕ ПАРТНЁРА (только для администратора)
# ============================================================================

@admin_required
def partner_add(request):
    """Добавление нового партнёра"""
    if request.method == 'POST':
        form = PartnerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Партнёр успешно добавлен!')
            return redirect('partner_list')
        else:
            messages.error(request, 'Исправьте ошибки в форме')
    else:
        form = PartnerForm()

    return render(request, 'partners/partner_form.html', {
        'form': form,
        'title': 'Добавление партнёра'
    })


# ============================================================================
# РЕДАКТИРОВАНИЕ ПАРТНЁРА (только для администратора)
# ============================================================================

@admin_required
def partner_edit(request, pk):
    """Редактирование партнёра"""
    partner = get_object_or_404(Partner, pk=pk)
    if request.method == 'POST':
        form = PartnerForm(request.POST, instance=partner)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные партнёра успешно обновлены!')
            return redirect('partner_list')
        else:
            messages.error(request, 'Исправьте ошибки в форме')
    else:
        form = PartnerForm(instance=partner)

    return render(request, 'partners/partner_form.html', {
        'form': form,
        'title': 'Редактирование партнёра'
    })


# ============================================================================
# ИСТОРИЯ РЕАЛИЗАЦИИ (доступно всем авторизованным)
# ============================================================================

@login_required
def partner_history(request, pk):
    """История реализации продукции партнёром"""
    partner = get_object_or_404(Partner, pk=pk)
    sales = partner.sales.select_related('product').all()
    total_sales, discount = calculate_discount(pk)

    return render(request, 'partners/partner_history.html', {
        'partner': partner,
        'sales': sales,
        'total_sales': total_sales,
        'discount': discount,
        'title': f'История реализации - {partner.name}'
    })


# ============================================================================
# РАСЧЁТ ПОТРЕБНОСТИ В МАТЕРИАЛЕ (доступно всем авторизованным)
# ============================================================================

@login_required
def calculate_material_view(request):
    """Страница расчёта количества материала"""
    result = None
    error = None
    defect_percentage = None

    product_types = ProductType.objects.all()
    material_types = MaterialType.objects.all()

    if request.method == 'POST':
        try:
            product_type_id = int(request.POST.get('product_type_id'))
            material_type_id = int(request.POST.get('material_type_id'))
            quantity = int(request.POST.get('quantity'))
            param1 = float(request.POST.get('param1'))
            param2 = float(request.POST.get('param2'))

            result = calculate_material(
                product_type_id, material_type_id, quantity, param1, param2
            )

            if result == -1:
                error = 'Ошибка расчёта: проверьте корректность введённых ID и параметров'
            else:
                material_type = MaterialType.objects.get(id=material_type_id)
                defect_percentage = material_type.defect_percentage
                messages.success(
                    request,
                    f'Для производства требуется {result} единиц материала '
                    f'(с учётом {defect_percentage}% брака)'
                )

        except (ValueError, TypeError):
            error = 'Ошибка расчёта: проверьте корректность введённых ID и параметров'
        except Exception as e:
            error = f'Произошла ошибка: {str(e)}'

    return render(request, 'partners/calculate_material.html', {
        'product_types': product_types,
        'material_types': material_types,
        'result': result,
        'error': error,
        'defect_percentage': defect_percentage,
        'title': 'Расчёт потребности в материале'
    })


# ============================================================================
# ЭКСПОРТ В CSV (только для администратора)
# ============================================================================

@admin_required
def export_partners_csv(request):
    """Экспорт списка партнёров в CSV"""
    try:
        partners = Partner.objects.select_related('partner_type').all()

        search_query = request.GET.get('search', '')
        if search_query:
            partners = partners.filter(
                Q(name__icontains=search_query) |
                Q(director_name__icontains=search_query)
            )

        type_filter = request.GET.get('type', '')
        if type_filter:
            partners = partners.filter(partner_type_id=type_filter)

        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="partners.csv"'

        writer = csv.writer(response)
        writer.writerow([
            'Наименование', 'Тип партнёра', 'Рейтинг',
            'Адрес', 'ФИО директора', 'Телефон', 'Email'
        ])

        for partner in partners:
            writer.writerow([
                partner.name,
                partner.partner_type.name,
                partner.rating,
                partner.address,
                partner.director_name,
                partner.phone,
                partner.email
            ])

        messages.success(request, 'Список партнёров успешно экспортирован в CSV')
        return response

    except PermissionError:
        messages.error(request, 'Ошибка доступа: файл заблокирован другой программой')
        return redirect('partner_list')
    except IOError as e:
        messages.error(request, f'Ошибка ввода-вывода: {str(e)}')
        return redirect('partner_list')
    except Exception as e:
        messages.error(request, f'Ошибка при экспорте: {str(e)}')
        return redirect('partner_list')