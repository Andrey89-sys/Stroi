import math
from .models import Partner, ProductType, MaterialType


def calculate_discount(partner_id):
    try:
        partner = Partner.objects.get(id=partner_id)
        total_sales = partner.get_total_sales()
        if total_sales < 10000:
            discount = 0
        elif total_sales < 50000:
            discount = 5
        elif total_sales < 300000:
            discount = 10
        else:
            discount = 15
        return total_sales, discount
    except Partner.DoesNotExist:
        return 0, 0
    except Exception as e:
        print(f"Ошибка расчёта скидки: {e}")
        return 0, 0


def calculate_material(product_type_id, material_type_id, quantity, param1, param2):
    try:
        if not isinstance(quantity, int) or quantity <= 0:
            return -1
        if not isinstance(param1, (int, float)) or param1 <= 0:
            return -1
        if not isinstance(param2, (int, float)) or param2 <= 0:
            return -1

        product_type = ProductType.objects.get(id=product_type_id)
        material_type = MaterialType.objects.get(id=material_type_id)

        base_amount = param1 * param2 * product_type.coefficient * quantity
        total_amount = base_amount * (1 + material_type.defect_percentage / 100)

        return math.ceil(total_amount)
    except (ProductType.DoesNotExist, MaterialType.DoesNotExist):
        return -1
    except Exception as e:
        print(f"Ошибка расчёта материала: {e}")
        return -1