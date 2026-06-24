from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_government_schemes(
    request: Request,
    db: Session,
):

    query = db.query(models.GovernmentSchemes)

    government_schemes_all = query.all()
    government_schemes_all = (
        [new_data.to_dict() for new_data in government_schemes_all]
        if government_schemes_all
        else government_schemes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"government_schemes_all": government_schemes_all},
    }
    return res


async def get_irrigation_schedules(
    request: Request,
    db: Session,
):

    query = db.query(models.IrrigationSchedules)

    irrigation_schedules_all = query.all()
    irrigation_schedules_all = (
        [new_data.to_dict() for new_data in irrigation_schedules_all]
        if irrigation_schedules_all
        else irrigation_schedules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"irrigation_schedules_all": irrigation_schedules_all},
    }
    return res


async def get_irrigation_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IrrigationSchedules)
    query = query.filter(and_(models.IrrigationSchedules.id == id))

    irrigation_schedules_one = query.first()

    irrigation_schedules_one = (
        (
            irrigation_schedules_one.to_dict()
            if hasattr(irrigation_schedules_one, "to_dict")
            else vars(irrigation_schedules_one)
        )
        if irrigation_schedules_one
        else irrigation_schedules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"irrigation_schedules_one": irrigation_schedules_one},
    }
    return res


async def post_irrigation_schedules(
    request: Request,
    db: Session,
    raw_data: schemas.PostIrrigationSchedules,
):
    farmer_id: Union[int, float] = raw_data.farmer_id
    crop_cycle_id: Union[int, float] = raw_data.crop_cycle_id
    scheduled_date_dt: str = convert_to_datetime(raw_data.scheduled_date_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    water_volume_liters: Union[int, float] = raw_data.water_volume_liters
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "farmer_id": farmer_id,
        "created_at_dt": created_at_dt,
        "crop_cycle_id": crop_cycle_id,
        "duration_minutes": duration_minutes,
        "scheduled_date_dt": scheduled_date_dt,
        "water_volume_liters": water_volume_liters,
    }
    new_irrigation_schedules = models.IrrigationSchedules(**record_to_be_added)
    db.add(new_irrigation_schedules)
    db.commit()
    db.refresh(new_irrigation_schedules)
    irrigation_schedules_inserted_record = new_irrigation_schedules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "irrigation_schedules_inserted_record": irrigation_schedules_inserted_record
        },
    }
    return res


async def put_irrigation_schedules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIrrigationSchedulesId,
):
    id: str = raw_data.id
    farmer_id: Union[int, float] = raw_data.farmer_id
    crop_cycle_id: Union[int, float] = raw_data.crop_cycle_id
    scheduled_date_dt: str = convert_to_datetime(raw_data.scheduled_date_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    water_volume_liters: Union[int, float] = raw_data.water_volume_liters
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.IrrigationSchedules)
    query = query.filter(and_(models.IrrigationSchedules.id == id))
    irrigation_schedules_edited_record = query.first()

    if irrigation_schedules_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "farmer_id": farmer_id,
            "created_at_dt": created_at_dt,
            "crop_cycle_id": crop_cycle_id,
            "duration_minutes": duration_minutes,
            "scheduled_date_dt": scheduled_date_dt,
            "water_volume_liters": water_volume_liters,
        }.items():
            setattr(irrigation_schedules_edited_record, key, value)

        db.commit()

        db.refresh(irrigation_schedules_edited_record)

        irrigation_schedules_edited_record = (
            irrigation_schedules_edited_record.to_dict()
            if hasattr(irrigation_schedules_edited_record, "to_dict")
            else vars(irrigation_schedules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "irrigation_schedules_edited_record": irrigation_schedules_edited_record
        },
    }
    return res


async def get_disease_scans(
    request: Request,
    db: Session,
):

    query = db.query(models.DiseaseScans)

    disease_scans_all = query.all()
    disease_scans_all = (
        [new_data.to_dict() for new_data in disease_scans_all]
        if disease_scans_all
        else disease_scans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disease_scans_all": disease_scans_all},
    }
    return res


async def get_farmers(
    request: Request,
    db: Session,
):

    query = db.query(models.Farmers)

    farmers_all = query.all()
    farmers_all = (
        [new_data.to_dict() for new_data in farmers_all] if farmers_all else farmers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_all": farmers_all},
    }
    return res


