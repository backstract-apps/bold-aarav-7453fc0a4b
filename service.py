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

    secret_key = """DdqHOr5_I7zRoCYg10ervSWleO3uQvBYyCcIrdFmSIw="""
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


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    family_name: str = raw_data.family_name
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "avatar_url": avatar_url,
        "family_name": family_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    family_name: str = raw_data.family_name
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "family_name": family_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_contacts(
    request: Request,
    db: Session,
):

    query = db.query(models.Contacts)

    contacts_all = query.all()
    contacts_all = (
        [new_data.to_dict() for new_data in contacts_all]
        if contacts_all
        else contacts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_all": contacts_all},
    }
    return res


async def get_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))

    contacts_one = query.first()

    contacts_one = (
        (
            contacts_one.to_dict()
            if hasattr(contacts_one, "to_dict")
            else vars(contacts_one)
        )
        if contacts_one
        else contacts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_one": contacts_one},
    }
    return res


async def post_contacts(
    request: Request,
    db: Session,
    raw_data: schemas.PostContacts,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    email: str = raw_data.email
    phone: str = raw_data.phone
    relationship_tag: str = raw_data.relationship_tag
    tier_id: Union[int, float] = raw_data.tier_id
    birthday_dt: str = convert_to_datetime(raw_data.birthday_dt)
    photo_url: str = raw_data.photo_url
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "notes": notes,
        "phone": phone,
        "tier_id": tier_id,
        "user_id": user_id,
        "photo_url": photo_url,
        "birthday_dt": birthday_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "relationship_tag": relationship_tag,
    }
    new_contacts = models.Contacts(**record_to_be_added)
    db.add(new_contacts)
    db.commit()
    db.refresh(new_contacts)
    contacts_inserted_record = new_contacts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_inserted_record": contacts_inserted_record},
    }
    return res


async def put_contacts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContactsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    email: str = raw_data.email
    phone: str = raw_data.phone
    relationship_tag: str = raw_data.relationship_tag
    tier_id: Union[int, float] = raw_data.tier_id
    birthday_dt: str = convert_to_datetime(raw_data.birthday_dt)
    photo_url: str = raw_data.photo_url
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))
    contacts_edited_record = query.first()

    if contacts_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "notes": notes,
            "phone": phone,
            "tier_id": tier_id,
            "user_id": user_id,
            "photo_url": photo_url,
            "birthday_dt": birthday_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "relationship_tag": relationship_tag,
        }.items():
            setattr(contacts_edited_record, key, value)

        db.commit()

        db.refresh(contacts_edited_record)

        contacts_edited_record = (
            contacts_edited_record.to_dict()
            if hasattr(contacts_edited_record, "to_dict")
            else vars(contacts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_edited_record": contacts_edited_record},
    }
    return res


async def delete_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contacts_deleted = record_to_delete.to_dict()
    else:
        contacts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_deleted": contacts_deleted},
    }
    return res


async def get_invitations(
    request: Request,
    db: Session,
):

    query = db.query(models.Invitations)

    invitations_all = query.all()
    invitations_all = (
        [new_data.to_dict() for new_data in invitations_all]
        if invitations_all
        else invitations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invitations_all": invitations_all},
    }
    return res


async def get_invitations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invitations)
    query = query.filter(and_(models.Invitations.id == id))

    invitations_one = query.first()

    invitations_one = (
        (
            invitations_one.to_dict()
            if hasattr(invitations_one, "to_dict")
            else vars(invitations_one)
        )
        if invitations_one
        else invitations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invitations_one": invitations_one},
    }
    return res


async def post_invitations(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvitations,
):
    occasion_id: Union[int, float] = raw_data.occasion_id
    contact_id: Union[int, float] = raw_data.contact_id
    rsvp_status: str = raw_data.rsvp_status
    invited_at_dt: str = convert_to_datetime(raw_data.invited_at_dt)
    responded_at_dt: str = convert_to_datetime(raw_data.responded_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "contact_id": contact_id,
        "occasion_id": occasion_id,
        "rsvp_status": rsvp_status,
        "created_at_dt": created_at_dt,
        "invited_at_dt": invited_at_dt,
        "responded_at_dt": responded_at_dt,
    }
    new_invitations = models.Invitations(**record_to_be_added)
    db.add(new_invitations)
    db.commit()
    db.refresh(new_invitations)
    invitations_inserted_record = new_invitations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invitations_inserted_record": invitations_inserted_record},
    }
    return res


async def put_invitations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvitationsId,
):
    id: str = raw_data.id
    occasion_id: Union[int, float] = raw_data.occasion_id
    contact_id: Union[int, float] = raw_data.contact_id
    rsvp_status: str = raw_data.rsvp_status
    invited_at_dt: str = convert_to_datetime(raw_data.invited_at_dt)
    responded_at_dt: str = convert_to_datetime(raw_data.responded_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Invitations)
    query = query.filter(and_(models.Invitations.id == id))
    invitations_edited_record = query.first()

    if invitations_edited_record:
        for key, value in {
            "id": id,
            "contact_id": contact_id,
            "occasion_id": occasion_id,
            "rsvp_status": rsvp_status,
            "created_at_dt": created_at_dt,
            "invited_at_dt": invited_at_dt,
            "responded_at_dt": responded_at_dt,
        }.items():
            setattr(invitations_edited_record, key, value)

        db.commit()

        db.refresh(invitations_edited_record)

        invitations_edited_record = (
            invitations_edited_record.to_dict()
            if hasattr(invitations_edited_record, "to_dict")
            else vars(invitations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invitations_edited_record": invitations_edited_record},
    }
    return res


async def delete_invitations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invitations)
    query = query.filter(and_(models.Invitations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invitations_deleted = record_to_delete.to_dict()
    else:
        invitations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invitations_deleted": invitations_deleted},
    }
    return res


async def get_occasions(
    request: Request,
    db: Session,
):

    query = db.query(models.Occasions)

    occasions_all = query.all()
    occasions_all = (
        [new_data.to_dict() for new_data in occasions_all]
        if occasions_all
        else occasions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"occasions_all": occasions_all},
    }
    return res


