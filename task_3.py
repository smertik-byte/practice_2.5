import requests
import sqlite3

DATA_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
DB_NAME = "currency.db"

# Инициализация базы данных
conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS groups (
        name TEXT PRIMARY KEY,
        currencies TEXT
    )
''')
conn.commit()

rates = {}
try:
    response = requests.get(DATA_URL)
    rates = response.json().get('Valute')
except requests.exceptions.RequestException:
    print("Ошибка загрузки данных с сервера.")

while True:
    print("1. Текущий курс всех валют")
    print("2. Курс валюты по ее коду")
    print("3. Создать группу валют")
    print("4. Посмотреть все созданные группы")
    print("5. Изменить список валют в группе (Добавить/Удалить)")
    print("6. Выход")

    elections = input("Выберите действие: ")

    if elections == '1':
        print("\nКурсы всех валют")
        for code, data in rates.items():
            print(f"[{code}] {data['Name']}: {data['Value']} руб.")

    elif elections == '2':
        code = input("Введите код валюты: ").upper()
        if code in rates:
            print(f"{rates[code]['Name']}: {rates[code]['Value']} руб.")
        else:
            print("Валюта не найдена.")

    elif elections == '3':
        name = input("Введите название новой группы: ")
        cursor.execute("SELECT name FROM groups WHERE name = ?", (name,))
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO groups (name, currencies) VALUES (?, ?)", (name, ""))
            conn.commit()
            print(f"Группа '{name}' создана.")
        else:
            print("Группа уже существует.")

    elif elections == '4':
        cursor.execute("SELECT name, currencies FROM groups")
        groups_data = cursor.fetchall()
        if not groups_data:
            print("\nСписок групп пуст.")
        else:
            print("\nВаши группы:")
            for name, currencies in groups_data:
                codes_str = currencies if currencies else "пусто"
                print(f"- {name}: {codes_str}")

    elif elections == '5':
        cursor.execute("SELECT name, currencies FROM groups")
        groups_data = cursor.fetchall()
        if not groups_data:
            print("\nСписок групп пуст.")
            continue
        else:
            print("\nВаши группы:")
            for name, currencies in groups_data:
                codes_str = currencies if currencies else "пусто"
                print(f"- {name}: {codes_str}")

        g_name = input("Введите название группы для изменения: ")
        cursor.execute("SELECT currencies FROM groups WHERE name = ?", (g_name,))
        result = cursor.fetchone()

        if result:
            current_currencies = result[0].split(',') if result[0] else []
            current_currencies = [c for c in current_currencies if c]

            choice = input("Выберите действие: 1 - Добавить валюту, 2 - Удалить валюту: ")
            v_code = input("Введите код валюты: ").upper()

            if choice == '1':
                if v_code in rates and v_code not in current_currencies:
                    current_currencies.append(v_code)
                    new_currencies = ','.join(current_currencies)
                    cursor.execute("UPDATE groups SET currencies = ? WHERE name = ?", (new_currencies, g_name))
                    conn.commit()
                    print(f"Валюта {v_code} добавлена в группу {g_name}")
                else:
                    print("Ошибка: неверный код или валюта уже в группе.")
            elif choice == '2':
                if v_code in current_currencies:
                    current_currencies.remove(v_code)
                    new_currencies = ','.join(current_currencies)
                    cursor.execute("UPDATE groups SET currencies = ? WHERE name = ?", (new_currencies, g_name))
                    conn.commit()
                    print(f"Валюта {v_code} удалена из группы {g_name}")
                else:
                    print("Этой валюты нет в группе.")
        else:
            print("Группа не найдена.")

    elif elections == '6':
        conn.close()
        break