import os

class Book:
    def __init__(self, book_id, title, author, status='available'):
        self.__id = book_id              
        self.__title = title
        self.__author = author
        self.__status = status

    # Методы доступа вместо @property
    def get_id(self):
        return self.__id

    def get_title(self):
        return self.__title

    def get_author(self):
        return self.__author

    def get_status(self):
        return self.__status

    def set_status(self, value):
        if value in ('available', 'borrowed'):
            self.__status = value
        else:
            raise ValueError("Статус должен быть 'available' или 'borrowed'")

    def __str__(self):
        status_rus = 'доступна' if self.__status == 'available' else 'выдана'
        return f"ID: {self.__id} | {self.__title} — {self.__author} | {status_rus}"



class Person:
    def __init__(self, name):
        self.__name = name

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = value


    def interact(self, library):
        raise NotImplementedError("Метод должен быть реализован в подклассе")


class Librarian(Person):
    def __init__(self, name):
        super().__init__(name)

    def interact(self, library):
        while True:
            print("\n--- Библиотекарь: {} ---".format(self.name))
            print("1. Добавить новую книгу")
            print("2. Удалить книгу")
            print("3. Зарегистрировать нового пользователя")
            print("4. Просмотреть список всех пользователей")
            print("5. Просмотреть список всех книг (со статусами)")
            print("6. Выйти")
            choice = input("Выберите действие: ").strip()

            if choice == '1':
                self._add_book(library)
            elif choice == '2':
                self._remove_book(library)
            elif choice == '3':
                self._register_user(library)
            elif choice == '4':
                self._show_all_users(library)
            elif choice == '5':
                self._show_all_books(library)
            elif choice == '6':
                print("Выход из режима библиотекаря.")
                break
            else:
                print("Неверный ввод. Попробуйте снова.")

    def _add_book(self, library):
        title = input("Введите название книги: ").strip()
        author = input("Введите автора книги: ").strip()
        if title and author:
            library.add_book(title, author)
            print(f"Книга «{title}» успешно добавлена.")
        else:
            print("Название и автор не могут быть пустыми.")

    def _remove_book(self, library):
        try:
            book_id = int(input("Введите ID книги для удаления: ").strip())
        except ValueError:
            print("ID должен быть числом.")
            return
        success = library.remove_book(book_id)
        if success:
            print(f"Книга с ID {book_id} удалена.")
        else:
            print(f"Не удалось удалить книгу (неверный ID или книга выдана).")

    def _register_user(self, library):
        name = input("Введите имя нового пользователя: ").strip()
        if not name:
            print("Имя не может быть пустым.")
            return
        if library.find_user_by_name(name):
            print(f"Пользователь с именем '{name}' уже существует.")
            return
        library.register_user(name)
        print(f"Пользователь '{name}' зарегистрирован.")

    def _show_all_users(self, library):
        users = library.get_all_users()
        if not users:
            print("Список пользователей пуст.")
        else:
            print("\n--- Зарегистрированные пользователи ---")
            for user in users:
                print(f"• {user.name} (взято книг: {len(user.borrowed_books)})")

    def _show_all_books(self, library):
        books = library.get_all_books()
        if not books:
            print("В библиотеке нет книг.")
        else:
            print("\n--- Все книги библиотеки ---")
            for book in books:
                print(book)


class User(Person):
    def __init__(self, name, borrowed_books=None):
        super().__init__(name)
        self.__borrowed_books = borrowed_books if borrowed_books is not None else []

    @property
    def borrowed_books(self):
        return self.__borrowed_books.copy()
    
    def add_borrowed_book(self, book_id):
        if book_id not in self.__borrowed_books:
            self.__borrowed_books.append(book_id)

    def remove_borrowed_book(self, book_id):
        if book_id in self.__borrowed_books:
            self.__borrowed_books.remove(book_id)

    def interact(self, library):
        while True:
            print("\n--- Пользователь: {} ---".format(self.name))
            print("1. Просмотреть доступные книги")
            print("2. Взять книгу")
            print("3. Вернуть книгу")
            print("4. Просмотреть список взятых книг")
            print("5. Выйти")
            choice = input("Выберите действие: ").strip()

            if choice == '1':
                self._show_available_books(library)
            elif choice == '2':
                self._borrow_book(library)
            elif choice == '3':
                self._return_book(library)
            elif choice == '4':
                self._show_my_books(library)
            elif choice == '5':
                print("Выход из режима пользователя.")
                break
            else:
                print("Неверный ввод. Попробуйте снова.")

    def _show_available_books(self, library):
        books = library.get_available_books()
        if not books:
            print("Нет доступных книг.")
        else:
            print("\n--- Доступные книги ---")
            for book in books:
                print(book)

    def _borrow_book(self, library):
        try:
            book_id = int(input("Введите ID книги, которую хотите взять: ").strip())
        except ValueError:
            print("ID должен быть числом.")
            return
        success, message = library.borrow_book(self, book_id)
        print(message)

    def _return_book(self, library):
        try:
            book_id = int(input("Введите ID книги, которую хотите вернуть: ").strip())
        except ValueError:
            print("ID должен быть числом.")
            return
        success, message = library.return_book(self, book_id)
        print(message)

    def _show_my_books(self, library):
        books = library.get_user_borrowed_books(self)
        if not books:
            print("У вас нет взятых книг.")
        else:
            print("\n--- Ваши книги ---")
            for book in books:
                print(book)


