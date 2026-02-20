import pymysql
import sys

try:
    connection = pymysql.connect(
        host='srv1026.hstgr.io',
        user='u882087401_proteg_db',
        password='8KuyHki/',
        database='u882087401_proteg_db',
        port=3306,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
    with connection.cursor() as cursor:
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print("Tablas encontradas:")
        for table in tables:
            print(f"- {list(table.values())[0]}")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
finally:
    if 'connection' in locals():
        connection.close()
