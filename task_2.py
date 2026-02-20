import sqlite3
import os


class DrinkApp:
    def __init__(self, db_name="drink_app.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS alcohol_drinks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                alcohol_percent REAL NOT NULL,
                volume_ml INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                price_per_unit REAL NOT NULL
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                unit TEXT NOT NULL,
                price_per_unit REAL NOT NULL
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cocktails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                alcohol_percent REAL NOT NULL
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cocktail_composition (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cocktail_id INTEGER,
                ingredient_type TEXT NOT NULL,
                ingredient_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                FOREIGN KEY (cocktail_id) REFERENCES cocktails (id)
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS operations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                operation_type TEXT NOT NULL,
                item_type TEXT NOT NULL,
                item_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                total_price REAL NOT NULL,
                operation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        self.conn.commit()

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def add_alcohol_drink(self):
        self.clear_screen()
        print("=== ДОБАВЛЕНИЕ АЛКОГОЛЬНОГО НАПИТКА ===\n")

        name = input("Название напитка: ")
        alcohol_percent = float(input("Крепость (%): "))
        volume_ml = int(input("Объем одной единицы (мл): "))
        quantity = int(input("Начальное количество: "))
        price = float(input("Цена за единицу: "))

        self.cursor.execute('''
            INSERT INTO alcohol_drinks (name, alcohol_percent, volume_ml, quantity, price_per_unit)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, alcohol_percent, volume_ml, quantity, price))

        self.conn.commit()
        print(f"\nНапиток '{name}' успешно добавлен!")
        input("\nНажмите Enter для продолжения...")

    def add_ingredient(self):
        """Добавление ингредиента"""
        self.clear_screen()
        print("=== ДОБАВЛЕНИЕ ИНГРЕДИЕНТА ===\n")

        name = input("Название ингредиента: ")
        quantity = int(input("Начальное количество: "))
        unit = input("Единица измерения (мл, г, шт): ")
        price = float(input("Цена за единицу: "))

        self.cursor.execute('''
            INSERT INTO ingredients (name, quantity, unit, price_per_unit)
            VALUES (?, ?, ?, ?)
        ''', (name, quantity, unit, price))

        self.conn.commit()
        print(f"\nИнгредиент '{name}' успешно добавлен!")
        input("\nНажмите Enter для продолжения...")

    def add_cocktail(self):
        """Добавление коктейля"""
        self.clear_screen()
        print("=== ДОБАВЛЕНИЕ КОКТЕЙЛЯ ===\n")

        name = input("Название коктейля: ")
        price = float(input("Цена коктейля: "))

        self.cursor.execute('''
            INSERT INTO cocktails (name, price, alcohol_percent)
            VALUES (?, ?, 0)
        ''', (name, price))

        cocktail_id = self.cursor.lastrowid

        print("\n=== ДОБАВЛЕНИЕ СОСТАВА КОКТЕЙЛЯ ===")
        total_alcohol_volume = 0
        total_volume = 0

        while True:
            print("\n1 - Добавить алкогольный напиток")
            print("2 - Добавить ингредиент")
            print("0 - Завершить составление")

            choice = input("\nВыберите действие: ")

            if choice == "1":
                self.show_alcohol_drinks()
                drink_id = int(input("ID алкогольного напитка: "))
                quantity = int(input("Количество (мл): "))

                # Получаем информацию о напитке
                self.cursor.execute('SELECT alcohol_percent, volume_ml FROM alcohol_drinks WHERE id = ?', (drink_id,))
                drink = self.cursor.fetchone()

                if drink:
                    alcohol_percent = drink[0]
                    # Рассчитываем объем чистого алкоголя
                    alcohol_volume = quantity * (alcohol_percent / 100)
                    total_alcohol_volume += alcohol_volume
                    total_volume += quantity

                    self.cursor.execute('''
                        INSERT INTO cocktail_composition (cocktail_id, ingredient_type, ingredient_id, quantity)
                        VALUES (?, 'alcohol', ?, ?)
                    ''', (cocktail_id, drink_id, quantity))

            elif choice == "2":
                self.show_ingredients()
                ing_id = int(input("ID ингредиента: "))
                quantity = int(input("Количество: "))
                total_volume += quantity

                self.cursor.execute('''
                    INSERT INTO cocktail_composition (cocktail_id, ingredient_type, ingredient_id, quantity)
                    VALUES (?, 'ingredient', ?, ?)
                ''', (cocktail_id, ing_id, quantity))

            elif choice == "0":
                break

        # Рассчитываем крепость коктейля
        if total_volume > 0:
            alcohol_percent = (total_alcohol_volume / total_volume) * 100
        else:
            alcohol_percent = 0

        # Обновляем крепость коктейля
        self.cursor.execute('''
            UPDATE cocktails SET alcohol_percent = ? WHERE id = ?
        ''', (alcohol_percent, cocktail_id))

        self.conn.commit()
        print(f"\nКоктейль '{name}' успешно добавлен! Крепость: {alcohol_percent:.1f}%")
        input("\nНажмите Enter для продолжения...")

    def show_alcohol_drinks(self):
        """Показать все алкогольные напитки"""
        self.cursor.execute('SELECT * FROM alcohol_drinks')
        drinks = self.cursor.fetchall()

        print("\n=== АЛКОГОЛЬНЫЕ НАПИТКИ ===")
        print("ID | Название | Крепость | Объем | Остаток | Цена")
        print("-" * 60)
        for drink in drinks:
            print(f"{drink[0]:2} | {drink[1]:10} | {drink[2]:5}% | {drink[3]:4}мл | {drink[4]:5} | {drink[5]:6}руб")

    def show_ingredients(self):
        """Показать все ингредиенты"""
        self.cursor.execute('SELECT * FROM ingredients')
        ingredients = self.cursor.fetchall()

        print("\n=== ИНГРЕДИЕНТЫ ===")
        print("ID | Название | Остаток | Ед.изм | Цена")
        print("-" * 40)
        for ing in ingredients:
            print(f"{ing[0]:2} | {ing[1]:10} | {ing[2]:5} | {ing[3]:5} | {ing[4]:6}руб")

    def show_cocktails(self):
        """Показать все коктейли"""
        self.cursor.execute('SELECT * FROM cocktails')
        cocktails = self.cursor.fetchall()

        print("\n=== КОКТЕЙЛИ ===")
        print("ID | Название | Крепость | Цена")
        print("-" * 35)
        for cocktail in cocktails:
            print(f"{cocktail[0]:2} | {cocktail[1]:10} | {cocktail[3]:5.1f}% | {cocktail[2]:6}руб")

    def sell_item(self):
        """Продажа напитков или коктейлей"""
        self.clear_screen()
        print("=== ПРОДАЖА ===\n")
        print("1 - Продать алкогольный напиток")
        print("2 - Продать коктейль")
        print("0 - Назад")

        choice = input("\nВыберите тип: ")

        if choice == "1":
            self.sell_alcohol_drink()
        elif choice == "2":
            self.sell_cocktail()

    def sell_alcohol_drink(self):
        """Продажа алкогольного напитка"""
        self.show_alcohol_drinks()
        drink_id = int(input("\nID напитка для продажи: "))
        quantity = int(input("Количество: "))

        # Проверяем наличие
        self.cursor.execute('SELECT quantity, price_per_unit FROM alcohol_drinks WHERE id = ?', (drink_id,))
        drink = self.cursor.fetchone()

        if drink and drink[0] >= quantity:
            total_price = drink[1] * quantity

            # Обновляем остаток
            self.cursor.execute('''
                UPDATE alcohol_drinks SET quantity = quantity - ? WHERE id = ?
            ''', (quantity, drink_id))

            # Записываем операцию
            self.cursor.execute('''
                INSERT INTO operations (operation_type, item_type, item_id, quantity, total_price)
                VALUES ('sale', 'alcohol', ?, ?, ?)
            ''', (drink_id, quantity, total_price))

            self.conn.commit()
            print(f"\nПродажа успешно выполнена! Сумма: {total_price} руб.")
        else:
            print("\nОшибка: недостаточно товара на складе!")

        input("\nНажмите Enter для продолжения...")

    def sell_cocktail(self):
        """Продажа коктейля"""
        self.show_cocktails()
        cocktail_id = int(input("\nID коктейля для продажи: "))
        quantity = int(input("Количество: "))

        # Получаем состав коктейля
        self.cursor.execute('''
            SELECT ingredient_type, ingredient_id, quantity FROM cocktail_composition 
            WHERE cocktail_id = ?
        ''', (cocktail_id,))
        composition = self.cursor.fetchall()

        # Проверяем наличие всех ингредиентов
        enough_ingredients = True
        for comp in composition:
            if comp[0] == 'alcohol':
                self.cursor.execute('SELECT quantity FROM alcohol_drinks WHERE id = ?', (comp[1],))
            else:
                self.cursor.execute('SELECT quantity FROM ingredients WHERE id = ?', (comp[1],))

            available = self.cursor.fetchone()
            if not available or available[0] < comp[2] * quantity:
                enough_ingredients = False
                break

        if enough_ingredients:
            # Получаем цену коктейля
            self.cursor.execute('SELECT price FROM cocktails WHERE id = ?', (cocktail_id,))
            cocktail_price = self.cursor.fetchone()[0]
            total_price = cocktail_price * quantity

            # Обновляем остатки ингредиентов
            for comp in composition:
                if comp[0] == 'alcohol':
                    self.cursor.execute('''
                        UPDATE alcohol_drinks SET quantity = quantity - ? WHERE id = ?
                    ''', (comp[2] * quantity, comp[1]))
                else:
                    self.cursor.execute('''
                        UPDATE ingredients SET quantity = quantity - ? WHERE id = ?
                    ''', (comp[2] * quantity, comp[1]))

            # Записываем операцию
            self.cursor.execute('''
                INSERT INTO operations (operation_type, item_type, item_id, quantity, total_price)
                VALUES ('sale', 'cocktail', ?, ?, ?)
            ''', (cocktail_id, quantity, total_price))

            self.conn.commit()
            print(f"\nКоктейль успешно продан! Сумма: {total_price} руб.")
        else:
            print("\nОшибка: недостаточно ингредиентов для приготовления!")

        input("\nНажмите Enter для продолжения...")

    def restock(self):
        """Пополнение запасов"""
        self.clear_screen()
        print("=== ПОПОЛНЕНИЕ ЗАПАСОВ ===\n")
        print("1 - Пополнить алкогольные напитки")
        print("2 - Пополнить ингредиенты")
        print("0 - Назад")

        choice = input("\nВыберите тип: ")

        if choice == "1":
            self.show_alcohol_drinks()
            item_id = int(input("\nID напитка для пополнения: "))
            quantity = int(input("Количество: "))

            # Получаем цену
            self.cursor.execute('SELECT price_per_unit FROM alcohol_drinks WHERE id = ?', (item_id,))
            price = self.cursor.fetchone()[0]
            total_price = price * quantity

            # Обновляем остаток
            self.cursor.execute('''
                UPDATE alcohol_drinks SET quantity = quantity + ? WHERE id = ?
            ''', (quantity, item_id))

            # Записываем операцию
            self.cursor.execute('''
                INSERT INTO operations (operation_type, item_type, item_id, quantity, total_price)
                VALUES ('restock', 'alcohol', ?, ?, ?)
            ''', (item_id, quantity, total_price))

            self.conn.commit()
            print(f"\nЗапас успешно пополнен! Стоимость: {total_price} руб.")

        elif choice == "2":
            self.show_ingredients()
            item_id = int(input("\nID ингредиента для пополнения: "))
            quantity = int(input("Количество: "))

            # Получаем цену
            self.cursor.execute('SELECT price_per_unit FROM ingredients WHERE id = ?', (item_id,))
            price = self.cursor.fetchone()[0]
            total_price = price * quantity

            # Обновляем остаток
            self.cursor.execute('''
                UPDATE ingredients SET quantity = quantity + ? WHERE id = ?
            ''', (quantity, item_id))

            # Записываем операцию
            self.cursor.execute('''
                INSERT INTO operations (operation_type, item_type, item_id, quantity, total_price)
                VALUES ('restock', 'ingredient', ?, ?, ?)
            ''', (item_id, quantity, total_price))

            self.conn.commit()
            print(f"\nЗапас успешно пополнен! Стоимость: {total_price} руб.")

        input("\nНажмите Enter для продолжения...")

    def show_operations(self):
        """Показать историю операций"""
        self.clear_screen()
        print("=== ИСТОРИЯ ОПЕРАЦИЙ ===\n")

        self.cursor.execute('''
            SELECT * FROM operations ORDER BY operation_date DESC LIMIT 20
        ''')
        operations = self.cursor.fetchall()

        print("ID | Тип | Тип товара | Кол-во | Сумма | Дата")
        print("-" * 70)
        for op in operations:
            print(f"{op[0]:2} | {op[1]:8} | {op[2]:10} | {op[4]:5} | {op[5]:6}руб | {op[6][:19]}")

        input("\nНажмите Enter для продолжения...")

    def show_inventory(self):
        """Показать все остатки"""
        self.clear_screen()
        print("=== ТЕКУЩИЕ ОСТАТКИ ===\n")

        self.show_alcohol_drinks()
        print()
        self.show_ingredients()
        print()
        self.show_cocktails()

        input("\nНажмите Enter для продолжения...")

    def main_menu(self):
        """Главное меню"""
        while True:
            self.clear_screen()
            print("=== I LOVE DRINK ===\n")
            print("1 - Учет напитков и ингредиентов")
            print("2 - Управление коктейлями")
            print("3 - Операции")
            print("4 - Просмотр остатков")
            print("5 - История операций")
            print("0 - Выход")

            choice = input("\nВыберите действие: ")

            if choice == "1":
                self.clear_screen()
                print("=== УЧЕТ НАПИТКОВ И ИНГРЕДИЕНТОВ ===\n")
                print("1 - Добавить алкогольный напиток")
                print("2 - Добавить ингредиент")
                print("3 - Показать все напитки")
                print("4 - Показать все ингредиенты")
                print("0 - Назад")

                sub_choice = input("\nВыберите действие: ")

                if sub_choice == "1":
                    self.add_alcohol_drink()
                elif sub_choice == "2":
                    self.add_ingredient()
                elif sub_choice == "3":
                    self.clear_screen()
                    self.show_alcohol_drinks()
                    input("\nНажмите Enter для продолжения...")
                elif sub_choice == "4":
                    self.clear_screen()
                    self.show_ingredients()
                    input("\nНажмите Enter для продолжения...")

            elif choice == "2":
                self.clear_screen()
                print("=== УПРАВЛЕНИЕ КОКТЕЙЛЯМИ ===\n")
                print("1 - Добавить коктейль")
                print("2 - Показать все коктейли")
                print("0 - Назад")

                sub_choice = input("\nВыберите действие: ")

                if sub_choice == "1":
                    self.add_cocktail()
                elif sub_choice == "2":
                    self.clear_screen()
                    self.show_cocktails()
                    input("\nНажмите Enter для продолжения...")

            elif choice == "3":
                self.clear_screen()
                print("=== ОПЕРАЦИИ ===\n")
                print("1 - Продажа")
                print("2 - Пополнение запасов")
                print("0 - Назад")

                sub_choice = input("\nВыберите действие: ")

                if sub_choice == "1":
                    self.sell_item()
                elif sub_choice == "2":
                    self.restock()

            elif choice == "4":
                self.show_inventory()

            elif choice == "5":
                self.show_operations()

            elif choice == "0":
                print("\nДо свидания!")
                break

    def __del__(self):
        """Закрытие соединения с БД"""
        if hasattr(self, 'conn'):
            self.conn.close()


if __name__ == "__main__":
    app = DrinkApp()
    app.main_menu()