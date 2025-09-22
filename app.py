from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from models import User, Product, Sale
from utils import format_currency, format_date, get_week_dates, get_month_dates, generate_sales_report
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Create admin user if not exists
def create_admin_user():
    admin = User.get_by_username("admin")
    if not admin:
        admin = User("admin", "admin123", "admin")
        admin.save()

create_admin_user()

@app.route('/')
def index():
    if 'user' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.authenticate(username, password)
        if user:
            session['user'] = {
                'id': user.id,
                'username': user.username,
                'role': user.role
            }
            return redirect(url_for('dashboard'))
        else:
            flash('Usuário ou senha inválidos')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    # Get today's sales
    today = datetime.now().date()
    sales_today = Sale.get_by_date_range(today, today)
    total_today = sum(sale.total for sale in sales_today)
    
    # Get week sales
    start_week, end_week = get_week_dates()
    sales_week = Sale.get_by_date_range(start_week, end_week)
    total_week = sum(sale.total for sale in sales_week)
    
    # Get low stock products
    products = Product.get_all()
    low_stock = [p for p in products if p.stock < 10]
    
    return render_template('dashboard.html', 
                         total_today=format_currency(total_today),
                         total_week=format_currency(total_week),
                         low_stock=low_stock)

@app.route('/products')
def products():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    products = Product.get_all()
    return render_template('products.html', products=products, format_currency=format_currency)

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if 'user' not in session or session['user']['role'] != 'admin':
        flash('Acesso não autorizado')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'].replace(',', '.'))
        stock = int(request.form['stock'])
        category = request.form['category']
        
        product = Product(name, description, price, stock, category)
        product.save()
        flash('Produto adicionado com sucesso')
        return redirect(url_for('products'))
    
    return render_template('add_product.html')

@app.route('/edit_product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    if 'user' not in session or session['user']['role'] != 'admin':
        flash('Acesso não autorizado')
        return redirect(url_for('dashboard'))
    
    product = Product.get_by_id(product_id)
    if not product:
        flash('Produto não encontrado')
        return redirect(url_for('products'))
    
    if request.method == 'POST':
        product.name = request.form['name']
        product.description = request.form['description']
        product.price = float(request.form['price'].replace(',', '.'))
        product.stock = int(request.form['stock'])
        product.category = request.form['category']
        
        product.save()
        flash('Produto atualizado com sucesso')
        return redirect(url_for('products'))
    
    return render_template('edit_product.html', product=product)

@app.route('/delete_product/<int:product_id>')
def delete_product(product_id):
    if 'user' not in session or session['user']['role'] != 'admin':
        flash('Acesso não autorizado')
        return redirect(url_for('dashboard'))
    
    from database import db
    db.delete("products", product_id)
    flash('Produto excluído com sucesso')
    return redirect(url_for('products'))

@app.route('/sales')
def sales():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    sales = Sale.get_all()
    return render_template('sales.html', sales=sales, format_currency=format_currency, format_date=format_date)

@app.route('/new_sale', methods=['GET', 'POST'])
def new_sale():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    products = Product.get_all()
    
    if request.method == 'POST':
        items = []
        total = 0
        
        # Process items
        for i in range(len(products)):
            quantity = request.form.get(f'quantity_{i}')
            if quantity and int(quantity) > 0:
                product = products[i]
                item_total = product.price * int(quantity)
                items.append({
                    'product_id': product.id,
                    'name': product.name,
                    'quantity': int(quantity),
                    'price': product.price,
                    'total': item_total
                })
                total += item_total
        
        if not items:
            flash('Nenhum item selecionado')
            return render_template('new_sale.html', products=products, format_currency=format_currency)
        
        payment_method = request.form['payment_method']
        seller = session['user']['username']
        
        sale = Sale(items, total, payment_method, seller)
        sale.save()
        flash('Venda registrada com sucesso')
        return redirect(url_for('sales'))
    
    return render_template('new_sale.html', products=products, format_currency=format_currency)

@app.route('/reports')
def reports():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    # Default to current week
    start_week, end_week = get_week_dates()
    report = generate_sales_report(start_week, end_week)
    
    return render_template('reports.html', 
                         report=report, 
                         format_currency=format_currency,
                         start_date=start_week.strftime('%Y-%m-%d'),
                         end_date=end_week.strftime('%Y-%m-%d'))

@app.route('/generate_report', methods=['POST'])
def generate_report():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
    end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d').date()
    
    report = generate_sales_report(start_date, end_date)
    
    return render_template('reports.html', 
                         report=report, 
                         format_currency=format_currency,
                         start_date=start_date.strftime('%Y-%m-%d'),
                         end_date=end_date.strftime('%Y-%m-%d'))

@app.route('/config')
def config():
    if 'user' not in session or session['user']['role'] != 'admin':
        flash('Acesso não autorizado')
        return redirect(url_for('dashboard'))
    
    from database import db
    config_data = db.read("config")
    return render_template('config.html', config=config_data)

@app.route('/save_config', methods=['POST'])
def save_config():
    if 'user' not in session or session['user']['role'] != 'admin':
        flash('Acesso não autorizado')
        return redirect(url_for('dashboard'))
    
    from database import db
    config_data = {
        "company_name": request.form['company_name'],
        "address": request.form['address'],
        "phone": request.form['phone'],
        "tax_rate": float(request.form['tax_rate'].replace(',', '.'))
    }
    
    db.write("config", [config_data])
    flash('Configurações salvas com sucesso')
    return redirect(url_for('config'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)