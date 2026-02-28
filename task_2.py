import sqlite3

with sqlite3.connect("resource/bar.db") as conn:
    conn.execute('''CREATE TABLE IF NOT EXISTS alcohols (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, alcohol_percent REAL, price_per_unit REAL, quantity REAL)''')

    conn.execute('''CREATE TABLE IF NOT EXISTS ingredients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, quantity REAL)''')

    conn.execute('''CREATE TABLE IF NOT EXISTS cocktails (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, price REAL)''')

    conn.execute('''CREATE TABLE IF NOT EXISTS recipes (
        cocktail_id INTEGER, alcohol_id INTEGER, ingredient_id INTEGER, quantity REAL,
        FOREIGN KEY (cocktail_id) REFERENCES cocktails (id),
        FOREIGN KEY (alcohol_id) REFERENCES alcohols (id),
        FOREIGN KEY (ingredient_id) REFERENCES ingredients (id))''')

while True:
    print("1. Добавить алкоголь\n"
          "2. Добавить ингредиент\n"
          "3. Создать коктейль\n"
          "4. Все напитки\n"
          "5. Все ингредиенты\n"
          "6. Все коктейли\n"
          "7. Продажа\n"
          "8. Пополнить запасы\n"
          "0. Выход")

    choice = input("Выбор: ")

    if choice == '0':
        break

    elif choice == '1':
        name = input("Название: ")
        alcohol_percent = float(input("Крепость (%): "))
        price_per_unit = float(input("Цена за мл: "))
        quantity = float(input("Начальное количество (мл): "))
        with sqlite3.connect("resource/bar.db") as conn:
            conn.execute("INSERT INTO alcohols (name, alcohol_percent, price_per_unit, quantity) VALUES (?,?,?,?)",
                         (name, alcohol_percent, price_per_unit, quantity))
        print("Алкоголь добавлен!")

    elif choice == '2':
        name = input("Название: ")
        quantity = float(input("Начальное количество: "))
        with sqlite3.connect("resource/bar.db") as conn:
            conn.execute("INSERT INTO ingredients (name, quantity) VALUES (?,?)", (name, quantity))
        print("Ингредиент добавлен!")

    elif choice == '3':
        name = input("Название коктейля: ")
        price = float(input("Цена за порцию: "))
        with sqlite3.connect("resource/bar.db") as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO cocktails (name, price) VALUES (?,?)", (name, price))
            cocktail_id = cur.lastrowid
            print("\nДобавление ингредиентов (0 - выход):")
            while True:
                ing_type = input("Тип (1 - алкоголь, 2 - ингредиент, 0 - выход): ")
                if ing_type == '0': break
                if ing_type == '1':
                    alcohols = conn.execute("SELECT id, name FROM alcohols").fetchall()
                    for a in alcohols: print(f"{a[0]}. {a[1]}")
                    alc_id = int(input("ID алкоголя: "))
                    qty = float(input("Количество (мл): "))
                    conn.execute("INSERT INTO recipes (cocktail_id, alcohol_id, quantity) VALUES (?,?,?)",
                                 (cocktail_id, alc_id, qty))
                else:
                    ingredients = conn.execute("SELECT id, name FROM ingredients").fetchall()
                    for i in ingredients: print(f"{i[0]}. {i[1]}")
                    ing_id = int(input("ID ингредиента: "))
                    qty = float(input("Количество: "))
                    conn.execute("INSERT INTO recipes (cocktail_id, ingredient_id, quantity) VALUES (?,?,?)",
                                 (cocktail_id, ing_id, qty))
        print("Коктейль создан!")

    elif choice == '4':
        with sqlite3.connect("resource/bar.db") as conn:
            print("\nАЛКОГОЛЬНЫЕ НАПИТКИ:")
            for r in conn.execute("SELECT * FROM alcohols"):
                print(f"ID: {r[0]} | {r[1]} | {r[2]}% | {r[3]:.2f} руб/мл | Остаток: {r[4]} мл")

    elif choice == '5':
        with sqlite3.connect("resource/bar.db") as conn:
            print("\nИНГРЕДИЕНТЫ:")
            for r in conn.execute("SELECT * FROM ingredients"):
                print(f"ID: {r[0]} | {r[1]} | Остаток: {r[2]}")

    elif choice == '6':
        with sqlite3.connect("resource/bar.db") as conn:
            print("\nКОКТЕЙЛИ:")
            for r in conn.execute("SELECT * FROM cocktails"):
                recipe = conn.execute('''SELECT a.alcohol_percent, r.quantity FROM recipes r 
                    LEFT JOIN alcohols a ON r.alcohol_id = a.id WHERE r.cocktail_id = ? AND r.alcohol_id IS NOT NULL''',
                                      (r[0],)).fetchall()
                total_volume = \
                conn.execute('SELECT SUM(quantity) FROM recipes WHERE cocktail_id = ?', (r[0],)).fetchone()[0] or 0
                if recipe and total_volume:
                    alcohol_volume = sum(a[1] * (a[0] / 100) for a in recipe)
                    print(f"ID: {r[0]} | {r[1]} | {(alcohol_volume / total_volume) * 100:.1f}% | Цена: {r[2]:.2f} руб")
                else:
                    print(f"ID: {r[0]} | {r[1]} | 0% | Цена: {r[2]:.2f} руб")

    elif choice == '7':
        print("1. Продать коктейль\n2. Продать алкоголь")
        sell_choice = input("Выбор: ")
        if sell_choice == '1':
            cocktail_id = int(input("ID коктейля: "))
            with sqlite3.connect("resource/bar.db") as conn:
                recipe = conn.execute('''SELECT r.alcohol_id, a.name, r.quantity, a.quantity as stock FROM recipes r 
                    JOIN alcohols a ON r.alcohol_id = a.id WHERE r.cocktail_id = ?''', (cocktail_id,)).fetchall()
                can_sell = all(r[3] >= r[2] for r in recipe)
                if can_sell:
                    for r in recipe: conn.execute("UPDATE alcohols SET quantity = quantity - ? WHERE id = ?",
                                                  (r[2], r[0]))
                    cocktail = conn.execute("SELECT name, price FROM cocktails WHERE id = ?", (cocktail_id,)).fetchone()
                    print(f"Продано: {cocktail[0]} | Сумма: {cocktail[1]:.2f} руб")
                else:
                    print("Недостаточно ингредиентов!")
        elif sell_choice == '2':
            alcohol_id = int(input("ID алкоголя: "))
            quantity = float(input("Количество (мл): "))
            with sqlite3.connect("resource/bar.db") as conn:
                alcohol = conn.execute("SELECT name, price_per_unit, quantity FROM alcohols WHERE id = ?",
                                       (alcohol_id,)).fetchone()
                if alcohol[2] >= quantity:
                    conn.execute("UPDATE alcohols SET quantity = quantity - ? WHERE id = ?", (quantity, alcohol_id))
                    print(f"Продано: {alcohol[0]} {quantity} мл | Сумма: {alcohol[1] * quantity:.2f} руб")
                else:
                    print(f"Недостаточно! Доступно: {alcohol[2]} мл")

    elif choice == '8':
        print("1. Пополнить алкоголь\n2. Пополнить ингредиенты")
        restock_choice = input("Выбор: ")
        if restock_choice == '1':
            item_id = int(input("ID алкоголя: "))
            quantity = float(input("Количество для добавления (мл): "))
            with sqlite3.connect("resource/bar.db") as conn:
                conn.execute("UPDATE alcohols SET quantity = quantity + ? WHERE id = ?", (quantity, item_id))
            print("Запас пополнен!")
        elif restock_choice == '2':
            item_id = int(input("ID ингредиента: "))
            quantity = float(input("Количество для добавления: "))
            with sqlite3.connect("resource/bar.db") as conn:
                conn.execute("UPDATE ingredients SET quantity = quantity + ? WHERE id = ?", (quantity, item_id))
            print("Запас пополнен!")