async def get_expert_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ExpertMessages)

    expert_messages_all = query.all()
    expert_messages_all = (
        [new_data.to_dict() for new_data in expert_messages_all]
        if expert_messages_all
        else expert_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_messages_all": expert_messages_all},
    }
    return res


async def get_user_roles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserRoles)

    user_roles_all = query.all()
    user_roles_all = (
        [new_data.to_dict() for new_data in user_roles_all]
        if user_roles_all
        else user_roles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_roles_all": user_roles_all},
    }
    return res


async def get_crops(
    request: Request,
    db: Session,
):

    query = db.query(models.Crops)

    crops_all = query.all()
    crops_all = (
        [new_data.to_dict() for new_data in crops_all] if crops_all else crops_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crops_all": crops_all},
    }
    return res


async def get_crops_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Crops)
    query = query.filter(and_(models.Crops.id == id))

    crops_one = query.first()

    crops_one = (
        (crops_one.to_dict() if hasattr(crops_one, "to_dict") else vars(crops_one))
        if crops_one
        else crops_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crops_one": crops_one},
    }
    return res


async def post_crops(
    request: Request,
    db: Session,
    raw_data: schemas.PostCrops,
):
    name: str = raw_data.name
    season: str = raw_data.season
    duration_days: Union[int, float] = raw_data.duration_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "season": season,
        "created_at_dt": created_at_dt,
        "duration_days": duration_days,
    }
    new_crops = models.Crops(**record_to_be_added)
    db.add(new_crops)
    db.commit()
    db.refresh(new_crops)
    crops_inserted_record = new_crops.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crops_inserted_record": crops_inserted_record},
    }
    return res


async def put_crops_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCropsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    season: str = raw_data.season
    duration_days: Union[int, float] = raw_data.duration_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Crops)
    query = query.filter(and_(models.Crops.id == id))
    crops_edited_record = query.first()

    if crops_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "season": season,
            "created_at_dt": created_at_dt,
            "duration_days": duration_days,
        }.items():
            setattr(crops_edited_record, key, value)

        db.commit()

        db.refresh(crops_edited_record)

        crops_edited_record = (
            crops_edited_record.to_dict()
            if hasattr(crops_edited_record, "to_dict")
            else vars(crops_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crops_edited_record": crops_edited_record},
    }
    return res


async def get_community_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.CommunityComments)

    community_comments_all = query.all()
    community_comments_all = (
        [new_data.to_dict() for new_data in community_comments_all]
        if community_comments_all
        else community_comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_comments_all": community_comments_all},
    }
    return res


async def get_farmers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Farmers)
    query = query.filter(and_(models.Farmers.id == id))

    farmers_one = query.first()

    farmers_one = (
        (
            farmers_one.to_dict()
            if hasattr(farmers_one, "to_dict")
            else vars(farmers_one)
        )
        if farmers_one
        else farmers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_one": farmers_one},
    }
    return res


async def post_farmers(
    request: Request,
    db: Session,
    raw_data: schemas.PostFarmers,
):
    user_id: Union[int, float] = raw_data.user_id
    location: str = raw_data.location
    land_area: float = raw_data.land_area
    soil_type: str = raw_data.soil_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "location": location,
        "land_area": land_area,
        "soil_type": soil_type,
        "created_at_dt": created_at_dt,
    }
    new_farmers = models.Farmers(**record_to_be_added)
    db.add(new_farmers)
    db.commit()
    db.refresh(new_farmers)
    farmers_inserted_record = new_farmers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_inserted_record": farmers_inserted_record},
    }
    return res


async def get_disease_scans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiseaseScans)
    query = query.filter(and_(models.DiseaseScans.id == id))

    disease_scans_one = query.first()

    disease_scans_one = (
        (
            disease_scans_one.to_dict()
            if hasattr(disease_scans_one, "to_dict")
            else vars(disease_scans_one)
        )
        if disease_scans_one
        else disease_scans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disease_scans_one": disease_scans_one},
    }
    return res


async def get_user_roles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserRoles)
    query = query.filter(and_(models.UserRoles.id == id))

    user_roles_one = query.first()

    user_roles_one = (
        (
            user_roles_one.to_dict()
            if hasattr(user_roles_one, "to_dict")
            else vars(user_roles_one)
        )
        if user_roles_one
        else user_roles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_roles_one": user_roles_one},
    }
    return res


async def get_weather_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.WeatherLogs)

    weather_logs_all = query.all()
    weather_logs_all = (
        [new_data.to_dict() for new_data in weather_logs_all]
        if weather_logs_all
        else weather_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_logs_all": weather_logs_all},
    }
    return res


