import psycopg2

connection = None
cursor = None

try:
    connection = psycopg2.connect(
        host="localhost",
        port="5435",              
        user="postgres",
        password="student",       
        database="student_task"   
    )
    print("Подключение к базе данных прошло успешно!")

    cursor = connection.cursor()

    cursor.execute("SELECT id, name, category FROM products;")

    products = cursor.fetchall()

    print("\nСписок товаров:")
    for product in products:
        print(f"ID: {product[0]}, Название: {product[1]}, Категория: {product[2]}")

except Exception as error:
    print(f"Ошибка при работе с базой данных: {error}")

finally:
    if cursor is not None:
        cursor.close()
    if connection is not None:
        connection.close()
    print("\nСоединение закрыто.")
