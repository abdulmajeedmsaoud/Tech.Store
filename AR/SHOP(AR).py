import os
import re
from abc import ABC, abstractmethod
from datetime import datetime

# =========================
# Utilities (Regular Functions)
# =========================

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\033[94m\nاضغط Enter للاستمرار...\033[0m")

def format_currency(amount):
    return f"${amount:,.2f}"

def print_header(title):
    print("\033[92m" + "="*80 + "\033[0m")
    print(f"\033[1m{title:^80}\033[0m")
    print("\033[92m" + "="*80 + "\033[0m")

def input_int(prompt, default=None, min_val=None):
    while True:
        val = input(prompt).strip()
        if val == "":
            if default is not None:
                return default
            print("\033[91m❌ لا يمكن أن يكون الحقل فارغًا!\033[0m")
            continue
        try:
            val_int = int(val)
            if min_val is not None and val_int < min_val:
                print(f"\033[91m❌ يجب أن يكون الرقم >= {min_val}\033[0m")
                continue
            return val_int
        except ValueError:
            print("\033[91m❌ الرجاء إدخال رقم صحيح!\033[0m")

def input_float(prompt, default=None, min_val=None):
    while True:
        val = input(prompt).strip()
        if val == "":
            if default is not None:
                return default
            print("\033[91m❌ لا يمكن أن يكون الحقل فارغًا!\033[0m")
            continue
        try:
            val_float = float(val)
            if min_val is not None and val_float < min_val:
                print(f"\033[91m❌ يجب أن يكون الرقم >= {min_val}\033[0m")
                continue
            return val_float
        except ValueError:
            print("\033[91m❌ الرجاء إدخال رقم صالح!\033[0m")

# =========================
# Abstract Class
# =========================

class Person(ABC):
    @abstractmethod
    def get_info(self):
        pass

# =========================
# Classes
# =========================

class User(Person):
    _id_counter = 0
    _free_ids = []
    all_emails = set()

    def __init__(self, username, email, phone, role="user", balance=0.0):    
        if User._free_ids:    
            self.__id = User._free_ids.pop(0)    
        else:    
            User._id_counter += 1    
            self.__id = User._id_counter    
        self.__username = username    
        self.__email = email    
        self.__phone = phone    
        self.__role = role    
        self.__balance = balance    
        self.__active = (role=="admin")    
        self.__password = ""    
        User.all_emails.add(email)    

    # Encapsulation    
    @property    
    def id(self): return self.__id    
    @property    
    def username(self): return self.__username    
    @property    
    def email(self): return self.__email    
    @property    
    def role(self): return self.__role    
    @property    
    def balance(self): return self.__balance    
    @balance.setter    
    def balance(self, value):    
        if value >= 0: self.__balance = value    
    @property    
    def active(self): return self.__active    
    @active.setter    
    def active(self, val): self.__active = bool(val)    
    @property    
    def password(self): return self.__password    
    @password.setter    
    def password(self, val): self.__password = val    

    # Abstract method implementation    
    def get_info(self):    
        status = "\033[92mنشط\033[0m" if self.__active else "\033[93mبانتظار التفعيل\033[0m"    
        return f"معرف:{self.__id:^3} | اسم المستخدم:{self.__username:^12} | الدور:{self.__role:^6} | الرصيد:{format_currency(self.__balance):>12} | الحالة:{status}"    

    @classmethod    
    def get_total_users(cls):    
        return cls._id_counter    

    @staticmethod    
    def validate_email(email):    
        return re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email) is not None    

    @staticmethod    
    def validate_phone(phone):    
        return re.match(r"^(70|71|72|77|78)\d{7}$", phone) is not None    

    @classmethod    
    def delete_user(cls, user_list, user_id):    
        user = next((u for u in user_list if u.id == user_id), None)    
        if user:    
            user_list.remove(user)    
            cls._free_ids.append(user_id)

class Admin(User):
    def __init__(self, username, email, phone, balance=0.0):
        super().__init__(username, email, phone, "admin", balance)

    def get_info(self):    
        return f"[مسؤول] {super().get_info()}"

class Customer(User):
    def __init__(self, username, email, phone, balance=0.0):
        super().__init__(username, email, phone, "user", balance)
        self.cart = Cart()

    def get_info(self):    
        return f"[عميل] {super().get_info()}"

class Product:
    _id_counter = 1000
    _free_ids = []

    def __init__(self, type_, brand, model, price, quantity):    
        if Product._free_ids:    
            self.id = Product._free_ids.pop(0)    
        else:    
            Product._id_counter += 1    
            self.id = Product._id_counter    
        self.type = type_    
        self.brand = brand    
        self.model = model    
        self.price = price    
        self.quantity = quantity    

    def info(self):    
        symbol = {"Mobile":"📱","Laptop":"💻","Accessory":"🎧","Software":"💾","Electronic":"🔌"}.get(self.type,"❓")    
        return f"| {self.id:^5} | {symbol:^2} {self.type:^10} | {self.brand:^12} | {self.model:^12} | {format_currency(self.price):^12} | {self.quantity:^5} |"    

    @classmethod    
    def delete_product(cls, product_list, product_id):    
        prod = next((p for p in product_list if p.id == product_id), None)    
        if prod:    
            product_list.remove(prod)    
            cls._free_ids.append(product_id)

class Cart:
    def __init__(self):
        self.items = []

    def add_product(self, product, qty):    
        if product.quantity < qty:    
            print("\033[91m❌ الكمية غير كافية في المخزن!\033[0m")    
            return False    
        self.items.append((product, qty))    
        print(f"\033[92m✅ تم إضافة {qty} x {product.brand} {product.model} إلى السلة\033[0m")    
        return True    

    def remove_product(self, product_id):    
        for i, (p, q) in enumerate(self.items):    
            if p.id == product_id:    
                self.items.pop(i)    
                print(f"\033[93m🗑 تم إزالة {p.brand} {p.model} من السلة\033[0m")    
                return True    
        print("\033[91m❌ المنتج غير موجود في السلة!\033[0m")    
        return False    

    def show(self):    
        if not self.items:    
            print("\033[93m🛒 السلة فارغة!\033[0m")    
            return 0    
        total = 0    
        print(f"| {'المنتج':^20} | {'الكمية':^5} | {'السعر':^12} | {'المجموع':^12} |")    
        print("-"*60)    
        for p, q in self.items:    
            line_total = p.price * q    
            total += line_total    
            print(f"| {p.brand+' '+p.model:^20} | {q:^5} | {format_currency(p.price):^12} | {format_currency(line_total):^12} |")    
        print("-"*60)    
        print(f"{'إجمالي السلة:':>50} {format_currency(total):>12}")    
        return total    

    def checkout(self, user):    
        total = self.show()    
        if total == 0: return    
        if user.balance >= total:    
            user.balance -= total    
            for p, q in self.items:    
                p.quantity -= q    
            print(f"\n\033[92m💰 تم الدفع بنجاح! الرصيد الحالي: {format_currency(user.balance)}\033[0m")    
            self.items.clear()    
        else:    
            print("\033[91m❌ الرصيد غير كافي!\033[0m")

# =========================
# Additional Classes for 10 total
# =========================

class Order:
    def __init__(self, user, items):
        self.user = user
        self.items = items

class Payment:
    def __init__(self, amount):
        self.amount = amount

    def process(self):    
        pass

class BalancePayment(Payment):
    def process(self, user):
        if user.balance >= self.amount:
            user.balance -= self.amount
            return True
        return False

class Transaction:
    def __init__(self, user, amount, type_):
        self.user = user
        self.amount = amount
        self.type = type_

class StoreSystem:
    def __init__(self):
        self.users = []
        self.products = []

# =========================
# Sample Data
# =========================

users = [
    Admin("admin","admin@nuva.com","700000000",1000000),
    Customer("user","user@test.com","710000001",500)
]
users[0].password = "admin"
users[1].password = "user"

inventory = [
    Product("Mobile","SAMSUNG","S9",100,10),
    Product("Mobile","Motorola","Edge 30",549.50,5),
    Product("Laptop","Lenovo","Thinkpad P50",500,8),
    Product("Accessory","CaseCo","SlimCase",19.99,50),
    Product("Software","ProdSoft","DesignerPro",149.0,20),
    Product("Electronic","SoundMax","SM-Buds",59.99,15)
]

# =========================
# Login / Register
# =========================

def login():
    clear()
    print_header("🔑 تسجيل الدخول / إنشاء حساب")
    uname = input("اسم المستخدم: ").strip()
    if uname == "":
        print("\033[91m❌ اسم المستخدم لا يمكن أن يكون فارغًا!\033[0m")
        pause()
        return None

    existing = next((u for u in users if u.username == uname), None)    
    if existing:    
        pw = input("كلمة المرور: ").strip()    
        if pw == existing.password:    
            if not existing.active and existing.role != "admin":    
                print("\033[93m⚠️ الحساب قيد الانتظار لتفعيله من قبل المسؤول. حاول لاحقًا.\033[0m")    
                pause()    
                return None    
            print(f"\033[92m✅ مرحبًا {existing.username}!\033[0m")    
            pause()    
            return existing    
        else:    
            print("\033[91m❌ كلمة المرور خاطئة!\033[0m")    
            pause()    
            return None    
    else:    
        print("🆕 مستخدم جديد، جاري إنشاء الحساب...")    
        while True:    
            email = input("البريد الإلكتروني: ").strip()    
            if not User.validate_email(email):    
                print("\033[91m❌ تنسيق البريد الإلكتروني غير صالح!\033[0m")    
                continue    
            if any(u.email == email for u in users):    
                print("\033[91m❌ البريد الإلكتروني مستخدم مسبقًا!\033[0m")    
                continue    
            break    
        while True:    
            phone = input("رقم الهاتف (9 أرقام، يبدأ بـ 70,71,72,77,78): ").strip()    
            if not User.validate_phone(phone):    
                print("\033[91m❌ رقم الهاتف غير صالح!\033[0m")    
                continue    
            break    
        while True:    
            password = input("كلمة المرور (1-20 حرف): ").strip()    
            if password == "" or len(password) > 20:    
                print("\033[91m❌ كلمة المرور يجب أن تكون بين 1 و 20 حرفًا!\033[0m")    
                continue    
            break    
        new_user = Customer(uname, email, phone)    
        new_user.password = password    
        new_user.active = False    
        users.append(new_user)    
        print("\033[92m✅ تم إنشاء الحساب! في انتظار تفعيل المسؤول.\033[0m")    
        pause()    
        return None

# =========================
# User Menu
# =========================

def user_menu(user):
    while True:
        clear()
        print_header(f"🛍️ المتجر - {user.username} - الرصيد: {format_currency(user.balance)}")
        print("1) عرض المنتجات")
        print("2) إضافة منتج إلى السلة")
        print("3) عرض السلة / الدفع")
        print("4) تسجيل الخروج")
        choice = input("اختر خيارًا: ").strip()

        if choice == "1":    
            clear()    
            print_header("📦 قائمة المنتجات")    
            print(f"| {'المعرف':^5} | {'النوع':^12} | {'العلامة':^12} | {'الموديل':^12} | {'السعر':^12} | {'الكمية':^5} |")    
            print("-"*80)    
            for p in inventory:    
                print(p.info())    
            pause()    

        elif choice == "2":    
            pid = input_int("أدخل معرف المنتج: ")    
            prod = next((p for p in inventory if p.id == pid), None)    
            if not prod:    
                print("\033[91m❌ المنتج غير موجود!\033[0m")    
                pause()    
                continue    
            qty = input_int("الكمية: ", min_val=1)    
            user.cart.add_product(prod, qty)    
            pause()    

        elif choice == "3":    
            while True:    
                clear()    
                total = user.cart.show()    
                print("\n1) الدفع")    
                print("2) إزالة منتج من السلة")    
                print("3) العودة")    
                action = input("اختر خيارًا: ").strip()    
                if action == "1":    
                    user.cart.checkout(user)    
                    pause()    
                    break    
                elif action == "2":    
                    pid = input_int("أدخل معرف المنتج للإزالة: ")    
                    user.cart.remove_product(pid)    
                    pause()    
                elif action == "3":    
                    break    
                else:    
                    print("\033[91m❌ خيار غير صالح!\033[0m")    
                    pause()    
        elif choice == "4":    
            break    
        else:    
            print("\033[91m❌ خيار غير صالح!\033[0m")    
            pause()

# =========================
# Admin Menu
# =========================

def admin_menu(user):
    while True:
        clear()
        print_header(f"⚙️ لوحة المسؤول - {user.username}")
        print("1) عرض المستخدمين")
        print("2) تفعيل مستخدم")
        print("3) حذف مستخدم")
        print("4) إضافة رصيد لمستخدم")
        print("5) عرض المنتجات")
        print("6) إضافة منتج")
        print("7) تعديل منتج")
        print("8) حذف منتج")
        print("9) تسجيل الخروج")
        choice = input("اختر خيارًا: ").strip()

        if choice == "1":    
            clear()    
            print_header("👥 قائمة المستخدمين")    
            for u in users:    
                print(u.get_info())    
            pause()    

        elif choice == "2":    
            uid = input_int("أدخل معرف المستخدم للتفعيل: ")    
            user_to_activate = next((u for u in users if u.id == uid), None)    
            if user_to_activate:    
                if not user_to_activate.active:    
                    user_to_activate.active = True    
                    print(f"\033[92m✅ تم تفعيل المستخدم {user_to_activate.username}!\033[0m")    
                else:    
                    print("\033[93m⚠️ المستخدم مفعل مسبقًا!\033[0m")    
            else:    
                print("\033[91m❌ المستخدم غير موجود!\033[0m")    
            pause()    

        elif choice == "3":    
            uid = input_int("أدخل معرف المستخدم للحذف: ")    
            if uid == users[0].id:    
                print("\033[91m❌ لا يمكن حذف المسؤول!\033[0m")    
            else:    
                User.delete_user(users, uid)    
                print(f"\033[92m✅ تم حذف المستخدم معرف {uid} بنجاح!\033[0m")    
            pause()    

        elif choice == "4":    
            uid = input_int("أدخل معرف المستخدم لإضافة رصيد: ")    
            user_to_update = next((u for u in users if u.id == uid), None)    
            if not user_to_update:    
                print("\033[91m❌ المستخدم غير موجود!\033[0m")    
                pause()    
                continue    
            amount = input_float("أدخل المبلغ للإضافة: ", min_val=0)    
            user_to_update.balance += amount    
            print(f"\033[92m✅ تم إضافة {format_currency(amount)} إلى {user_to_update.username}. الرصيد الجديد: {format_currency(user_to_update.balance)}\033[0m")    
            pause()    

        elif choice == "5":    
            clear()    
            print_header("📦 قائمة المنتجات")    
            print(f"| {'المعرف':^5} | {'النوع':^12} | {'العلامة':^12} | {'الموديل':^12} | {'السعر':^12} | {'الكمية':^5} |")    
            print("-"*80)    
            for p in inventory:    
                print(p.info())    
            pause()    

        elif choice == "6":    
            type_ = input("نوع المنتج (Mobile/Laptop/Accessory/Software/Electronic): ").strip()    
            brand = input("العلامة التجارية: ").strip()    
            model = input("الموديل: ").strip()    
            price = input_float("السعر: ", min_val=0)    
            quantity = input_int("الكمية: ", min_val=0)    
            new_prod = Product(type_, brand, model, price, quantity)    
            inventory.append(new_prod)    
            print(f"\033[92m✅ تم إضافة المنتج {brand} {model} بالمعرف {new_prod.id}\033[0m")    
            pause()    

        elif choice == "7":    
            pid = input_int("أدخل معرف المنتج للتعديل: ")    
            prod = next((p for p in inventory if p.id == pid), None)    
            if not prod:    
                print("\033[91m❌ المنتج غير موجود!\033[0m")    
                pause()    
                continue    
            print("اترك الحقل فارغًا للحفاظ على القيمة الحالية.")    
            type_ = input(f"نوع المنتج ({prod.type}): ").strip() or prod.type    
            brand = input(f"العلامة التجارية ({prod.brand}): ").strip() or prod.brand    
            model = input(f"الموديل ({prod.model}): ").strip() or prod.model    
            price_input = input(f"السعر ({prod.price}): ").strip()    
            price = float(price_input) if price_input else prod.price    
            qty_input = input(f"الكمية ({prod.quantity}): ").strip()    
            quantity = int(qty_input) if qty_input else prod.quantity    
            prod.type = type_    
            prod.brand = brand    
            prod.model = model    
            prod.price = price    
            prod.quantity = quantity    
            print(f"\033[92m✅ تم تحديث المنتج بالمعرف {pid} بنجاح!\033[0m")    
            pause()    

        elif choice == "8":    
            pid = input_int("أدخل معرف المنتج للحذف: ")    
            Product.delete_product(inventory, pid)    
            print(f"\033[92m✅ تم حذف المنتج بالمعرف {pid} بنجاح!\033[0m")    
            pause()    

        elif choice == "9":    
            break    

        else:    
            print("\033[91m❌ خيار غير صالح!\033[0m")    
            pause()

# =========================
# Main Loop
# =========================

def main():
    while True:
        clear()
        print_header("🏬 مرحبًا بك في متجر NUVA للإلكترونيات 🏬")
        user = login()
        if user:
            if user.role == "admin":
                admin_menu(user)
            else:
                user_menu(user)

if __name__ == "__main__":
    main()