async def get_weather_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WeatherLogs)
    query = query.filter(and_(models.WeatherLogs.id == id))

    weather_logs_one = query.first()

    weather_logs_one = (
        (
            weather_logs_one.to_dict()
            if hasattr(weather_logs_one, "to_dict")
            else vars(weather_logs_one)
        )
        if weather_logs_one
        else weather_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_logs_one": weather_logs_one},
    }
    return res


async def post_weather_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostWeatherLogs,
):
    location_name: str = raw_data.location_name
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    temperature_c: float = raw_data.temperature_c
    humidity_percent: Union[int, float] = raw_data.humidity_percent
    rainfall_mm: float = raw_data.rainfall_mm
    wind_speed_kmh: float = raw_data.wind_speed_kmh
    weather_date_dt: str = convert_to_datetime(raw_data.weather_date_dt)
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "latitude": latitude,
        "longitude": longitude,
        "rainfall_mm": rainfall_mm,
        "location_name": location_name,
        "temperature_c": temperature_c,
        "recorded_at_dt": recorded_at_dt,
        "wind_speed_kmh": wind_speed_kmh,
        "weather_date_dt": weather_date_dt,
        "humidity_percent": humidity_percent,
    }
    new_weather_logs = models.WeatherLogs(**record_to_be_added)
    db.add(new_weather_logs)
    db.commit()
    db.refresh(new_weather_logs)
    weather_logs_inserted_record = new_weather_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_logs_inserted_record": weather_logs_inserted_record},
    }
    return res


async def put_weather_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWeatherLogsId,
):
    id: str = raw_data.id
    location_name: str = raw_data.location_name
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    temperature_c: float = raw_data.temperature_c
    humidity_percent: Union[int, float] = raw_data.humidity_percent
    rainfall_mm: float = raw_data.rainfall_mm
    wind_speed_kmh: float = raw_data.wind_speed_kmh
    weather_date_dt: str = convert_to_datetime(raw_data.weather_date_dt)
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.WeatherLogs)
    query = query.filter(and_(models.WeatherLogs.id == id))
    weather_logs_edited_record = query.first()

    if weather_logs_edited_record:
        for key, value in {
            "id": id,
            "latitude": latitude,
            "longitude": longitude,
            "rainfall_mm": rainfall_mm,
            "location_name": location_name,
            "temperature_c": temperature_c,
            "recorded_at_dt": recorded_at_dt,
            "wind_speed_kmh": wind_speed_kmh,
            "weather_date_dt": weather_date_dt,
            "humidity_percent": humidity_percent,
        }.items():
            setattr(weather_logs_edited_record, key, value)

        db.commit()

        db.refresh(weather_logs_edited_record)

        weather_logs_edited_record = (
            weather_logs_edited_record.to_dict()
            if hasattr(weather_logs_edited_record, "to_dict")
            else vars(weather_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_logs_edited_record": weather_logs_edited_record},
    }
    return res


async def get_expert_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpertMessages)
    query = query.filter(and_(models.ExpertMessages.id == id))

    expert_messages_one = query.first()

    expert_messages_one = (
        (
            expert_messages_one.to_dict()
            if hasattr(expert_messages_one, "to_dict")
            else vars(expert_messages_one)
        )
        if expert_messages_one
        else expert_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_messages_one": expert_messages_one},
    }
    return res


async def post_expert_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostExpertMessages,
):
    sender_id: Union[int, float] = raw_data.sender_id
    receiver_id: Union[int, float] = raw_data.receiver_id
    message_content: str = raw_data.message_content
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "sender_id": sender_id,
        "sent_at_dt": sent_at_dt,
        "receiver_id": receiver_id,
        "message_content": message_content,
    }
    new_expert_messages = models.ExpertMessages(**record_to_be_added)
    db.add(new_expert_messages)
    db.commit()
    db.refresh(new_expert_messages)
    expert_messages_inserted_record = new_expert_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_messages_inserted_record": expert_messages_inserted_record},
    }
    return res


