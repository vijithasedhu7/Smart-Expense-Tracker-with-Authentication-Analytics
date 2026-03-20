from flask import Flask, render_template, request, redirect
from models import db, User, Expense
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)


@app.route('/')
def home():
    return redirect('/login')
app.config['SECRET_KEY'] = 'secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create DB
with app.app_context():
    db.create_all()

# Register
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect('/login')
    return render_template('register.html')

# Login
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()

        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect('/dashboard')

    return render_template('login.html')

# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/login')

# Add Expense
@app.route('/add', methods=['POST'])
@login_required
def add_expense():
    amount = float(request.form['amount'])
    category = request.form['category']
    date = request.form['date']

    expense = Expense(amount=amount, category=category, date=date, user_id=current_user.id)
    db.session.add(expense)
    db.session.commit()

    return redirect('/dashboard')

# Dashboard
@app.route('/dashboard')
@login_required
def dashboard():
    expenses = Expense.query.filter_by(user_id=current_user.id).all()

    categories = {}
    for e in expenses:
        categories[e.category] = categories.get(e.category, 0) + e.amount

    labels = list(categories.keys())
    data = list(categories.values())
    total = sum([e.amount for e in expenses])
    budget = 5000
    alert = total > budget

    return render_template('dashboard.html',expenses=expenses,labels=labels,data=data,total=total,alert=alert)
@app.route('/delete/<int:id>')
@login_required
def delete(id):
    expense = Expense.query.get(id)
    db.session.delete(expense)
    db.session.commit()
    return redirect('/dashboard')
@app.route('/edit/<int:id>', methods=['GET','POST'])
@login_required
def edit(id):
    expense = Expense.query.get(id)

    if request.method == 'POST':
        expense.amount = request.form['amount']
        expense.category = request.form['category']
        db.session.commit()
        return redirect('/dashboard')

    return render_template('edit.html', expense=expense)

if __name__ == '__main__':
    app.run(debug=True)