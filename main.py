from fastapi import FastAPI, HTTPException
from pydantic import BaseModel # pydantic is for structure of m
class FlashCards(BaseModel):
     topic : str
     question : str
     answer : str
flash_cards = {
    1: {"topic": "systems,", "question": "what is a system software called?", "answer": "it helps assist on carrying information"},
    2: {"topic": "history of computers", "question": "what year was ENIAC created", "answer": "1949"},
    3: {"topic": "types of processors", "question": "what is the processor after integrated circuits", "answer": "microprocessors"}
}
app = FastAPI()
@app.post("/items/")
async def create_card(flashCards:FlashCards, is_answered: bool = False, extra_fields: str | None = None, ):
    result = {"cards": flashCards.model_dump(), "is_answered": is_answered}
    if extra_fields:
        result.update({"extra_fields": extra_fields})
    if len((flash_cards.keys())) == 0:
        incoming_result = 1
    else:
        incoming_result = max(flash_cards.keys()) + 1
    flash_cards.update({incoming_result: flashCards.model_dump()})
    return result, flashCards.model_dump()



@app.put("/items/{item_id}")
async def update_card(item_id: int, flashCards:FlashCards,  is_answered: bool = False, extra_fields:str | None=None, ):
    if item_id not in flash_cards:
        raise HTTPException(status_code=404, detail="Item not found")
    flash_cards[item_id] = flashCards.model_dump()
    return {"is_answered" : is_answered,"extra_fields": extra_fields,  **flashCards.model_dump()}

@app.get("/items/")
async def read_items():
 return flash_cards
@app.delete("/items/{item_id}")
async def delete_card(item_id: int):
    if item_id not in flash_cards:
        raise HTTPException(status_code=404, detail="Item not found, this id doesnt exist")
    del flash_cards[item_id]
    return flash_cards
@app.patch("/items/{item_id}")
async def partial_update(item_id:int, flashCards:FlashCards):
    if item_id not in flash_cards:
        raise HTTPException(status_code=404, detail="Item not found")
    flash_cards[item_id] = flashCards.model_dump()
    return flash_cards