async def put_expert_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpertMessagesId,
):
    id: str = raw_data.id
    sender_id: Union[int, float] = raw_data.sender_id
    receiver_id: Union[int, float] = raw_data.receiver_id
    message_content: str = raw_data.message_content
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ExpertMessages)
    query = query.filter(and_(models.ExpertMessages.id == id))
    expert_messages_edited_record = query.first()

    if expert_messages_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "sender_id": sender_id,
            "sent_at_dt": sent_at_dt,
            "receiver_id": receiver_id,
            "message_content": message_content,
        }.items():
            setattr(expert_messages_edited_record, key, value)

        db.commit()

        db.refresh(expert_messages_edited_record)

        expert_messages_edited_record = (
            expert_messages_edited_record.to_dict()
            if hasattr(expert_messages_edited_record, "to_dict")
            else vars(expert_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_messages_edited_record": expert_messages_edited_record},
    }
    return res


async def delete_expert_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpertMessages)
    query = query.filter(and_(models.ExpertMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        expert_messages_deleted = record_to_delete.to_dict()
    else:
        expert_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expert_messages_deleted": expert_messages_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYXJ0aGFraGFyZXNod2FyMjAwN0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI5ODlkZjM5MGYxMDM0OTc2OGQ5MTA3OGE3MTczMTE2MiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJTYXJ0aGFrSGFyZXNod2FyIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyOTE2MDEwLCAiZXhwaXJ5X3RpbWUiOiAxNzgyOTE2MDEwfa4IaDGMahvfIEzdVNPZbRYOXcY4N7IcDrijzERJCg9StyTLGcg4tRZXrGVcnE-Qdmi6XSsWSQZ_lm6-GVbmQAU",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a57e74d39c8a47b896b2e0b7e7178b49",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Vm_3FhZHQRuoPT3iPHGcVWBqiSOg4J37NdhP3Y7ZskI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_community_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommunityComments)
    query = query.filter(and_(models.CommunityComments.id == id))

    community_comments_one = query.first()

    community_comments_one = (
        (
            community_comments_one.to_dict()
            if hasattr(community_comments_one, "to_dict")
            else vars(community_comments_one)
        )
        if community_comments_one
        else community_comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_comments_one": community_comments_one},
    }
    return res


async def post_community_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommunityComments,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    comment_text: str = raw_data.comment_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "comment_text": comment_text,
        "created_at_dt": created_at_dt,
    }
    new_community_comments = models.CommunityComments(**record_to_be_added)
    db.add(new_community_comments)
    db.commit()
    db.refresh(new_community_comments)
    community_comments_inserted_record = new_community_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "community_comments_inserted_record": community_comments_inserted_record
        },
    }
    return res


async def put_community_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommunityCommentsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    comment_text: str = raw_data.comment_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CommunityComments)
    query = query.filter(and_(models.CommunityComments.id == id))
    community_comments_edited_record = query.first()

    if community_comments_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "comment_text": comment_text,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(community_comments_edited_record, key, value)

        db.commit()

        db.refresh(community_comments_edited_record)

        community_comments_edited_record = (
            community_comments_edited_record.to_dict()
            if hasattr(community_comments_edited_record, "to_dict")
            else vars(community_comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_comments_edited_record": community_comments_edited_record},
    }
    return res


async def delete_community_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommunityComments)
    query = query.filter(and_(models.CommunityComments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        community_comments_deleted = record_to_delete.to_dict()
    else:
        community_comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_comments_deleted": community_comments_deleted},
    }
    return res


async def get_crop_cycles(
    request: Request,
    db: Session,
):

    query = db.query(models.CropCycles)

    crop_cycles_all = query.all()
    crop_cycles_all = (
        [new_data.to_dict() for new_data in crop_cycles_all]
        if crop_cycles_all
        else crop_cycles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crop_cycles_all": crop_cycles_all},
    }
    return res


async def get_crop_cycles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CropCycles)
    query = query.filter(and_(models.CropCycles.id == id))

    crop_cycles_one = query.first()

    crop_cycles_one = (
        (
            crop_cycles_one.to_dict()
            if hasattr(crop_cycles_one, "to_dict")
            else vars(crop_cycles_one)
        )
        if crop_cycles_one
        else crop_cycles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crop_cycles_one": crop_cycles_one},
    }
    return res


