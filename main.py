from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel

app = FastAPI()

connection = psycopg2.connect(
    host = 'localhost',
    port = '5432',
    database = 'postgres',
    user = 'postgres',
    password = 'postgres'
)

class Student(BaseModel):          #it is not normal class it was inherite with basemodel
    id : int
    name : str
    course : str

#get all students
@app.get('/students')
def get_all_students():
    cursor = connection.cursor()    # cursor is used to execute the query
    cursor.execute('SELECT *FROM students')
    rows = cursor.fetchall()
    result = []
    for row in rows:
        result.append({
            'id' : row[0],
            'name' : row[1],
            'course' : row[2]
        })
    cursor.close()
    return result

# get single student
@app.get('/students/{id}')   #app endpoint always remain same change perameter
def get_single_student(id : int):      # if id is string it cannot crash the server ,print error or convert into int
    try:
        cursor = connection.cursor()
        cursor.execute('SELECT *FROM students WHERE id=%s', (id,))
        row = cursor.fetchone()
        cursor.close()
        return {
            'id' : row[0],
            'name' : row[1],
            'course' : row[2]
            }
    except:
        raise HTTPException(status_code=404, detail='ID Not Found')  #key perameter

# create student record

@app.post('/students')
def create_student_record(student: Student):     #data validation student: Student (it is object of Student class)
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students VALUES (%s, %s, %s)',(student.id,student.name,student.course))
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail='Student Record Successfully Created!')
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail='ID is already Exist')

# Update Student Record
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    try:
        cursor=connection.cursor()
        cursor.execute('UPDATE students SET id=%s, name=%s, course=%s WHERE id=%s',(student.id, student.name,student.course,id))
        if(cursor.rowcount==0):
            cursor.close()
            raise HTTPException(status_code=404, detail='ID does not exist')
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200,detail='Record Updated Successfully!')
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=404,detail='New ID Already Present')

