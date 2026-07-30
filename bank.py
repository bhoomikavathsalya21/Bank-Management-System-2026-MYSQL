import mysql.connector
import random
import string


class Bank:

    # =========================================================
    # MYSQL CONNECTION
    # =========================================================
    def __init__(self):

        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Bhoomi@2007",
            database="bankdb"
        )

        # FIXED unread result error
        self.cursor = self.conn.cursor(
            dictionary=True,
            buffered=True
        )

        print("✅ MySQL Connected Successfully")

    # =========================================================
    # ACCOUNT NUMBER GENERATOR
    # =========================================================
    def __accountgenerate(self):

        while True:

            account_no = "".join(
                random.choices(string.ascii_uppercase, k=2) +
                random.choices(string.digits, k=6)
            )

            self.cursor.execute(
                """
                SELECT account_no
                FROM accounts
                WHERE account_no=%s
                """,
                (account_no,)
            )

            if not self.cursor.fetchone():

                return account_no

    # =========================================================
    # FIND USER
    # =========================================================
    def __find_user(self, acc, pin):

        try:

            pin = int(pin)

        except:

            return None

        self.cursor.execute(
            """
            SELECT *
            FROM accounts
            WHERE account_no=%s AND pin=%s
            """,
            (acc, pin)
        )

        return self.cursor.fetchone()

    # =========================================================
    # CREATE ACCOUNT
    # =========================================================
    def create_account(
        self,
        name,
        age,
        email,
        pin,
        phone,
        upi=None,
        qr=None,
        wallet=None
    ):

        try:

            age = int(age)
            pin = int(pin)

        except:

            return {
                "status": "error",
                "message": "Invalid Age or PIN"
            }

        # EMAIL CHECK
        self.cursor.execute(
            """
            SELECT *
            FROM accounts
            WHERE email=%s
            """,
            (email,)
        )

        if self.cursor.fetchone():

            return {
                "status": "error",
                "message": "Email already exists"
            }

        # PHONE CHECK
        self.cursor.execute(
            """
            SELECT *
            FROM accounts
            WHERE phone=%s
            """,
            (phone,)
        )

        if self.cursor.fetchone():

            return {
                "status": "error",
                "message": "Phone number already exists"
            }

        # ACCOUNT NUMBER
        account_no = self.__accountgenerate()

        # AUTO GENERATED IDs
        upi = f"{name.lower().replace(' ', '')}@upi{random.randint(1000,9999)}"

        qr = f"QR{random.randint(100000,999999)}"

        wallet = f"WAL{random.randint(100000,999999)}"

        # INSERT ACCOUNT
        self.cursor.execute(
            """
            INSERT INTO accounts
            (
                name,
                age,
                email,
                pin,
                phone,
                upi,
                qr,
                wallet,
                account_no,
                balance
            )

            VALUES
            (
                %s,%s,%s,%s,%s,%s,%s,%s,%s,%s
            )
            """,
            (
                name,
                age,
                email,
                pin,
                phone,
                upi,
                qr,
                wallet,
                account_no,
                0
            )
        )

        self.conn.commit()

        return {

            "status": "success",

            "message": "✅ Account Created Successfully",

            "account": {

                "name": name,
                "age": age,
                "email": email,
                "phone": phone,

                "upi": upi,
                "qr": qr,
                "wallet": wallet,

                "account_no": account_no,

                "balance": 0
            }
        }

    # =========================================================
    # DEPOSIT
    # =========================================================
    def deposit(self, acc, pin, amount):

        user = self.__find_user(acc, pin)

        if not user:

            return {
                "status": "error",
                "message": "User not found"
            }

        try:

            amount = int(amount)

        except:

            return {
                "status": "error",
                "message": "Invalid amount"
            }

        if amount <= 0:

            return {
                "status": "error",
                "message": "Amount must be greater than 0"
            }

        new_balance = user["balance"] + amount

        self.cursor.execute(
            """
            UPDATE accounts
            SET balance=%s
            WHERE account_no=%s
            """,
            (new_balance, acc)
        )

        self.conn.commit()

        return {

            "status": "success",

            "message":
            f"✅ Deposit Successful | New Balance = ₹{new_balance}"
        }

    # =========================================================
    # WITHDRAW
    # =========================================================
    def withdraw(self, acc, pin, amount):

        user = self.__find_user(acc, pin)

        if not user:

            return {
                "status": "error",
                "message": "User not found"
            }

        try:

            amount = int(amount)

        except:

            return {
                "status": "error",
                "message": "Invalid amount"
            }

        if amount <= 0:

            return {
                "status": "error",
                "message": "Amount must be greater than 0"
            }

        if user["balance"] < amount:

            return {
                "status": "error",
                "message": "Insufficient balance"
            }

        new_balance = user["balance"] - amount

        self.cursor.execute(
            """
            UPDATE accounts
            SET balance=%s
            WHERE account_no=%s
            """,
            (new_balance, acc)
        )

        self.conn.commit()

        return {

            "status": "success",

            "message":
            f"✅ Withdraw Successful | Remaining Balance = ₹{new_balance}"
        }

    # =========================================================
    # UPDATE ACCOUNT
    # =========================================================
    def update_account(
        self,
        acc,
        pin,
        name=None,
        email=None,
        new_pin=None,
        phone=None
    ):

        user = self.__find_user(acc, pin)

        if not user:

            return {
                "status": "error",
                "message": "User not found"
            }

        updated_name = name if name else user["name"]

        updated_email = email if email else user["email"]

        updated_phone = phone if phone else user["phone"]

        updated_pin = new_pin if new_pin else user["pin"]

        # EMAIL CHECK
        if email:

            self.cursor.execute(
                """
                SELECT *
                FROM accounts
                WHERE email=%s AND account_no!=%s
                """,
                (email, acc)
            )

            if self.cursor.fetchone():

                return {
                    "status": "error",
                    "message": "Email already exists"
                }

        # PHONE CHECK
        if phone:

            self.cursor.execute(
                """
                SELECT *
                FROM accounts
                WHERE phone=%s AND account_no!=%s
                """,
                (phone, acc)
            )

            if self.cursor.fetchone():

                return {
                    "status": "error",
                    "message": "Phone number already exists"
                }

        # UPDATE QUERY
        self.cursor.execute(
            """
            UPDATE accounts
            SET
                name=%s,
                email=%s,
                pin=%s,
                phone=%s
            WHERE account_no=%s
            """,
            (
                updated_name,
                updated_email,
                updated_pin,
                updated_phone,
                acc
            )
        )

        self.conn.commit()

        return {

            "status": "success",

            "message":
            "✅ Account Updated Successfully"
        }

    # =========================================================
    # DELETE ACCOUNT
    # =========================================================
    def delete(self, acc, pin):

        user = self.__find_user(acc, pin)

        if not user:

            return {
                "status": "error",
                "message": "User not found"
            }

        self.cursor.execute(
            """
            DELETE FROM accounts
            WHERE account_no=%s
            """,
            (acc,)
        )

        self.conn.commit()

        return {

            "status": "success",

            "message":
            "✅ Account Deleted Successfully"
        }

    # =========================================================
    # ACCOUNT DETAILS
    # =========================================================
    def get_details(self, acc, pin):

        user = self.__find_user(acc, pin)

        if not user:

            return {
                "status": "error",
                "message": "User not found"
            }

        return {

            "status": "success",

            "account": user
        }

    # =========================================================
    # PROCESS TRANSFER
    # =========================================================
    def __process_transfer(self, sender, receiver, amount):

        sender_balance = sender["balance"] - amount

        receiver_balance = receiver["balance"] + amount

        # UPDATE SENDER
        self.cursor.execute(
            """
            UPDATE accounts
            SET balance=%s
            WHERE account_no=%s
            """,
            (
                sender_balance,
                sender["account_no"]
            )
        )

        # UPDATE RECEIVER
        self.cursor.execute(
            """
            UPDATE accounts
            SET balance=%s
            WHERE account_no=%s
            """,
            (
                receiver_balance,
                receiver["account_no"]
            )
        )

        self.conn.commit()

        return {

            "status": "success",

            "message":
            f"✅ Transfer Successful | Sent ₹{amount}"
        }

    # =========================================================
    # COMMON TRANSFER VALIDATION
    # =========================================================
    def __transfer_validation(
        self,
        sender,
        receiver,
        amount,
        receiver_error
    ):

        if not sender:

            return {
                "status": "error",
                "message": "Sender not found"
            }

        if not receiver:

            return {
                "status": "error",
                "message": receiver_error
            }

        try:

            amount = int(amount)

        except:

            return {
                "status": "error",
                "message": "Invalid amount"
            }

        if amount <= 0:

            return {
                "status": "error",
                "message": "Amount must be greater than 0"
            }

        if sender["balance"] < amount:

            return {
                "status": "error",
                "message": "Insufficient balance"
            }

        return self.__process_transfer(
            sender,
            receiver,
            amount
        )

    # =========================================================
    # ACCOUNT TRANSFER
    # =========================================================
    def transfer(self, sender_acc, pin, receiver_acc, amount):

        sender = self.__find_user(sender_acc, pin)

        self.cursor.execute(
            """
            SELECT *
            FROM accounts
            WHERE account_no=%s
            """,
            (receiver_acc,)
        )

        receiver = self.cursor.fetchone()

        return self.__transfer_validation(
            sender,
            receiver,
            amount,
            "Receiver not found"
        )

    # =========================================================
    # PHONE TRANSFER
    # =========================================================
    def transfer_phone(self, sender_acc, pin, phone, amount):

        sender = self.__find_user(sender_acc, pin)

        self.cursor.execute(
            """
            SELECT *
            FROM accounts
            WHERE phone=%s
            """,
            (phone,)
        )

        receiver = self.cursor.fetchone()

        return self.__transfer_validation(
            sender,
            receiver,
            amount,
            "Phone number not found"
        )

    # =========================================================
    # UPI TRANSFER
    # =========================================================
    def transfer_upi(self, sender_acc, pin, upi, amount):

        sender = self.__find_user(sender_acc, pin)

        self.cursor.execute(
            """
            SELECT *
            FROM accounts
            WHERE upi=%s
            """,
            (upi,)
        )

        receiver = self.cursor.fetchone()

        return self.__transfer_validation(
            sender,
            receiver,
            amount,
            "UPI not found"
        )

    # =========================================================
    # QR TRANSFER
    # =========================================================
    def transfer_qr(self, sender_acc, pin, qr, amount):

        sender = self.__find_user(sender_acc, pin)

        self.cursor.execute(
            """
            SELECT *
            FROM accounts
            WHERE qr=%s
            """,
            (qr,)
        )

        receiver = self.cursor.fetchone()

        return self.__transfer_validation(
            sender,
            receiver,
            amount,
            "QR not found"
        )

    # =========================================================
    # WALLET TRANSFER
    # =========================================================
    def transfer_wallet(self, sender_acc, pin, wallet, amount):

        sender = self.__find_user(sender_acc, pin)

        self.cursor.execute(
            """
            SELECT *
            FROM accounts
            WHERE wallet=%s
            """,
            (wallet,)
        )

        receiver = self.cursor.fetchone()

        return self.__transfer_validation(
            sender,
            receiver,
            amount,
            "Wallet not found"
        )