async def post_crop_cycles(
    request: Request,
    db: Session,
    raw_data: schemas.PostCropCycles,
):
    farmer_id: Union[int, float] = raw_data.farmer_id
    crop_id: Union[int, float] = raw_data.crop_id
    planting_date_dt: str = convert_to_datetime(raw_data.planting_date_dt)
    expected_harvest_date_dt: str = convert_to_datetime(
        raw_data.expected_harvest_date_dt
    )
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "crop_id": crop_id,
        "farmer_id": farmer_id,
        "created_at_dt": created_at_dt,
        "planting_date_dt": planting_date_dt,
        "expected_harvest_date_dt": expected_harvest_date_dt,
    }
    new_crop_cycles = models.CropCycles(**record_to_be_added)
    db.add(new_crop_cycles)
    db.commit()
    db.refresh(new_crop_cycles)
    crop_cycles_inserted_record = new_crop_cycles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crop_cycles_inserted_record": crop_cycles_inserted_record},
    }
    return res


async def put_crop_cycles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCropCyclesId,
):
    id: str = raw_data.id
    farmer_id: Union[int, float] = raw_data.farmer_id
    crop_id: Union[int, float] = raw_data.crop_id
    planting_date_dt: str = convert_to_datetime(raw_data.planting_date_dt)
    expected_harvest_date_dt: str = convert_to_datetime(
        raw_data.expected_harvest_date_dt
    )
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CropCycles)
    query = query.filter(and_(models.CropCycles.id == id))
    crop_cycles_edited_record = query.first()

    if crop_cycles_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "crop_id": crop_id,
            "farmer_id": farmer_id,
            "created_at_dt": created_at_dt,
            "planting_date_dt": planting_date_dt,
            "expected_harvest_date_dt": expected_harvest_date_dt,
        }.items():
            setattr(crop_cycles_edited_record, key, value)

        db.commit()

        db.refresh(crop_cycles_edited_record)

        crop_cycles_edited_record = (
            crop_cycles_edited_record.to_dict()
            if hasattr(crop_cycles_edited_record, "to_dict")
            else vars(crop_cycles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crop_cycles_edited_record": crop_cycles_edited_record},
    }
    return res


async def delete_crop_cycles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CropCycles)
    query = query.filter(and_(models.CropCycles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        crop_cycles_deleted = record_to_delete.to_dict()
    else:
        crop_cycles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crop_cycles_deleted": crop_cycles_deleted},
    }
    return res


async def get_government_schemes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GovernmentSchemes)
    query = query.filter(and_(models.GovernmentSchemes.id == id))

    government_schemes_one = query.first()

    government_schemes_one = (
        (
            government_schemes_one.to_dict()
            if hasattr(government_schemes_one, "to_dict")
            else vars(government_schemes_one)
        )
        if government_schemes_one
        else government_schemes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"government_schemes_one": government_schemes_one},
    }
    return res


async def post_government_schemes(
    request: Request,
    db: Session,
    raw_data: schemas.PostGovernmentSchemes,
):
    scheme_name: str = raw_data.scheme_name
    description: str = raw_data.description
    eligibility_criteria: str = raw_data.eligibility_criteria
    application_link: str = raw_data.application_link
    state: str = raw_data.state
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "state": state,
        "description": description,
        "scheme_name": scheme_name,
        "created_at_dt": created_at_dt,
        "valid_until_dt": valid_until_dt,
        "application_link": application_link,
        "eligibility_criteria": eligibility_criteria,
    }
    new_government_schemes = models.GovernmentSchemes(**record_to_be_added)
    db.add(new_government_schemes)
    db.commit()
    db.refresh(new_government_schemes)
    government_schemes_inserted_record = new_government_schemes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "government_schemes_inserted_record": government_schemes_inserted_record
        },
    }
    return res


async def put_government_schemes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGovernmentSchemesId,
):
    id: str = raw_data.id
    scheme_name: str = raw_data.scheme_name
    description: str = raw_data.description
    eligibility_criteria: str = raw_data.eligibility_criteria
    application_link: str = raw_data.application_link
    state: str = raw_data.state
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GovernmentSchemes)
    query = query.filter(and_(models.GovernmentSchemes.id == id))
    government_schemes_edited_record = query.first()

    if government_schemes_edited_record:
        for key, value in {
            "id": id,
            "state": state,
            "description": description,
            "scheme_name": scheme_name,
            "created_at_dt": created_at_dt,
            "valid_until_dt": valid_until_dt,
            "application_link": application_link,
            "eligibility_criteria": eligibility_criteria,
        }.items():
            setattr(government_schemes_edited_record, key, value)

        db.commit()

        db.refresh(government_schemes_edited_record)

        government_schemes_edited_record = (
            government_schemes_edited_record.to_dict()
            if hasattr(government_schemes_edited_record, "to_dict")
            else vars(government_schemes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"government_schemes_edited_record": government_schemes_edited_record},
    }
    return res


