from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all headers
)

# connection = psycopg2.connect(
#     host = 'localhost',
#     port = '5432',
#     database = 'postgres',
#     user = 'postgres',
#     password = 'postgres'
# )

connection = psycopg2.connect(os.getenv('DATABASE_URL'))

class Student(BaseModel):          #it is not normal class it was inherite with basemodel
    id : int = None                 # id gets value in form of int and by defult value none
    name : str = None
    course : str = None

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

# partial update
@app.patch('/students/{id}')
def partial_update(id:int,student:Student):
    cursor = connection.cursor()
    if(student.id != None):
        cursor.execute('UPDATE students SET id=%s WHERE id=%s',(student.id,id))
    if(student.name != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s',(student.name,id))
    if(student.course != None):
            cursor.execute('UPDATE students SET course=%s WHERE id=%s',(student.course,id))
    if(cursor.rowcount==0):
            cursor.close()
            raise HTTPException(status_code=404, detail='ID does not exist')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200,detail='Record Updated Successfully!')

# Delete the row
@app.delete('/students/{id}')
def delete_record(id: int):
    cursor = connection.cursor()
    cursor.execute('DELETE FROM students WHERE id=%s',(id,))
    if(cursor.rowcount==0):
        cursor.close()
        raise HTTPException(status_code=404, detail='ID does not exist')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200,detail='Record Updated Successfully!')