class Library:
    def __init__(self):
        self.__books = []          
        self.__users = []          
        self.__librarians = []     
        self.__next_book_id = 1    
        self.load_data()          

    def load_data(self):
        self._load_books()
        self._load_users()
        self._load_librarians()
        
        if not self.__librarians:
            self.__librarians.append(Librarian("admin"))
            print("Создан библиотекарь по умолчанию: admin")

    def _load_books(self):
        
        if not os.path.exists("books.txt"):
            return
        try:
            with open("books.txt", "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    parts = line.split(";")
                    if len(parts) == 4:
                        book_id, title, author, status = parts
                        book_id = int(book_id)
                        book = Book(book_id, title, author, status)
                        self.__books.append(book)
                        if book_id >= self.__next_book_id:
                            self.__next_book_id = book_id + 1
        except Exception as e:
            print(f"Ошибка загрузки books.txt: {e}")

    def _load_users(self):
        if not os.path.exists("users.txt"):
            return
        try:
            with open("users.txt", "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    parts = line.split(";")
                    name = parts[0]
                    borrowed_ids = []
                    if len(parts) > 1 and parts[1]:
                        borrowed_ids = list(map(int, parts[1].split(",")))
                    user = User(name, borrowed_ids)
                    self.__users.append(user)
        except Exception as e:
            print(f"Ошибка загрузки users.txt: {e}")

    def _load_librarians(self):
        if not os.path.exists("librarians.txt"):
            return
        try:
            with open("librarians.txt", "r", encoding="utf-8") as f:
                for line in f:
                    name = line.strip()
                    if name:
                        self.__librarians.append(Librarian(name))
        except Exception as e:
            print(f"Ошибка загрузки librarians.txt: {e}")

    def save_data(self):
        self._save_books()
        self._save_users()
        self._save_librarians()
        print("Данные сохранены в файлы.")

    def _save_books(self):
        with open("books.txt", "w", encoding="utf-8") as f:
            for book in self.__books:
                f.write(f"{book.get_id()};{book.get_title()};{book.get_author()};{book.get_status()}\n")

    def _save_users(self):
        with open("users.txt", "w", encoding="utf-8") as f:
            for user in self.__users:
                borrowed_str = ",".join(map(str, user.borrowed_books))
                f.write(f"{user.name};{borrowed_str}\n")

    def _save_librarians(self):
        with open("librarians.txt", "w", encoding="utf-8") as f:
            for lib in self.__librarians:
                f.write(f"{lib.name}\n")

    def add_book(self, title, author):
        book = Book(self.__next_book_id, title, author)
        self.__books.append(book)
        self.__next_book_id += 1
        return book

    def remove_book(self, book_id):
        book = self.find_book_by_id(book_id)
        if not book:
            return False
        if book.get_status() == 'borrowed':
            return False  # нельзя удалить выданную книгу
        self.__books.remove(book)
        for user in self.__users:
            if book_id in user.borrowed_books:
                user.remove_borrowed_book(book_id)
        return True

    def find_book_by_id(self, book_id):
        for book in self.__books:
            if book.get_id() == book_id:
                return book
        return None

    def get_all_books(self):
        return self.__books.copy()

    def get_available_books(self):
        return [book for book in self.__books if book.get_status() == 'available']

    def register_user(self, name):
        user = User(name)
        self.__users.append(user)
        return user

    def find_user_by_name(self, name):
        for user in self.__users:
            if user.name == name:
                return user
        return None

    def get_all_users(self):
        return self.__users.copy()

    def find_librarian_by_name(self, name):
        for lib in self.__librarians:
            if lib.name == name:
                return lib
        return None

    def borrow_book(self, user, book_id):
        book = self.find_book_by_id(book_id)
        if not book:
            return False, "Книга с таким ID не найдена."
        if book.get_status() == 'borrowed':
            return False, "Книга уже выдана другому читателю."
    
        book.set_status('borrowed')
        user.add_borrowed_book(book_id)
        return True, f"Вы взяли книгу: {book.get_title()}"

    def return_book(self, user, book_id):
        if book_id not in user.borrowed_books:
            return False, "У вас нет книги с таким ID."
        book = self.find_book_by_id(book_id)
        if book:
            book.set_status('available')
        user.remove_borrowed_book(book_id)
        return True, "Книга возвращена. Спасибо!"

    def get_user_borrowed_books(self, user):
        result = []
        for book_id in user.borrowed_books:
            book = self.find_book_by_id(book_id)
            if book:
                result.append(book)
        return result


def main():
    library = Library()   
    
    while True:
        print("\n" + "="*50)
        print("          ДОБРО ПОЖАЛОВАТЬ В БИБЛИОТЕКУ")
        print("="*50)
        print("1. Войти как библиотекарь")
        print("2. Войти как читатель")
        print("3. Выйти из программы")
        role_choice = input("Выберите роль: ").strip()

        if role_choice == '1':
            name = input("Введите ваше имя (библиотекаря): ").strip()
            librarian = library.find_librarian_by_name(name)
            if not librarian:
                print("Библиотекарь с таким именем не найден.")
                continue
            librarian.interact(library)

        elif role_choice == '2':
            name = input("Введите ваше имя (читателя): ").strip()
            user = library.find_user_by_name(name)
            if not user:
                print("Читатель с таким именем не зарегистрирован.")
                continue
            user.interact(library)

        elif role_choice == '3':
            library.save_data()
            print("До свидания!")
            break
        else:
            print("Неверный выбор.")


if __name__ == "__main__":
    main()