async def delete_government_schemes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GovernmentSchemes)
    query = query.filter(and_(models.GovernmentSchemes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        government_schemes_deleted = record_to_delete.to_dict()
    else:
        government_schemes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"government_schemes_deleted": government_schemes_deleted},
    }
    return res


async def post_disease_scans(
    request: Request,
    db: Session,
    raw_data: schemas.PostDiseaseScans,
):
    user_id: Union[int, float] = raw_data.user_id
    image_url: str = raw_data.image_url
    result: str = raw_data.result
    confidence: float = raw_data.confidence
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "result": result,
        "user_id": user_id,
        "image_url": image_url,
        "confidence": confidence,
        "created_at_dt": created_at_dt,
    }
    new_disease_scans = models.DiseaseScans(**record_to_be_added)
    db.add(new_disease_scans)
    db.commit()
    db.refresh(new_disease_scans)
    disease_scans_inserted_record = new_disease_scans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disease_scans_inserted_record": disease_scans_inserted_record},
    }
    return res


async def put_disease_scans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDiseaseScansId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    image_url: str = raw_data.image_url
    result: str = raw_data.result
    confidence: float = raw_data.confidence
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DiseaseScans)
    query = query.filter(and_(models.DiseaseScans.id == id))
    disease_scans_edited_record = query.first()

    if disease_scans_edited_record:
        for key, value in {
            "id": id,
            "result": result,
            "user_id": user_id,
            "image_url": image_url,
            "confidence": confidence,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(disease_scans_edited_record, key, value)

        db.commit()

        db.refresh(disease_scans_edited_record)

        disease_scans_edited_record = (
            disease_scans_edited_record.to_dict()
            if hasattr(disease_scans_edited_record, "to_dict")
            else vars(disease_scans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disease_scans_edited_record": disease_scans_edited_record},
    }
    return res


async def delete_disease_scans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiseaseScans)
    query = query.filter(and_(models.DiseaseScans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        disease_scans_deleted = record_to_delete.to_dict()
    else:
        disease_scans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disease_scans_deleted": disease_scans_deleted},
    }
    return res


async def post_user_roles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserRoles,
):
    user_id: Union[int, float] = raw_data.user_id
    role_name: str = raw_data.role_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "role_name": role_name,
        "created_at_dt": created_at_dt,
    }
    new_user_roles = models.UserRoles(**record_to_be_added)
    db.add(new_user_roles)
    db.commit()
    db.refresh(new_user_roles)
    user_roles_inserted_record = new_user_roles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_roles_inserted_record": user_roles_inserted_record},
    }
    return res


async def put_user_roles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserRolesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role_name: str = raw_data.role_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserRoles)
    query = query.filter(and_(models.UserRoles.id == id))
    user_roles_edited_record = query.first()

    if user_roles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "role_name": role_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_roles_edited_record, key, value)

        db.commit()

        db.refresh(user_roles_edited_record)

        user_roles_edited_record = (
            user_roles_edited_record.to_dict()
            if hasattr(user_roles_edited_record, "to_dict")
            else vars(user_roles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_roles_edited_record": user_roles_edited_record},
    }
    return res


async def delete_user_roles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserRoles)
    query = query.filter(and_(models.UserRoles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_roles_deleted = record_to_delete.to_dict()
    else:
        user_roles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_roles_deleted": user_roles_deleted},
    }
    return res


async def get_market_prices(
    request: Request,
    db: Session,
):

    query = db.query(models.MarketPrices)

    market_prices_all = query.all()
    market_prices_all = (
        [new_data.to_dict() for new_data in market_prices_all]
        if market_prices_all
        else market_prices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"market_prices_all": market_prices_all},
    }
    return res


async def get_market_prices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MarketPrices)
    query = query.filter(and_(models.MarketPrices.id == id))

    market_prices_one = query.first()

    market_prices_one = (
        (
            market_prices_one.to_dict()
            if hasattr(market_prices_one, "to_dict")
            else vars(market_prices_one)
        )
        if market_prices_one
        else market_prices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"market_prices_one": market_prices_one},
    }
    return res


