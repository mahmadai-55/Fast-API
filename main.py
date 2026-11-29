from fastapi import FastAPI,Path,HTTPException,Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional
import json
def load_data():
    with open("patients.json","r") as f:
        data = json.load(f)
    return data
def save_data(data1):
    with open("patients.json","w") as f:
        json.dump(data1,f)
app = FastAPI()
@app.get("/")
def hello_world():
    return {"message": "patient management system API"}

@app.get("/about")
def about():
    return {"message": "A fully functional patient management system API built with FastAPI."}

@app.get("/view")
def view_patients():
    data = load_data()
    return data

@app.get("/patient/{patient_id}")
def get_patient(patient_id: str=Path(..., description="The ID of the patient to retrieve",example='P001')):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    else:
        raise HTTPException(status_code=404, detail="Patient not found")

@app.get("/sort")
def sort_patients(sort_by: str=Query(...,description="sort on the basis of height,weight,bmi"),order: str=Query("asc",description="order of sorting asc or dsc")):
    valid_fields = ["height", "weight", "bmi"]
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field. Valid fields are: {valid_fields}")
    if order not in ["asc", "dsc"]:
        raise HTTPException(status_code=400, detail="Invalid order. Valid orders are: 'asc' or 'dsc'")
    
    data=load_data()
    sort_order=True if order=="dsc" else False

    sorted_data=sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)
    return  sorted_data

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

@app.post("/create")
def create_patient(patient: Patient):

    data1=load_data()

    if patient.id in data1:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")

    data1[patient.id]=patient.model_dump(exclude=['id'])
    save_data(data1)

    return JSONResponse(content={"message": "Patient created successfully"}, status_code=201)

class Patientupdate(BaseModel):
    name:Annotated[Optional[str], Field(default=None, description="Patient Name")]
    city:Annotated[Optional[str], Field(default=None, description="Patient City")]
    age:Annotated[Optional[int], Field( gt=0, lt=120, default=None)]
    gender:Annotated[Optional[Literal["Male", "Female"]], Field(default=None, description="Patient Gender")]
    height:Annotated[Optional[float], Field(default=None, gt=0, description="Patient Height in meters")]
    weight:Annotated[Optional[float], Field(default=None, gt=0, description="Patient Weight in kilograms")]

@app.put("/edit/{patient_id}")
def update_patient(patient_id: str, patient_update: Patientupdate):
    data1 = load_data()

    if patient_id not in data1:
        raise HTTPException(status_code=404, detail="Patient not found")

    existing_patient = data1[patient_id]

    
    patient_update_info=patient_update.model_dump(exclude_unset=True)
    for key, value in patient_update_info.items():
        
        existing_patient[key] = value

    existing_patient['id'] = patient_id
    patient_pydantic_obj=Patient(**existing_patient)
    existing_patient=patient_pydantic_obj.model_dump(exclude=['id'])
    data1[patient_id] = existing_patient
    save_data(data1)

    return JSONResponse(content={"message": "Patient updated successfully"}, status_code=200)

@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    data1 = load_data()

    if patient_id not in data1:
        raise HTTPException(status_code=404, detail="Patient not found")

    del data1[patient_id]
    save_data(data1)

    return JSONResponse(content={"message": "Patient deleted successfully"}, status_code=200)