# config.py

# Настройки подключения на докера
config = {
    'user': 'root',
    'password': 'root_password',
    'host': 'db',  # имя сервиса из docker-compose.yml
    'database': 'student_db',
    'raise_on_warnings': True,
    'charset': 'utf8mb4'
}

# Настройки подключения на локально
# config = {
#     'user': 'root',
#     'password': 'root_password',
#     'host': 'localhost',  
#     'database': 'student_db',
#     'port': 3306,
#     'charset': 'utf8mb4',
#     'use_unicode': True,
#     'auth_plugin': 'mysql_native_password'
# }