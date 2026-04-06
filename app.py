from flask import Flask, render_template, request, redirect, session,flash, url_for
import sqlite3
import os
app = Flask(__name__)


app.secret_key = "secret123"
UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

cart = []

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# create tables
def create_tables():
    conn = sqlite3.connect("database.db")
    #  use table
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
    )
    """)
    # product adding table

    conn.execute("""
    CREATE TABLE IF NOT EXISTS products(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    price INTEGER,
    discount INTEGER,
    image TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()

@app.route("/")
def home():
    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()
    return render_template("index.html", products=products)

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        db.execute(
        "INSERT INTO users (username,password) VALUES (?,?)",
        (username,password)
        )
        db.commit()

        return redirect("/login")

    return render_template("register.html")

@app.route("/logout")
def logout():

    session.pop("user", None)   # session se user remove

    return redirect("/")        # home page par redirect




@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        user = db.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username,password)
        ).fetchone()

        if user:
            session["user"] = username
            flash("Login Successful!", "success")
            return redirect("/")
        else:
            flash("Invalid username or password", "danger")

    return render_template("login.html")


@app.route("/add_cart/<int:id>")
def add_cart(id):

    if "user" not in session:
        return redirect("/login")

    db = get_db()

    product = db.execute(
    "SELECT * FROM products WHERE id=?",
    (id,)
       ).fetchone()  #product fetcha ho raha hai 

    cart.append(product)     #ye kart me add kata hai 

    return redirect("/cart")  

@app.route("/cart")
def show_cart():
    return render_template("cart.html", cart=cart)


@app.route("/buy/<int:id>")
def buy(id):

    if "user" not in session:
        return redirect("/login")

    db = get_db()

    product = db.execute(
    "SELECT * FROM products WHERE id=?",
    (id,)
    ).fetchone()

    return render_template("payment.html", product=product)



# @app.route("/admin")
# def admin():

#     db = get_db()

#     products = db.execute("SELECT * FROM products").fetchall()

#     return render_template("admin.html", products=products)


@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Hardcoded admin (you can use DB later)
        if username == "admin" and password == "admin123":
            session["admin"] = True
            flash("Admin Login Successful", "success")
            return redirect(url_for("admin_admin"))
        else:
            flash("Invalid Admin Credentials", "error")

    return render_template("admin_login.html")


@app.route("/admin1")
def admin_admin():
    if "admin" not in session:
        return redirect(url_for("admin_login"))   # ✅ FIX

    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()

    return render_template("admin.html", products=products)  # ✅ admin page



@app.route("/add_product", methods=["GET","POST"])
def add_product():

    if request.method == "POST":

        name = request.form["name"]
        price = request.form["price"]
        discount = request.form["discount"]

        image = request.files["image"]
        

        filename = image.filename
        image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        db = get_db()

        db.execute(
            "INSERT INTO products(name,price,discount,image) VALUES(?,?,?,?)",
            (name,price,discount,filename)
        )

        db.commit()

        return redirect("/admin")

    return render_template("add_product.html")


@app.route("/edit_product/<int:id>", methods=["GET","POST"])
def edit_product(id):

    db = get_db()

    product = db.execute(
        "SELECT * FROM products WHERE id=?",
        (id,)
    ).fetchone()

    if request.method == "POST":

        name = request.form["name"]
        price = request.form["price"]
        discount = request.form["discount"]

        db.execute(
        "UPDATE products SET name=?,price=?,discount=? WHERE id=?",
        (name,price,discount,id)
        )

        db.commit()

        return redirect("/admin")

    return render_template("edit_product.html",product=product)


@app.route("/delete_product/<int:id>")
def delete_product(id):

    db = get_db()

    db.execute(
    "DELETE FROM products WHERE id=?",
    (id,)
    )

    db.commit()

    return redirect("/admin")

if __name__ == "__main__":
    app.run(debug=True)



