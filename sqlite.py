import sqlite3

## connect to sqlite3
connection = sqlite3.connect('student.db')

## create a cursor object to insert record, create table
cursor = connection.cursor()

## create the table
create_table = """
CREATE TABLE STUDENT (
    NAME VARCHAR(25),
    CLASS VARCHAR(25),
    SECTION VARCHAR(25),
    MARKS INT
);
"""
cursor.execute(create_table)

## Insert some more records
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('John', '10', 'A', 85)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Jane', '10', 'B', 90)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Doe', '11', 'A', 75)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Alice', '11', 'B', 95)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Bob', '12', 'A', 80)")
cursor.execute("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Charlie', '12', 'B', 88)")

## Display all the records
print("The inserted records are")
data = cursor.execute("SELECT * FROM STUDENT").fetchall()
for row in data:
    print(row)

## Commit the changes and close the connection
connection.commit()
connection.close()
