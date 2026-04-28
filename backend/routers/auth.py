"""TradeMark Shield — Auth Router v2 — with forgot password, format validation"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import hashlib, json, os, time, re

router = APIRouter()
USERS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "users.json")

def load():
    if not os.path.exists(USERS_FILE):
        d = {"users":[{"badge_id":"MGR-2026-GLB-047","password":hashlib.sha256("demo1234".encode()).hexdigest(),"full_name":"Arjun Kumar","email":"arjun.kumar@cbic.gov.in","rank":"Logistics Planner","port":"Nhava Sheva Port, Mumbai","country":"India","department":"Global Supply Chain Control Tower","years_exp":8,"personal_phone":"9876543210","security_question":"What was the name of your first posting station?","security_answer":hashlib.sha256("mumbai".lower().encode()).hexdigest()}]}
        os.makedirs(os.path.dirname(USERS_FILE),exist_ok=True)
        with open(USERS_FILE,"w") as f: json.dump(d,f,indent=2)
    with open(USERS_FILE) as f: return json.load(f)

def save(d):
    with open(USERS_FILE,"w") as f: json.dump(d,f,indent=2)

class LoginReq(BaseModel):
    badge_id: str; password: str

class ResetReq(BaseModel):
    badge_id: str; security_answer: str; new_password: str

class RegisterReq(BaseModel):
    step1: dict; step2: dict; step3: dict

@router.post("/login")
def login(r: LoginReq):
    db=load(); ph=hashlib.sha256(r.password.encode()).hexdigest()
    u=next((u for u in db["users"] if u["badge_id"].upper()==r.badge_id.upper() and u["password"]==ph),None)
    if not u: raise HTTPException(401,"Invalid Badge ID or password")
    return {"success":True,"token":hashlib.sha256(f"{r.badge_id}{time.time()}".encode()).hexdigest(),
            "officer":{"badge_id":u["badge_id"],"full_name":u["full_name"],"rank":u["rank"],"port":u.get("port",""),"department":u.get("department",""),"country":u.get("country","India")}}

@router.post("/reset-password")
def reset_password(r: ResetReq):
    db=load()
    u=next((u for u in db["users"] if u["badge_id"].upper()==r.badge_id.upper()),None)
    if not u: raise HTTPException(404,"Badge ID not found")
    ans_hash=hashlib.sha256(r.security_answer.lower().strip().encode()).hexdigest()
    if u.get("security_answer","")!=ans_hash: raise HTTPException(400,"Incorrect security answer")
    if len(r.new_password)<8: raise HTTPException(400,"Password must be at least 8 characters")
    u["password"]=hashlib.sha256(r.new_password.encode()).hexdigest()
    save(db)
    return {"success":True,"message":"Password reset successfully"}

@router.post("/register")
def register(r: RegisterReq):
    db=load(); s1=r.step1; s2=r.step2; s3=r.step3
    bid=s2.get("badge_id","").upper()
    if not bid: raise HTTPException(400,"Badge ID required")
    phone=s1.get("personal_phone","").replace(" ","").replace("-","").replace("+91","")
    if len(phone)!=10 or not phone.isdigit(): raise HTTPException(400,"Phone number must be exactly 10 digits")
    if any(u["badge_id"].upper()==bid for u in db["users"]): raise HTTPException(400,"Badge ID already registered")
    pw=s3.get("password","")
    if len(pw)<8: raise HTTPException(400,"Password minimum 8 characters")
    if not re.search(r'[A-Z]',pw): raise HTTPException(400,"Password must contain uppercase letter")
    if not re.search(r'[0-9]',pw): raise HTTPException(400,"Password must contain number")
    nu={"badge_id":bid,"password":hashlib.sha256(pw.encode()).hexdigest(),
        "full_name":s1.get("full_name",""),"date_of_birth":s1.get("date_of_birth",""),
        "gender":s1.get("gender",""),"personal_email":s1.get("personal_email",""),
        "personal_phone":phone,"email":s2.get("work_email",""),"rank":s2.get("rank",""),
        "department":s2.get("department",""),"port":s2.get("port",""),"country":s2.get("country","India"),
        "work_phone":s2.get("work_phone",""),"years_exp":int(s2.get("years_exp",0) or 0),
        "supervisor_name":s2.get("supervisor_name",""),"security_question":s3.get("security_question",""),
        "security_answer":hashlib.sha256((s3.get("security_answer","")).lower().encode()).hexdigest(),
        "email_alerts":s3.get("email_alerts",True),"status":"pending","created_at":time.strftime("%Y-%m-%dT%H:%M:%SZ")}
    db["users"].append(nu); save(db)
    return {"success":True,"message":"Account created. Pending verification.","badge_id":bid,"full_name":s1.get("full_name","")}
