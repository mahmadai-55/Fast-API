from fastapi import FastAPI,Path,HTTPException,Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal

import json

app = FastAPI()

class Patient(BaseModel):
    id:Annotated[str, Field(..., description="Patient ID", example="P001")]
    name:Annotated[str, Field(..., description="Patient Name")]
    city:Annotated[str, Field(..., description="Patient City")]
    age:Annotated[int, Field(..., gt=0, lt=120, description="Patient Age")]
    gender:Annotated[Literal["Male", "Female"], Field(..., description="Patient Gender")]
    height:Annotated[float, Field(..., gt=0, description="Patient Height in meters")]
    weight:Annotated[float, Field(..., gt=0, description="Patient Weight in kilograms")]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi=round(self.weight / (self.height ** 2), 2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str:
        bmi=self.bmi
        if bmi < 18.5:
            return "Underweight"
        elif 18.5 <= bmi < 24.9:
            return "Normal weight"
        elif 25 <= bmi < 29.9:
            return "Overweight"
        else:
            return "Obesity"
def load_data():
    with open("patients.json","r") as f:
        data = json.load(f)
    return data
def save_data(data1):
    with open("patients.json","w") as f:
        json.dump(data1,f)
@app.post("/create")
def create_patient(patient: Patient):

    data1=load_data()

    if patient.id in data1:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")

    data1[patient.id]=patient.model_dump(exclude=['id'])
    save_data(data1)

    return JSONResponse(content={"message": "Patient created successfully"}, status_code=201)


