from flask import Flask, request, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

# =====================================================
# APP SETUP
# =====================================================

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# =====================================================
# DATABASE MODELS
# =====================================================

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    items_json = db.Column(db.Text, nullable=False)
    notes = db.Column(db.Text)

    def __repr__(self):
        return f"Order('{self.id}', '{self.full_name}')"


class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    time = db.Column(db.String(20), nullable=False)
    guests = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f"Reservation('{self.id}', '{self.full_name}')"


with app.app_context():
    db.create_all()

# =====================================================
# PAGE ROUTES (GET)
# =====================================================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/admin-dashboard')
def admin_dashboard():
    orders = Order.query.all()
    reservations = Reservation.query.all()
    return render_template(
        'admin_dashboard.html',
        orders=orders,
        reservations=reservations
    )


# ===== MENU PAGES (RESTORED & REQUIRED) =====

@app.route('/hot-coffee')
def hot_coffee():
    return render_template('hot-coffee.html')


@app.route('/brew-coffee')
def brew_coffee():
    return render_template('brew-coffee.html')


@app.route('/cold-coffee')
def cold_coffee():
    return render_template('cold-coffee.html')


@app.route('/iced-coffee')
def iced_coffee():
    return render_template('iced-coffee.html')


@app.route('/pastries')
def pastries():
    return render_template('pastries.html')

# =====================================================
# CONFIRMATION PAGES (GET)
# =====================================================

# 🔹 ORDER CONFIRMATION
@app.route('/confirmation/<int:order_id>')
def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('confirmation.html', order=order)


# 🔹 RESERVATION CONFIRMATION
@app.route('/confirmation-reservations/<int:reservation_id>')
def reservation_confirmation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    return render_template(
        'confirmation-reservations.html',
        reservation=reservation
    )

# =====================================================
# FORM HANDLERS (POST)
# =====================================================

# 🔹 PLACE ORDER
@app.route('/place-order', methods=['POST'])
def place_order():
    items_list = request.form.getlist('items[]')
    items_saved = ", ".join(items_list)

    new_order = Order(
        full_name=request.form.get('name'),
        phone=request.form.get('phone'),
        address=request.form.get('address'),
        items_json=items_saved,
        notes=request.form.get('notes')
    )

    db.session.add(new_order)
    db.session.commit()

    return redirect(
        url_for('order_confirmation', order_id=new_order.id)
    )


# 🔹 BOOK TABLE
@app.route('/book-table', methods=['POST'])
def book_table():
    new_reservation = Reservation(
        full_name=request.form.get('book-name'),
        phone=request.form.get('book-phone'),
        date=request.form.get('book-date'),
        time=request.form.get('book-time'),
        guests=request.form.get('book-guests')
    )

    db.session.add(new_reservation)
    db.session.commit()

    return redirect(
        url_for(
            'reservation_confirmation',
            reservation_id=new_reservation.id
        )
    )

@app.route('/delete-order/<int:order_id>', methods=['POST'])
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/delete-reservation/<int:reservation_id>', methods=['POST'])
def delete_reservation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    db.session.delete(reservation)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

# =====================================================
# RUN SERVER
# =====================================================

if __name__ == '__main__':
    app.run(debug=True)
