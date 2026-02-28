import sqlite3

with sqlite3.connect("resource/students.db") as conn:
    conn.execute('''CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, surname TEXT, patronymic TEXT, 
        student_group TEXT, grades TEXT)''')

while True:
    print(" 1.Добавить\n"
          " 2.Все\n"
          " 3.Один\n"
          " 4.Правка\n"
          " 5.Удалить\n"
          " 6.Балл группы\n"
          " 0.Выход")

    choice = input("Выбор: ")

    if choice == '0':
        break

    elif choice == '1':
        name = input("Имя: ")
        surname = input("Фамилия: ")
        patronymic = input("Отчество: ")
        group = input("Группа: ")
        grades = []
        for i in range(4):
            while True:
                try:
                    grade = int(input(f"Оценка {i + 1}: "))
                    if 1 <= grade <= 5:
                        grades.append(str(grade))
                        break
                    else:
                        print("Ошибка: Оценка должна быть от 1 до 5!")
                except ValueError:
                    print("Ошибка: Введите целое число!")

        grades_str = ",".join(grades)

        with sqlite3.connect("resource/students.db") as conn:
            conn.execute("INSERT INTO students (name, surname, patronymic, student_group, grades) VALUES (?,?,?,?,?)",
                         (name, surname, patronymic, group, grades_str))

    elif choice == '2':
        with sqlite3.connect("resource/students.db") as conn:
            for r in conn.execute("SELECT * FROM students"):
                print(f"ID: {r[0]} | {r[1]} {r[2]} {r[3]} | Группа: {r[4]}")

    elif choice == '3':
        sid = input("ID студента: ")
        with sqlite3.connect("resource/students.db") as conn:
            r = conn.execute("SELECT * FROM students WHERE id = ?", (sid,)).fetchone()
            if r:
                grades_list = [int(g) for g in r[5].split(',')]
                avg = sum(grades_list) / len(grades_list)
                print(f"Студент: {r[2]} {r[1]} {r[3]}\nГруппа: {r[4]}\nСредний балл: {avg:.2f}")

    elif choice == '4':
        sid = input("ID для редактирования: ")
        new_group = input("Новая группа (Enter чтобы пропустить): ")
        if new_group:
            with sqlite3.connect("resource/students.db") as conn:
                conn.execute("UPDATE students SET student_group = ? WHERE id = ?", (new_group, sid))

    elif choice == '5':
        sid = input("ID для удаления: ")
        with sqlite3.connect("resource/students.db") as conn:
            conn.execute("DELETE FROM students WHERE id = ?", (sid,))

    elif choice == '6':
        group_name = input("Название группы: ")
        with sqlite3.connect("resource/students.db") as conn:
            rows = conn.execute("SELECT grades FROM students WHERE student_group = ?", (group_name,)).fetchall()
            if rows:
                all_grades = [int(g) for r in rows for g in r[0].split(',')]
                print(f"Средний балл группы {group_name}: {sum(all_grades) / len(all_grades):.2f}")