async def get_occasions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Occasions)
    query = query.filter(and_(models.Occasions.id == id))

    occasions_one = query.first()

    occasions_one = (
        (
            occasions_one.to_dict()
            if hasattr(occasions_one, "to_dict")
            else vars(occasions_one)
        )
        if occasions_one
        else occasions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"occasions_one": occasions_one},
    }
    return res


async def post_occasions(
    request: Request,
    db: Session,
    raw_data: schemas.PostOccasions,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    occasion_type: str = raw_data.occasion_type
    event_date_dt: str = convert_to_datetime(raw_data.event_date_dt)
    location: str = raw_data.location
    description: str = raw_data.description
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "user_id": user_id,
        "location": location,
        "description": description,
        "created_at_dt": created_at_dt,
        "event_date_dt": event_date_dt,
        "occasion_type": occasion_type,
        "updated_at_dt": updated_at_dt,
    }
    new_occasions = models.Occasions(**record_to_be_added)
    db.add(new_occasions)
    db.commit()
    db.refresh(new_occasions)
    occasions_inserted_record = new_occasions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"occasions_inserted_record": occasions_inserted_record},
    }
    return res


async def put_occasions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOccasionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    occasion_type: str = raw_data.occasion_type
    event_date_dt: str = convert_to_datetime(raw_data.event_date_dt)
    location: str = raw_data.location
    description: str = raw_data.description
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Occasions)
    query = query.filter(and_(models.Occasions.id == id))
    occasions_edited_record = query.first()

    if occasions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "user_id": user_id,
            "location": location,
            "description": description,
            "created_at_dt": created_at_dt,
            "event_date_dt": event_date_dt,
            "occasion_type": occasion_type,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(occasions_edited_record, key, value)

        db.commit()

        db.refresh(occasions_edited_record)

        occasions_edited_record = (
            occasions_edited_record.to_dict()
            if hasattr(occasions_edited_record, "to_dict")
            else vars(occasions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"occasions_edited_record": occasions_edited_record},
    }
    return res


async def delete_occasions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Occasions)
    query = query.filter(and_(models.Occasions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        occasions_deleted = record_to_delete.to_dict()
    else:
        occasions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"occasions_deleted": occasions_deleted},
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


async def get_tiers(
    request: Request,
    db: Session,
):

    query = db.query(models.Tiers)

    tiers_all = query.all()
    tiers_all = (
        [new_data.to_dict() for new_data in tiers_all] if tiers_all else tiers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tiers_all": tiers_all},
    }
    return res


async def get_tiers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tiers)
    query = query.filter(and_(models.Tiers.id == id))

    tiers_one = query.first()

    tiers_one = (
        (tiers_one.to_dict() if hasattr(tiers_one, "to_dict") else vars(tiers_one))
        if tiers_one
        else tiers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tiers_one": tiers_one},
    }
    return res


async def post_tiers(
    request: Request,
    db: Session,
    raw_data: schemas.PostTiers,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    level_order: Union[int, float] = raw_data.level_order
    color_code: str = raw_data.color_code
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "color_code": color_code,
        "description": description,
        "level_order": level_order,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_tiers = models.Tiers(**record_to_be_added)
    db.add(new_tiers)
    db.commit()
    db.refresh(new_tiers)
    tiers_inserted_record = new_tiers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tiers_inserted_record": tiers_inserted_record},
    }
    return res


async def put_tiers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTiersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    level_order: Union[int, float] = raw_data.level_order
    color_code: str = raw_data.color_code
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Tiers)
    query = query.filter(and_(models.Tiers.id == id))
    tiers_edited_record = query.first()

    if tiers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "color_code": color_code,
            "description": description,
            "level_order": level_order,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(tiers_edited_record, key, value)

        db.commit()

        db.refresh(tiers_edited_record)

        tiers_edited_record = (
            tiers_edited_record.to_dict()
            if hasattr(tiers_edited_record, "to_dict")
            else vars(tiers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tiers_edited_record": tiers_edited_record},
    }
    return res


async def delete_tiers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tiers)
    query = query.filter(and_(models.Tiers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tiers_deleted = record_to_delete.to_dict()
    else:
        tiers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tiers_deleted": tiers_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJjZW5peG9AZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNjQzZTUzN2FlMjU4NDY3NzljN2IzMTE0NmQ1MTUyZTQiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiUmFqS3VtYXIiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODY4OTYwMDcsICJleHBpcnlfdGltZSI6IDE3ODY4OTYwMDd9NsmSg9CzTZPsAayM-raUkMdIMnUGUB2r6F8yLNlL0qBKR8OA65lwo14USgHR1Ars30utuZY7heAVg-qbDYT1CA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a755c65bdaf244e5a71381f95c566784",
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

    secret_key = """DdqHOr5_I7zRoCYg10ervSWleO3uQvBYyCcIrdFmSIw="""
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
            """DdqHOr5_I7zRoCYg10ervSWleO3uQvBYyCcIrdFmSIw=""",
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
