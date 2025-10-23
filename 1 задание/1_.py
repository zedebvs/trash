import json
import re
import hashlib
import os 

BD_NAME = 'user_bd.json'
PATTERN_PASSWORD = re.compile(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*#?&_])[A-Za-z\d@$!%*#?&_]{8,}$')
PATTERN_EMAIL = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
PATTERN_QUESTION = re.compile(r'^[A-Za-zа-яА-ЯёЁ\d? ]{2,}$')


def valid_password(passwd):
    if re.match(PATTERN_PASSWORD, passwd):return True

def valid_email(email):
    if re.match(PATTERN_EMAIL, email):return True

def valid_question(question):
    if re.match(PATTERN_QUESTION, question):return True

def hash_(string, salt):
    return hashlib.pbkdf2_hmac(hash_name='sha256',password = string, salt = salt, iterations = 100000 )

def load_users():
    with open(BD_NAME, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_users(users):
    with open(BD_NAME, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=4, ensure_ascii=False)


def new_user():
    print("Добавление пользователя")
    
    users = load_users()
    while True:
        email = str(input("Введите почту: "))
        
        if not valid_email(email):
            print("Введите корректную почту")
            continue
        
        if any(user['email'] == email for user in users):
            print("Пользователь с такой почтой уже существует. Попробуйте другую.")
            continue
        
        break
    
    while True:
        password = str(input("Введите пароль: "))
        
        if not valid_password(password):
            print("Ваш пароль не надежный! Повторите попытку")
            continue
        break
    
    secret_questions = {}
    
    while True:
        print("Добавление секретных вопросов |exit - выход|")
        question = str(input("Вопрос: "))
        
        if question == 'exit':
            break
        
        if valid_question(question):
            while True:
                answer = str(input("Ответ: "))
                if answer == 'exit':
                    break
                if not valid_question(answer):
                    print("Введите корректный ответ")
                    continue
                break
            salt = os.urandom(16)
            hash_answer = hash_(answer.encode('utf-8'), salt)
            priv_ans = hash_answer+salt
            secret_questions[question] = priv_ans.hex()
        else:
            print("Введите корректный вопрос")
            continue
        
    return email, password, secret_questions
    
def save_new_user(email, password, secret_questions):
    users = load_users()
    salt = os.urandom(16)
    hashed_password = hash_(password.encode('utf-8'), salt).hex()
    new_user_data = {
        "email": email,
        "password": hashed_password,
        "salt": salt.hex(),
        "secret_questions": secret_questions
    }
    
    users.append(new_user_data)
    with open(BD_NAME, 'w', encoding='utf-8') as f:
        save_users(users)
    print("[OK]")
            
        

def verify_user():
    print("Восстановление пароля")
    users = load_users()
    while True:
        email = str(input("Введите почту: "))
        if not valid_email(email):
            print("Введите корректную почту")
            continue

        found_user = None
        for user in users:
            if user['email'] == email:
                found_user = user
                break
        
        if found_user:
            while True: 
                question = str(input("Введите секретный вопрос: "))

                if valid_question(question) and question in found_user['secret_questions']:
                    attempts = 3
                    while attempts > 0:
                        answer = str(input("Введите секретный ответ: "))
                        if valid_question(answer):
                            
                            stored_data_hex = bytes.fromhex(found_user['secret_questions'][question])
                            stored_hash = stored_data_hex[:32] 
                            salt = stored_data_hex[32:]

                            input_hash = hash_(answer.encode('utf-8'), salt)
                            
                            if input_hash == stored_hash:
                                print("Проверка пройдена успешно!")
                                return users, email 
                            attempts -= 1
                            print(f"Неверный ответ. Осталось попыток: {attempts}")
                        else:
                            print("Введите корректный ответ")
                            attempts -= 1
                            continue
                    print("Попытки исчерпаны. Восстановление отменено")
                    return None
                else:
                    print("Такого секретного вопроса у пользователя нет. Попробуйте другой")
        else:
            print("Пользователь с такой почтой не найден")

def new_password():  
    try:
        verification_result = verify_user()
        if not verification_result:
            return None
        users, email = verification_result
    except Exception: 
        print("Восстановление отменено")
        return None

    for user in users:
        if user['email'] == email:
            found_user = user
            
            attempts = 3
            while attempts > 0:
                new_pass_str = str(input("Введите новый пароль: "))
                if not valid_password(new_pass_str):
                    attempts -= 1
                    print(f"Пароль не соответствует требованиям. Осталось попыток: {attempts}")
                new_salt = os.urandom(16)
                new_hashed_password = hash_(new_pass_str.encode('utf-8'), new_salt).hex()
                
                found_user['password'] = new_hashed_password
                found_user['salt'] = new_salt.hex()

                return users
            
            print("Попытки ввода нового пароля исчерпаны.")
            return None
    return None 

def task_1():
    print("""\n5. Задание на принцип "Конфиденциальность". Задание: Напишите функцию encrypt_caesar(text, shift), которая шифрует строку текста шифром Цезаря (каждый символ сдвигается на shift позиций в алфавите).""")
    def encrypt_caesar(string, shift):
        result = ""
        for i in range(len(string)):
            char = string[i]
            result += chr((ord(char) + shift) % 1114111)
        return result
    
    def decrypt_caesar(string, shift):
        result = ""
        for i in range(len(string)):
            char = string[i]
            result += chr((ord(char) - shift) % 1114111)
        return result
    
    string = str(input("Введите строку: "))
    shift = int(input("Введите сдвиг: "))
    encrypt_ = encrypt_caesar(string, shift)
    decrypt_ = decrypt_caesar(encrypt_, shift)
    
    print(f"Зашифрованная строка: {encrypt_}")
    print(f"Расшифрованная строка: {decrypt_}")
    return str(input())

def task_2():
    print('''\n6 Задание на принцип "Целостность". Задание: Напишите функцию calculate_hash(text), которая возвращает MD5-хэш переданной строки. Объясните, как хэш может помочь проверить целостность файла.''')
    def calculate_hash(text):
        byte_text = text.encode('utf-8')
        md5_hash = hashlib.md5(byte_text).hexdigest()
        return md5_hash
    
    text = str(input("Введите строку: "))
    text_hash = calculate_hash(text)
    print(f'Хэш строки: {text_hash}')
    text_2 = str(input("Введите строку для проверки: "))
    text_2_hash = calculate_hash(text_2)
    
    if text_hash == text_2_hash:
        print("Целостность файла подтверждена!")
    else:
        print("Целостность нарушена!")
    return str(input())

def task_3():
    print("""\n10. Задание на уязвимость: Переполнение буфера (логическая модель). Задание: Напишите функцию add_to_fixed_list(item, list_size=5), которая добавляет элемент в список. Если список превышает list_size, напечатайте "Buffer overflow simulated!" и не добавляйте элемент.""")
    def add_to_fixed_list(item, list_size=5):
        
        if len(FIXED_LIST) < list_size:
            FIXED_LIST.append(item)
        else:
            print("Buffer overflow simulated!")
            return False
        return FIXED_LIST
    
    FIXED_LIST = []
    
    while True:
        item = str(input("Введите элемент: "))
        fixed_list_ = add_to_fixed_list(item)
        if fixed_list_ is False:
            break
        FIXED_LIST = fixed_list_
        
    print(FIXED_LIST)
    return str(input())

def task_4():
    print("""\n23. Задание на принцип: Шифрование. Задание: Используя библиотеку cryptography, зашифруйте и расшифруйте строку с помощью симметричного алгоритма Fernet.""")
    from cryptography.fernet import Fernet
    
    key = Fernet.generate_key()
    fernet = Fernet(key)
    
    def encrypt(string):
        return fernet.encrypt(string.encode('utf-8'))
    
    def decrypt(string):
        return fernet.decrypt(string).decode('utf-8')
    
    string = str(input("Введите строку: "))
    encrypt_ = encrypt(string)
    decrypt_ = decrypt(encrypt_)
    print(f"Зашифрованная строка: {encrypt_}")
    print(f"Расшифрованная строка: {decrypt_}")
    return str(input())

def task_5():
    print("""\n27. Задание на защиту: Валидация длины ввода. Задание: Напишите функцию accept_comment(comment), которая принимает комментарий длиной не более 1000 символов. Если длина превышена, обрежьте строку и добавьте многоточие "...".""")
    
    def accept_comment(comment):
        
        MAX_SIZE = 12
        
        if len(comment) > MAX_SIZE:
            comment = comment[:MAX_SIZE] + "..."
        return comment
    
    comment = str(input("Введите комментарий: "))
    print(accept_comment(comment))
    
    return str(input())

def main():
    #create_bd()
    while True:
        choice = str(input("1 - добавление пользователя\n2 - Восстановление пароля\n3 - Остальные задания\n4 - Выход\n"))
        if choice == '1':
            email, password, secret_questions = new_user()
            save_new_user(email, password, secret_questions)
        elif choice == '2':
            updated_users = new_password()
            if updated_users:
                save_users(updated_users)
                print("Пароль успешно изменен!")
        elif choice == '3':
            while True:
                if  task_1() == 'ok':
                    break
            while True:
                if  task_2() == 'ok':
                    break
            while True:
                if  task_3() == 'ok':
                    break
            while True:
                if  task_4() == 'ok':
                    break
            while True:
                if  task_5() == 'ok':
                    break
        else:
            break
if __name__ == '__main__':
    main()