async def post_market_prices(
    request: Request,
    db: Session,
    raw_data: schemas.PostMarketPrices,
):
    crop_name: str = raw_data.crop_name
    mandi_name: str = raw_data.mandi_name
    price: float = raw_data.price
    date_dt: str = convert_to_datetime(raw_data.date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "price": price,
        "date_dt": date_dt,
        "crop_name": crop_name,
        "mandi_name": mandi_name,
        "created_at_dt": created_at_dt,
    }
    new_market_prices = models.MarketPrices(**record_to_be_added)
    db.add(new_market_prices)
    db.commit()
    db.refresh(new_market_prices)
    market_prices_inserted_record = new_market_prices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"market_prices_inserted_record": market_prices_inserted_record},
    }
    return res


async def put_market_prices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMarketPricesId,
):
    id: str = raw_data.id
    crop_name: str = raw_data.crop_name
    mandi_name: str = raw_data.mandi_name
    price: float = raw_data.price
    date_dt: str = convert_to_datetime(raw_data.date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MarketPrices)
    query = query.filter(and_(models.MarketPrices.id == id))
    market_prices_edited_record = query.first()

    if market_prices_edited_record:
        for key, value in {
            "id": id,
            "price": price,
            "date_dt": date_dt,
            "crop_name": crop_name,
            "mandi_name": mandi_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(market_prices_edited_record, key, value)

        db.commit()

        db.refresh(market_prices_edited_record)

        market_prices_edited_record = (
            market_prices_edited_record.to_dict()
            if hasattr(market_prices_edited_record, "to_dict")
            else vars(market_prices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"market_prices_edited_record": market_prices_edited_record},
    }
    return res


async def delete_market_prices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MarketPrices)
    query = query.filter(and_(models.MarketPrices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        market_prices_deleted = record_to_delete.to_dict()
    else:
        market_prices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"market_prices_deleted": market_prices_deleted},
    }
    return res


async def put_farmers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFarmersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    location: str = raw_data.location
    land_area: float = raw_data.land_area
    soil_type: str = raw_data.soil_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Farmers)
    query = query.filter(and_(models.Farmers.id == id))
    farmers_edited_record = query.first()

    if farmers_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "location": location,
            "land_area": land_area,
            "soil_type": soil_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(farmers_edited_record, key, value)

        db.commit()

        db.refresh(farmers_edited_record)

        farmers_edited_record = (
            farmers_edited_record.to_dict()
            if hasattr(farmers_edited_record, "to_dict")
            else vars(farmers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_edited_record": farmers_edited_record},
    }
    return res


async def delete_farmers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Farmers)
    query = query.filter(and_(models.Farmers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        farmers_deleted = record_to_delete.to_dict()
    else:
        farmers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmers_deleted": farmers_deleted},
    }
    return res


async def delete_crops_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Crops)
    query = query.filter(and_(models.Crops.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        crops_deleted = record_to_delete.to_dict()
    else:
        crops_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crops_deleted": crops_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Vm_3FhZHQRuoPT3iPHGcVWBqiSOg4J37NdhP3Y7ZskI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_farmer_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FarmerProfiles)
    query = query.filter(and_(models.FarmerProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        farmer_profiles_deleted = record_to_delete.to_dict()
    else:
        farmer_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmer_profiles_deleted": farmer_profiles_deleted},
    }
    return res


async def get_community_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.CommunityPosts)

    community_posts_all = query.all()
    community_posts_all = (
        [new_data.to_dict() for new_data in community_posts_all]
        if community_posts_all
        else community_posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_all": community_posts_all},
    }
    return res


async def get_community_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommunityPosts)
    query = query.filter(and_(models.CommunityPosts.id == id))

    community_posts_one = query.first()

    community_posts_one = (
        (
            community_posts_one.to_dict()
            if hasattr(community_posts_one, "to_dict")
            else vars(community_posts_one)
        )
        if community_posts_one
        else community_posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_one": community_posts_one},
    }
    return res


async def post_community_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommunityPosts,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    content: str = raw_data.content
    upvotes: Union[int, float] = raw_data.upvotes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "content": content,
        "upvotes": upvotes,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_community_posts = models.CommunityPosts(**record_to_be_added)
    db.add(new_community_posts)
    db.commit()
    db.refresh(new_community_posts)
    community_posts_inserted_record = new_community_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_inserted_record": community_posts_inserted_record},
    }
    return res


