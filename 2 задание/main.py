import os
import asyncpg
from urllib.parse import urlparse
import asyncio
import socket
import ipaddress
import requests

def process_user_data(user_id, data):
 # Уязвимость: SQL-инъекция
 query = f"UPDATE users SET data = '{data}' WHERE id = {user_id}"
 # ... выполнение запроса ...
def download_file(url):
 # Уязвимость: небезопасные внешние данные
 os.system(f"wget {url}")
 
DB_URL='postgresql+asyncpg://postgres:pass@localhost:5432/db_name'
parsed_url = urlparse(DB_URL)

db_user = parsed_url.username
db_password = parsed_url.password
db_host = parsed_url.hostname
db_port = parsed_url.port
db_name = parsed_url.path.lstrip('/')
print(f'Пользователь базы данных: {db_user}\nПароль: {db_password}\nIP: {db_host}\nПорт: {db_port}\nИмя базы данных: {db_name}')

#1 Вариант - параметризованные запросы
#2 Вариант - ORM 

async def conn():
    try:
        conn = await asyncpg.connect(user=db_user, password=db_password, host=db_host, port=db_port, database=db_name)
        print(f"Подключено к базе данных {db_name}")
        print(f"Версия постгрес: {await conn.fetchval('SELECT version()')}")
        await conn.close()
    except Exception as e:
        print(f"Ошибка подключения: {e}")

async def conn_2(query, *args):
    try:
        conn = await asyncpg.connect(user=db_user, password=db_password, host=db_host, port=db_port, database=db_name)
        await conn.execute(query, *args) # conn.exeecute(query, data, user_id)
        await conn.close()
    except Exception as e:
        print(f"Ошибка подключения: {e}")

#asyncio.run(conn())


query = "UPDATE users SET data = $1 WHERE id = $2"
data = 'data'
user_id = 1

#asyncio.run(conn_2(query, data, user_id))



#############################################################################

def is_internal_ip(ip_str):
    try:
        ip = ipaddress.ip_address(ip_str)
        return ip.is_private or ip.is_loopback
    except ValueError:
        return True

def safe_download_file(url: str, save_path: str):
    try:
        parsed_url = urlparse(url)

        if parsed_url.scheme not in ['http', 'https']:
            print(f"Ошибка: Запрещенный протокол '{parsed_url.scheme}'")
            return

        if not parsed_url.hostname:
            print("Ошибка: URL не содержит имени хоста.")
            return

        try:
            ip_addr = socket.gethostbyname(parsed_url.hostname)
            if is_internal_ip(ip_addr):
                print(f"Ошибка: Попытка доступа к внутреннему ресурсу {parsed_url.hostname} ({ip_addr})")
                return
        except socket.gaierror:
            print(f"Ошибка: Не удалось определить IP-адрес для хоста {parsed_url.hostname}")
            return

        print(f"URL прошел проверку. Начинаю скачивание с {url}...")
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status() 

        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Файл успешно сохранен в {save_path}")

    except requests.RequestException as e:
        print(f"Ошибка при скачивании файла: {e}")
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")

url = str(input("Введите URL для скачивания: "))
save_path = str(input("Введите путь для сохранения файла: "))

safe_download_file(url, save_path)