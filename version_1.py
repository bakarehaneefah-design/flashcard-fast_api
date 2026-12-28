import random
from fastapi import FastAPI
from pydantic import BaseModel # pydantic is for structure of m
class FlashCards(BaseModel):
     topic : str
     question : str
     answer : str
import psycopg
from psycopg.rows import dict_row
def get_connection():
    return psycopg.connect(
        dbname="FLASHCARDS",      # the database name you created in pgAdmin
        user="postgres",            # usually 'postgres' unless you created another user
        password="your_password",   # your pgAdmin/PostgreSQL password
        host="localhost",
        port="5432",
        row_factory=dict_row        # returns rows as dictionaries instead of tuples!
    )
app = FastAPI()
@app.post("/items/")
def create_card(flashCards:FlashCards, is_answered: bool = False, extra_fields: str | None = None, ):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO flash_cards(topic, question, answer) VALUES(%s, %s, %s) returning item_id;", (flashCards.topic, flashCards.question, flashCards.answer))
            flash_cards = cur.fetchall()
            return flash_cards


# noinspection PyShadowingNames
@app.post("/items/bulk")
# it has a different endpoint from the original so it will not overshadow
def bulk_create(flashCards:list[FlashCards], is_answered: bool = False, extra_fields: str | None = None, ):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO flash_cards(topic, question, answer) VALUES(%s, %s, %s);",[(Card.topic, Card.question, Card.answer) for Card in flashCards])

@app.put("/items/{item_id}")
def update_card(item_id: int, flashCards:FlashCards,  is_answered: bool = False, extra_fields:str | None=None, ):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE flash_cards SET topic = %s, question = %s, answer = %s WHERE item_id = %s RETURNING item_id;", (flashCards.topic,flashCards.question, flashCards.answer, item_id))
            # we put where item_id cuz we have to work with specific item id
            flash_cards = cur.fetchall()
            return flash_cards

@app.get("/items/")
def read_items():
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM flash_cards;")
                flash_cards = cur.fetchall()
                return flash_cards


@app.delete("/items/{item_id}")
def delete_card(item_id: int):
    with get_connection as conn:
      with  conn.cursor() as cur:
          cur.execute("DELETE FROM flash_cards WHERE item_id = %s returning item_id;", (item_id,))
          flash_cards = cur.fetchall()
          return flash_cards
@app.delete("/items/bulk_del")
def bulk_delete(item_id:list[int]):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany("DELETE FROM flash_cards WHERE item_id = ANY(%s) RETURNING item_id;", (item_id,))
@app.patch("/items/{item_id}")
def partial_update(item_id:int, flashCards:FlashCards):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE FROM flash_cards SET topic = %s, question = %s,answer = %s WHERE item_id = %s", (flashCards.topic, flashCards.question, flashCards.answer, item_id))
            flash_cards = cur.fetchall()
            return flash_cards
choice = input("1.=========STUDY MODE========== \n2.============QUIZ MODE============:")
if choice == "2":
 # I have to open another connection cuz the context manager closes the connection after every try, so i have to open it anytime i want to use the datbases
  with get_connection() as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM flash_cards")
        flash_cards = cur.fetchall()
        for flash in flash_cards:
        # flash is a dict, we cant say like random. choice apple
         randomm = random.choice(flash_cards)
         ques= (randomm["question"])
         print(ques)
         attempt = input("TELL ME WHAT THE ANSWER TO THIS IS?")
         tries = 0
         while attempt != randomm["answer"] and tries != 3:
            print("WRONG ATTEMPT, TRY AGAIN!!")
            tries += 1
            attempt = input("TELL ME WHAT THE ANSWER TO THIS IS?")
            if attempt == randomm["answer"]:
                print("you got itttt")
                break
            if tries == 3:
                print(f"YOU GOT IT WRONG, the answer is {randomm['answer']} ")
                break
elif choice == "1":
 with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM flash_cards")
            flash_cards = cur.fetchall()
            for flash in flash_cards:
                randomm = random.choice(flash_cards)
                print(randomm["question"])
                print(f"THE ANSWER IS: {randomm['answer']}")
                master = input(f"HAVE YOU MASTERED IT?")
                while master == "no":
                    print(randomm["question"])
                    print(f"TAKE NOTE, THE ANSWER IS: {randomm['answer']}")
                    master = input(f"HAVE YOU MASTERED IT?")
                    if master != "no":
                     print(f"YIPPEEE, LETS GO TO THE NEXT QUESTION")
                     break
else:
    print("INVALID CHOICE")


