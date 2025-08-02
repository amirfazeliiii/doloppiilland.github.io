
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///store.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)

# مدل‌ها
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(50))

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    description = db.Column(db.String(200))
    price = db.Column(db.Integer)
    emoji = db.Column(db.String(10))
    image = db.Column(db.String(200))

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    total_price = db.Column(db.Integer)
    status = db.Column(db.String(20), default='در حال بررسی')

# APIها
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'success': False})
    user = User(username=data['username'], password=data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data['username'], password=data['password']).first()
    return jsonify({'success': bool(user)})

@app.route('/api/products')
def get_products():
    products = Product.query.all()
    return jsonify([
        {
            'id': p.id,
            'name': p.name,
            'description': p.description,
            'price': p.price,
            'emoji': p.emoji,
            'image': p.image
        } for p in products
    ])

@app.route('/api/add_product', methods=['POST'])
def add_product():
    name = request.form['name']
    description = request.form['description']
    price = int(request.form['price'])
    emoji = request.form.get('emoji', '🛍️')
    image = None

    if 'image' in request.files:
        file = request.files['image']
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        image = f'/static/uploads/{filename}'

    new_product = Product(name=name, description=description, price=price, emoji=emoji, image=image)
    db.session.add(new_product)
    db.session.commit()
    return jsonify({'success': True, 'message': 'محصول با موفقیت اضافه شد!'})

@app.route('/api/order', methods=['POST'])
def place_order():
    data = request.json
    order = Order(
        customer_name=data['customer'],
        phone=data['phone'],
        total_price=data['total']
    )
    db.session.add(order)
    db.session.commit()
    return jsonify({'success': True, 'order_id': order.id})

@app.route('/api/orders')
def get_orders():
    orders = Order.query.all()
    return jsonify([
        {
            'id': o.id,
            'customer_name': o.customer_name,
            'phone': o.phone,
            'total_price': o.total_price,
            'status': o.status
        } for o in orders
    ])

@app.route('/api/users')
def get_users():
    users = User.query.all()
    return jsonify([
        {'id': u.id, 'username': u.username} for u in users
    ])

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    with app.app_context():
        db.create_all()
    app.run(debug=True)
