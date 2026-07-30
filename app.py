from flask import Flask, render_template, request, session, redirect, url_for
from bank import Bank
import re

# =========================================================
# FLASK APP
# =========================================================
app = Flask(__name__)
app.secret_key = "BANK_SECRET_2026"

bank = Bank()

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Bank@123"

# =========================================================
# PASSWORD VALIDATION
# =========================================================
def is_valid_password(password):

    if len(password) < 8:
        return "Password must be at least 8 characters"

    if not re.search(r"[A-Z]", password):
        return "Must include at least 1 uppercase letter"

    if not re.search(r"[0-9]", password):
        return "Must include at least 1 number"

    if not re.search(r"[!@#$%^&*()_+=\-{}\[\]:;\"'<>,.?/]", password):
        return "Must include at least 1 special character"

    return None


# =========================================================
# LOGIN
# =========================================================
@app.route('/', methods=['GET', 'POST'])
def login():
    msg = None

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            msg = "All fields are required!"

        else:
            error = is_valid_password(password)

            if error:
                msg = error

            elif username != ADMIN_USERNAME:
                msg = "Invalid Username!"

            elif password != ADMIN_PASSWORD:
                msg = "Incorrect Password!"

            else:
                session['admin'] = True
                session['username'] = username
                return redirect(url_for('home'))

    return render_template('login.html', msg=msg)


# =========================================================
# LOGOUT
# =========================================================
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# =========================================================
# HOME
# =========================================================
@app.route('/home')
def home():
    if not session.get('admin'):
        return redirect(url_for('login'))

    return render_template('index.html', username=session.get('username'))


# =========================================================
# BANK FUNCTIONS (UNCHANGED)
# =========================================================
@app.route('/create', methods=['GET', 'POST'])
def create():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None
    account = None

    if request.method == 'POST':
        result = bank.create_account(
            request.form.get('name'),
            request.form.get('age'),
            request.form.get('email'),
            request.form.get('pin'),
            request.form.get('phone')
        )

        msg = result["message"]

        if result["status"] == "success":
            account = result["account"]

    return render_template('create.html', msg=msg, account=account)


@app.route('/details', methods=['GET', 'POST'])
def details():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None
    account = None

    if request.method == 'POST':
        result = bank.get_details(
            request.form.get('acc'),
            request.form.get('pin')
        )

        if result["status"] == "success":
            account = result["account"]
        else:
            msg = result["message"]

    return render_template('details.html', msg=msg, account=account)


@app.route('/deposit', methods=['GET', 'POST'])
def deposit():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.deposit(
            request.form.get('acc'),
            request.form.get('pin'),
            request.form.get('amount')
        )
        msg = result["message"]

    return render_template('deposit.html', msg=msg)


@app.route('/withdraw', methods=['GET', 'POST'])
def withdraw():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.withdraw(
            request.form.get('acc'),
            request.form.get('pin'),
            request.form.get('amount')
        )
        msg = result["message"]

    return render_template('withdraw.html', msg=msg)


@app.route('/update', methods=['GET', 'POST'])
def update():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.update_account(
            request.form.get('acc'),
            request.form.get('pin'),
            request.form.get('name'),
            request.form.get('email'),
            request.form.get('new_pin'),
            request.form.get('phone')
        )
        msg = result["message"]

    return render_template('update.html', msg=msg)


@app.route('/delete', methods=['GET', 'POST'])
def delete():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.delete(
            request.form.get('acc'),
            request.form.get('pin')
        )
        msg = result["message"]

    return render_template('delete.html', msg=msg)


# =========================================================
# TRANSFER (UNCHANGED)
# =========================================================
@app.route('/transfer')
def transfer():
    if not session.get('admin'):
        return redirect(url_for('login'))

    return render_template('transfer/transfer.html')


@app.route('/transfer/account', methods=['GET', 'POST'])
def transfer_account():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.transfer(
            request.form.get('sender'),
            request.form.get('pin'),
            request.form.get('receiver'),
            request.form.get('amount')
        )
        msg = result["message"]

    return render_template('transfer/transfer_account.html', msg=msg)


@app.route('/transfer/phone', methods=['GET', 'POST'])
def transfer_phone():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.transfer_phone(
            request.form.get('sender'),
            request.form.get('pin'),
            request.form.get('phone'),
            request.form.get('amount')
        )
        msg = result["message"]

    return render_template('transfer/transfer_phone.html', msg=msg)


@app.route('/transfer/upi', methods=['GET', 'POST'])
def transfer_upi():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.transfer_upi(
            request.form.get('sender'),
            request.form.get('pin'),
            request.form.get('upi'),
            request.form.get('amount')
        )
        msg = result["message"]

    return render_template('transfer/transfer_upi.html', msg=msg)


@app.route('/transfer/qr', methods=['GET', 'POST'])
def transfer_qr():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.transfer_qr(
            request.form.get('sender'),
            request.form.get('pin'),
            request.form.get('qr'),
            request.form.get('amount')
        )
        msg = result["message"]

    return render_template('transfer/transfer_qr.html', msg=msg)


@app.route('/transfer/wallet', methods=['GET', 'POST'])
def transfer_wallet():
    if not session.get('admin'):
        return redirect(url_for('login'))

    msg = None

    if request.method == 'POST':
        result = bank.transfer_wallet(
            request.form.get('sender'),
            request.form.get('pin'),
            request.form.get('wallet'),
            request.form.get('amount')
        )
        msg = result["message"]

    return render_template('transfer/transfer_wallet.html', msg=msg)


# =========================================================
# LOAN PAGES
# =========================================================
@app.route('/loan')
def loan():
    if not session.get('admin'):
        return redirect(url_for('login'))

    return render_template('loan.html')


@app.route('/loan/education')
def education_loan():
    return render_template('loan/education.html')


# =========================================================
# 🔥 NEW: EDUCATION LOAN SUBMIT ROUTE
# =========================================================
@app.route('/loan/education/submit', methods=['POST'])
def education_loan_submit():

    data = request.form.to_dict()

    print("\n===== EDUCATION LOAN APPLICATION =====")
    for k, v in data.items():
        print(f"{k}: {v}")
    print("======================================\n")

    return render_template('loan/successedu.html')


@app.route('/loan/home')
def home_loan():
    return render_template('loan/home.html')


@app.route('/loan/agriculture')
def agriculture_loan():
    return render_template('loan/agriculture.html')


@app.route('/loan/vehicle')
def vehicle_loan():
    return render_template('loan/vehicle.html')


@app.route('/loan/business')
def business_loan():
    return render_template('loan/business.html')


# =========================================================
# RUN
# =========================================================
if __name__ == "__main__":
    app.run(debug=True)