import os
from flask import Flask, render_template_string
from flask_sqlalchemy import SQLAlchemy
from flask.cli import with_appcontext
import click

app = Flask(__name__)

# DB Config von Railway
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URL", "sqlite:///local.db")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- MODELS ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(255))
    price = db.Column(db.Float, nullable=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))

# --- CLI COMMAND ---
@click.command("init-db")
@with_appcontext
def init_db_command():
    db.drop_all()
    db.create_all()
    # Beispielprodukte hinzufügen
    prod1 = Product(name="Brawl Stars Boost", description="Wir boosten deinen Account!", price=19.99)
    prod2 = Product(name="Coaching Session", description="1h Pro Coaching", price=29.99)
    db.session.add_all([prod1, prod2])
    db.session.commit()
    click.echo("✅ Datenbank initialisiert und Beispielprodukte hinzugefügt.")

app.cli.add_command(init_db_command)

# --- ROUTES ---
@app.route("/")
def home():
    products = Product.query.all()
    return render_template_string('''
    <h1>Brawl Stars Shop 🚀</h1>
    <ul>
    {% for p in products %}
      <li><b>{{ p.name }}</b>: {{ p.description }} - {{ p.price }} €</li>
    {% endfor %}
    </ul>
    ''', products=products)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
