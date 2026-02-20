import pymysql
import sys

def get_db():
    return pymysql.connect(
        host='srv1026.hstgr.io',
        user='u882087401_proteg_db',
        password='8KuyHki/',
        database='u882087401_proteg_db',
        port=3306,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

def inspect_table(table_name):
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            # Get columns
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            
            # Get Create Table
            cursor.execute(f"SHOW CREATE TABLE {table_name}")
            create_stmt = cursor.fetchone()
            
            # Get sample data
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
            sample = cursor.fetchall()
            
            return {
                "columns": columns,
                "create": create_stmt,
                "sample": sample
            }
    finally:
        conn.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python inspect.py <table_name>")
        sys.exit(1)
    
    res = inspect_table(sys.argv[1])
    import json
    print(json.dumps(res, indent=2, default=str))
