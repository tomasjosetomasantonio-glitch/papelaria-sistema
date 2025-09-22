from datetime import datetime, timedelta

def format_currency(value):
    return f"R$ {value:.2f}".replace(".", ",")

def format_date(date_string):
    date_obj = datetime.fromisoformat(date_string)
    return date_obj.strftime("%d/%m/%Y %H:%M")

def get_week_dates():
    today = datetime.now().date()
    start_week = today - timedelta(days=today.weekday())
    end_week = start_week + timedelta(days=6)
    return start_week, end_week

def get_month_dates():
    today = datetime.now().date()
    start_month = today.replace(day=1)
    if today.month == 12:
        end_month = today.replace(day=31)
    else:
        end_month = today.replace(month=today.month+1, day=1) - timedelta(days=1)
    return start_month, end_month

def generate_sales_report(start_date, end_date):
    from models import Sale
    sales = Sale.get_by_date_range(start_date, end_date)
    
    total_sales = sum(sale.total for sale in sales)
    total_items = sum(sum(item["quantity"] for item in sale.items) for sale in sales)
    
    # Group by product
    product_sales = {}
    for sale in sales:
        for item in sale.items:
            product_id = item["product_id"]
            if product_id not in product_sales:
                product_sales[product_id] = {
                    "quantity": 0,
                    "total": 0
                }
            product_sales[product_id]["quantity"] += item["quantity"]
            product_sales[product_id]["total"] += item["quantity"] * item["price"]
    
    # Group by payment method
    payment_methods = {}
    for sale in sales:
        method = sale.payment_method
        if method not in payment_methods:
            payment_methods[method] = 0
        payment_methods[method] += sale.total
    
    return {
        "period": f"{start_date.strftime('%d/%m/%Y')} a {end_date.strftime('%d/%m/%Y')}",
        "total_sales": total_sales,
        "total_items": total_items,
        "product_sales": product_sales,
        "payment_methods": payment_methods,
        "sales_count": len(sales)
    }