async def put_community_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommunityPostsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    content: str = raw_data.content
    upvotes: Union[int, float] = raw_data.upvotes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CommunityPosts)
    query = query.filter(and_(models.CommunityPosts.id == id))
    community_posts_edited_record = query.first()

    if community_posts_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "content": content,
            "upvotes": upvotes,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(community_posts_edited_record, key, value)

        db.commit()

        db.refresh(community_posts_edited_record)

        community_posts_edited_record = (
            community_posts_edited_record.to_dict()
            if hasattr(community_posts_edited_record, "to_dict")
            else vars(community_posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_edited_record": community_posts_edited_record},
    }
    return res


async def delete_community_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommunityPosts)
    query = query.filter(and_(models.CommunityPosts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        community_posts_deleted = record_to_delete.to_dict()
    else:
        community_posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"community_posts_deleted": community_posts_deleted},
    }
    return res


async def delete_weather_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WeatherLogs)
    query = query.filter(and_(models.WeatherLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        weather_logs_deleted = record_to_delete.to_dict()
    else:
        weather_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weather_logs_deleted": weather_logs_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """Vm_3FhZHQRuoPT3iPHGcVWBqiSOg4J37NdhP3Y7ZskI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_farmer_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.FarmerProfiles)

    farmer_profiles_all = query.all()
    farmer_profiles_all = (
        [new_data.to_dict() for new_data in farmer_profiles_all]
        if farmer_profiles_all
        else farmer_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmer_profiles_all": farmer_profiles_all},
    }
    return res


async def get_farmer_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FarmerProfiles)
    query = query.filter(and_(models.FarmerProfiles.id == id))

    farmer_profiles_one = query.first()

    farmer_profiles_one = (
        (
            farmer_profiles_one.to_dict()
            if hasattr(farmer_profiles_one, "to_dict")
            else vars(farmer_profiles_one)
        )
        if farmer_profiles_one
        else farmer_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmer_profiles_one": farmer_profiles_one},
    }
    return res


async def post_farmer_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostFarmerProfiles,
):
    farmer_id: Union[int, float] = raw_data.farmer_id
    full_name: str = raw_data.full_name
    mobile_number: str = raw_data.mobile_number
    village: str = raw_data.village
    taluka: str = raw_data.taluka
    district: str = raw_data.district
    state: str = raw_data.state
    preferred_language: str = raw_data.preferred_language
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "state": state,
        "taluka": taluka,
        "village": village,
        "district": district,
        "farmer_id": farmer_id,
        "full_name": full_name,
        "created_at_dt": created_at_dt,
        "mobile_number": mobile_number,
        "updated_at_dt": updated_at_dt,
        "preferred_language": preferred_language,
    }
    new_farmer_profiles = models.FarmerProfiles(**record_to_be_added)
    db.add(new_farmer_profiles)
    db.commit()
    db.refresh(new_farmer_profiles)
    farmer_profiles_inserted_record = new_farmer_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmer_profiles_inserted_record": farmer_profiles_inserted_record},
    }
    return res


async def put_farmer_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFarmerProfilesId,
):
    id: str = raw_data.id
    farmer_id: Union[int, float] = raw_data.farmer_id
    full_name: str = raw_data.full_name
    mobile_number: str = raw_data.mobile_number
    village: str = raw_data.village
    taluka: str = raw_data.taluka
    district: str = raw_data.district
    state: str = raw_data.state
    preferred_language: str = raw_data.preferred_language
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FarmerProfiles)
    query = query.filter(and_(models.FarmerProfiles.id == id))
    farmer_profiles_edited_record = query.first()

    if farmer_profiles_edited_record:
        for key, value in {
            "id": id,
            "state": state,
            "taluka": taluka,
            "village": village,
            "district": district,
            "farmer_id": farmer_id,
            "full_name": full_name,
            "created_at_dt": created_at_dt,
            "mobile_number": mobile_number,
            "updated_at_dt": updated_at_dt,
            "preferred_language": preferred_language,
        }.items():
            setattr(farmer_profiles_edited_record, key, value)

        db.commit()

        db.refresh(farmer_profiles_edited_record)

        farmer_profiles_edited_record = (
            farmer_profiles_edited_record.to_dict()
            if hasattr(farmer_profiles_edited_record, "to_dict")
            else vars(farmer_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"farmer_profiles_edited_record": farmer_profiles_edited_record},
    }
    return res


async def delete_irrigation_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IrrigationSchedules)
    query = query.filter(and_(models.IrrigationSchedules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        irrigation_schedules_deleted = record_to_delete.to_dict()
    else:
        irrigation_schedules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"irrigation_schedules_deleted": irrigation_schedules_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res
