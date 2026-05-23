from flask import Flask, render_template, redirect
from flask import url_for, request, flash, session
from flask_login import LoginManager, login_user
from flask_login import logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Product, Order

# ── App Setup ──────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY']        = 'mysecretkey123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ── Home Page ──────────────────────────────
@app.route('/')
def index():
    products = Product.query.all()
    return render_template('index.html', products=products)

# ── Register ───────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        hashed = generate_password_hash(request.form['password'])
        user = User(
            username = request.form['username'],
            email    = request.form['email'],
            password = hashed
        )
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

# ── Login ──────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('index'))
        flash('Wrong email or password.', 'danger')
    return render_template('login.html')

# ── Logout ─────────────────────────────────
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# ── Add to Cart ────────────────────────────
@app.route('/add-to-cart/<int:product_id>')
@login_required
def add_to_cart(product_id):
    if 'cart' not in session:
        session['cart'] = []
    cart = session['cart']
    if product_id not in cart:
        cart.append(product_id)
    session['cart'] = cart
    flash('Added to cart!', 'success')
    return redirect(url_for('index'))

# ── View Cart ──────────────────────────────
@app.route('/cart')
@login_required
def cart():
    cart_ids = session.get('cart', [])
    items = Product.query.filter(Product.id.in_(cart_ids)).all()
    total = sum(p.price for p in items)
    return render_template('cart.html', items=items, total=total)

# ── Checkout ───────────────────────────────
@app.route('/checkout')
@login_required
def checkout():
    cart_ids = session.get('cart', [])
    for pid in cart_ids:
        order = Order(user_id=current_user.id, product_id=pid)
        db.session.add(order)
    db.session.commit()
    session['cart'] = []  # clear cart
    flash('Order placed successfully! 🎉', 'success')
    return redirect(url_for('my_orders'))

# ── My Orders ──────────────────────────────
@app.route('/orders')
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=current_user.id).all()
    return render_template('orders.html', orders=orders)

# ── Add Product (Admin) ────────────────────
@app.route('/add-product', methods=['GET', 'POST'])
@login_required
def add_product():
    if request.method == 'POST':
        p = Product(
            name        = request.form['name'],
            price       = float(request.form['price']),
            description = request.form['description'],
            image_url   = request.form['image_url'],
            stock       = int(request.form.get('stock', 10))
        )
        db.session.add(p)
        db.session.commit()
        flash('Product added!', 'success')
        return redirect(url_for('index'))
    return render_template('add_product.html')

# ── Start App ──────────────────────────────
if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # creates shop.db automatically
        print("✓ Database ready!")
    app.run(debug=True)