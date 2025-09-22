from datetime import datetime
import hashlib
from database import db

class User:
    def __init__(self, username, password, role="vendedor", id=None):
        self.id = id
        self.username = username
        self.password = self.hash_password(password)
        self.role = role
    
    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def save(self):
        user_data = {
            "id": self.id,
            "username": self.username,
            "password": self.password,
            "role": self.role
        }
        if self.id:
            db.update("users", self.id, user_data)
        else:
            db.insert("users", user_data)
    
    @staticmethod
    def get_by_username(username):
        user_data = db.find_one("users", username=username)
        if user_data:
            user = User(
                username=user_data["username"],
                password=user_data["password"],
                role=user_data["role"],
                id=user_data["id"]
            )
            return user
        return None
    
    @staticmethod
    def authenticate(username, password):
        user = User.get_by_username(username)
        if user and user.password == User.hash_password(password):
            return user
        return None

class Product:
    def __init__(self, name, description, price, stock, category, id=None):
        self.id = id
        self.name = name
        self.description = description
        self.price = float(price)
        self.stock = int(stock)
        self.category = category
    
    def save(self):
        product_data = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "stock": self.stock,
            "category": self.category
        }
        if self.id:
            db.update("products", self.id, product_data)
        else:
            db.insert("products", product_data)
    
    @staticmethod
    def get_all():
        products_data = db.read("products")
        return [Product(
            id=p["id"],
            name=p["name"],
            description=p["description"],
            price=p["price"],
            stock=p["stock"],
            category=p["category"]
        ) for p in products_data]
    
    @staticmethod
    def get_by_id(product_id):
        product_data = db.find_one("products", id=product_id)
        if product_data:
            return Product(
                id=product_data["id"],
                name=product_data["name"],
                description=product_data["description"],
                price=product_data["price"],
                stock=product_data["stock"],
                category=product_data["category"]
            )
        return None

class Sale:
    def __init__(self, items, total, payment_method, seller, id=None, date=None):
        self.id = id
        self.items = items  # List of dicts: {product_id, quantity, price}
        self.total = float(total)
        self.payment_method = payment_method
        self.seller = seller
        self.date = date or datetime.now().isoformat()
    
    def save(self):
        sale_data = {
            "id": self.id,
            "items": self.items,
            "total": self.total,
            "payment_method": self.payment_method,
            "seller": self.seller,
            "date": self.date
        }
        if self.id:
            db.update("sales", self.id, sale_data)
        else:
            db.insert("sales", sale_data)
        
        # Update product stock
        for item in self.items:
            product = Product.get_by_id(item["product_id"])
            if product:
                product.stock -= item["quantity"]
                product.save()
    
    @staticmethod
    def get_all():
        sales_data = db.read("sales")
        return [Sale(
            id=s["id"],
            items=s["items"],
            total=s["total"],
            payment_method=s["payment_method"],
            seller=s["seller"],
            date=s["date"]
        ) for s in sales_data]
    
    @staticmethod
    def get_by_date_range(start_date, end_date):
        sales = Sale.get_all()
        filtered_sales = []
        for sale in sales:
            sale_date = datetime.fromisoformat(sale.date).date()
            if start_date <= sale_date <= end_date:
                filtered_sales.append(sale)
        return filtered_sales