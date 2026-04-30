from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import date, time, datetime
from typing import List

from database import engine, get_db, Base
from models import Interaction, HCP, MaterialShared, SampleDistributed, Product
from schemas import (
    InteractionCreate, InteractionUpdate, InteractionResponse,
    HCPCreate, HCPResponse,
    ChatMessage, ChatResponse,
    MaterialSharedSchema, SampleDistributedSchema,
)
from agent import run_agent

app = FastAPI(title="AI-First CRM - HCP Module", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    if db.query(HCP).count() == 0:
        seed_data(db)
    db.close()


def seed_data(db: Session):
    hcps = [
        HCP(name="Dr. Sharma", specialty="Oncology", institution="Apollo Hospital"),
        HCP(name="Dr. Smith", specialty="Cardiology", institution="City Medical Center"),
        HCP(name="Dr. Patel", specialty="Neurology", institution="NeuroLife Clinic"),
        HCP(name="Dr. Johnson", specialty="Dermatology", institution="SkinCare Associates"),
        HCP(name="Dr. Williams", specialty="Pediatrics", institution="Children's Health Center"),
    ]
    db.add_all(hcps)

    products = [
        Product(name="OncoBoost", category="Oncology", description="Phase III cancer treatment"),
        Product(name="CardioShield", category="Cardiology", description="Heart disease prevention"),
        Product(name="NeuroCalm", category="Neurology", description="Neural pathway treatment"),
        Product(name="DermaClear", category="Dermatology", description="Skin condition treatment"),
        Product(name="PediaGrow", category="Pediatrics", description="Pediatric growth supplement"),
    ]
    db.add_all(products)
    db.commit()


# ─── HCP Endpoints ────────────────────────────────────────────

@app.get("/api/hcps", response_model=List[HCPResponse])
def get_hcps(search: str = "", db: Session = Depends(get_db)):
    query = db.query(HCP)
    if search:
        query = query.filter(HCP.name.ilike(f"%{search}%"))
    return query.all()


@app.post("/api/hcps", response_model=HCPResponse)
def create_hcp(hcp: HCPCreate, db: Session = Depends(get_db)):
    db_hcp = HCP(**hcp.model_dump())
    db.add(db_hcp)
    db.commit()
    db.refresh(db_hcp)
    return db_hcp


# ─── Interaction Endpoints ─────────────────────────────────────

@app.get("/api/interactions", response_model=List[InteractionResponse])
def get_interactions(db: Session = Depends(get_db)):
    interactions = db.query(Interaction).order_by(Interaction.created_at.desc()).all()
    results = []
    for inter in interactions:
        materials = [MaterialSharedSchema(material_name=m.material_name, material_type=m.material_type)
                     for m in inter.materials]
        samples = [SampleDistributedSchema(sample_name=s.sample_name, quantity=s.quantity)
                   for s in inter.samples]
        results.append(InteractionResponse(
            id=inter.id,
            hcp_name=inter.hcp_name,
            interaction_type=inter.interaction_type,
            interaction_date=inter.interaction_date,
            interaction_time=inter.interaction_time,
            attendees=inter.attendees,
            topics_discussed=inter.topics_discussed,
            sentiment=inter.sentiment,
            outcomes=inter.outcomes,
            follow_up_actions=inter.follow_up_actions,
            ai_summary=inter.ai_summary,
            ai_suggested_followups=inter.ai_suggested_followups,
            materials=materials,
            samples=samples,
        ))
    return results


@app.get("/api/interactions/{interaction_id}", response_model=InteractionResponse)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    materials = [MaterialSharedSchema(material_name=m.material_name, material_type=m.material_type)
                 for m in interaction.materials]
    samples = [SampleDistributedSchema(sample_name=s.sample_name, quantity=s.quantity)
               for s in interaction.samples]
    return InteractionResponse(
        id=interaction.id,
        hcp_name=interaction.hcp_name,
        interaction_type=interaction.interaction_type,
        interaction_date=interaction.interaction_date,
        interaction_time=interaction.interaction_time,
        attendees=interaction.attendees,
        topics_discussed=interaction.topics_discussed,
        sentiment=interaction.sentiment,
        outcomes=interaction.outcomes,
        follow_up_actions=interaction.follow_up_actions,
        ai_summary=interaction.ai_summary,
        ai_suggested_followups=interaction.ai_suggested_followups,
        materials=materials,
        samples=samples,
    )


@app.post("/api/interactions", response_model=InteractionResponse)
def create_interaction(data: InteractionCreate, db: Session = Depends(get_db)):
    interaction = Interaction(
        hcp_name=data.hcp_name,
        interaction_type=data.interaction_type,
        interaction_date=data.interaction_date,
        interaction_time=data.interaction_time,
        attendees=data.attendees,
        topics_discussed=data.topics_discussed,
        sentiment=data.sentiment,
        outcomes=data.outcomes,
        follow_up_actions=data.follow_up_actions,
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    for mat in (data.materials or []):
        db.add(MaterialShared(interaction_id=interaction.id, material_name=mat.material_name, material_type=mat.material_type))
    for smp in (data.samples or []):
        db.add(SampleDistributed(interaction_id=interaction.id, sample_name=smp.sample_name, quantity=smp.quantity))
    db.commit()
    db.refresh(interaction)

    return InteractionResponse(
        id=interaction.id,
        hcp_name=interaction.hcp_name,
        interaction_type=interaction.interaction_type,
        interaction_date=interaction.interaction_date,
        interaction_time=interaction.interaction_time,
        attendees=interaction.attendees,
        topics_discussed=interaction.topics_discussed,
        sentiment=interaction.sentiment,
        outcomes=interaction.outcomes,
        follow_up_actions=interaction.follow_up_actions,
        ai_summary=interaction.ai_summary,
        ai_suggested_followups=interaction.ai_suggested_followups,
        materials=[MaterialSharedSchema(material_name=m.material_name, material_type=m.material_type) for m in interaction.materials],
        samples=[SampleDistributedSchema(sample_name=s.sample_name, quantity=s.quantity) for s in interaction.samples],
    )


@app.put("/api/interactions/{interaction_id}", response_model=InteractionResponse)
def update_interaction(interaction_id: int, data: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if value is not None:
            setattr(interaction, key, value)

    db.commit()
    db.refresh(interaction)
    return InteractionResponse(
        id=interaction.id,
        hcp_name=interaction.hcp_name,
        interaction_type=interaction.interaction_type,
        interaction_date=interaction.interaction_date,
        interaction_time=interaction.interaction_time,
        attendees=interaction.attendees,
        topics_discussed=interaction.topics_discussed,
        sentiment=interaction.sentiment,
        outcomes=interaction.outcomes,
        follow_up_actions=interaction.follow_up_actions,
        ai_summary=interaction.ai_summary,
        ai_suggested_followups=interaction.ai_suggested_followups,
        materials=[MaterialSharedSchema(material_name=m.material_name, material_type=m.material_type) for m in interaction.materials],
        samples=[SampleDistributedSchema(sample_name=s.sample_name, quantity=s.quantity) for s in interaction.samples],
    )


@app.delete("/api/interactions/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()
    return {"status": "success", "message": f"Interaction {interaction_id} deleted."}


# ─── Products Endpoint ─────────────────────────────────────────

@app.get("/api/products")
def get_products(search: str = "", db: Session = Depends(get_db)):
    query = db.query(Product)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    return query.all()


# ─── AI Chat Endpoint ──────────────────────────────────────────

@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_agent(data: ChatMessage):
    result = await run_agent(data.message)
    return ChatResponse(
        response=result["response"],
        interaction_data=result.get("interaction_data"),
        action=result.get("action"),
    )


@app.post("/api/chat/history", response_model=ChatResponse)
async def chat_with_history(data: dict):
    message = data.get("message", "")
    history = data.get("history", [])
    result = await run_agent(message, chat_history=history)
    return ChatResponse(
        response=result["response"],
        interaction_data=result.get("interaction_data"),
        action=result.get("action"),
    )


# ─── Health Check ──────────────────────────────────────────────

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}
