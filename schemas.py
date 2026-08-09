from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Contacts(BaseModel):
    user_id: int
    name: str
    email: Optional[str]=None
    phone: Optional[str]=None
    relationship_tag: Optional[str]=None
    tier_id: Optional[Union[int, float]]=None
    birthday_dt: Optional[Any]=None
    photo_url: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadContacts(BaseModel):
    user_id: int
    name: str
    email: Optional[str]=None
    phone: Optional[str]=None
    relationship_tag: Optional[str]=None
    tier_id: Optional[Union[int, float]]=None
    birthday_dt: Optional[Any]=None
    photo_url: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Invitations(BaseModel):
    occasion_id: int
    contact_id: int
    rsvp_status: Optional[str]=None
    invited_at_dt: Optional[Any]=None
    responded_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadInvitations(BaseModel):
    occasion_id: int
    contact_id: int
    rsvp_status: Optional[str]=None
    invited_at_dt: Optional[Any]=None
    responded_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Occasions(BaseModel):
    user_id: int
    title: str
    occasion_type: Optional[str]=None
    event_date_dt: Any
    location: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOccasions(BaseModel):
    user_id: int
    title: str
    occasion_type: Optional[str]=None
    event_date_dt: Any
    location: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tiers(BaseModel):
    user_id: int
    name: str
    level_order: int
    color_code: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTiers(BaseModel):
    user_id: int
    name: str
    level_order: int
    color_code: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    family_name: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    family_name: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    family_name: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    family_name: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContacts(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=255)
    email: Optional[str]=None
    phone: Optional[str]=None
    relationship_tag: Optional[str]=None
    tier_id: Optional[int]=None
    birthday_dt: Optional[str]=None
    photo_url: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContactsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    name: str = Field(..., max_length=255)
    email: Optional[str]=None
    phone: Optional[str]=None
    relationship_tag: Optional[str]=None
    tier_id: Optional[int]=None
    birthday_dt: Optional[str]=None
    photo_url: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInvitations(BaseModel):
    occasion_id: Union[int, float] = Field(...)
    contact_id: Union[int, float] = Field(...)
    rsvp_status: Optional[str]=None
    invited_at_dt: Optional[str]=None
    responded_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInvitationsId(BaseModel):
    id: str = Field(..., max_length=100)
    occasion_id: Union[int, float] = Field(...)
    contact_id: Union[int, float] = Field(...)
    rsvp_status: Optional[str]=None
    invited_at_dt: Optional[str]=None
    responded_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOccasions(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    occasion_type: Optional[str]=None
    event_date_dt: str = Field(..., max_length=100)
    location: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOccasionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    occasion_type: Optional[str]=None
    event_date_dt: str = Field(..., max_length=100)
    location: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTiers(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    level_order: Union[int, float] = Field(...)
    color_code: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTiersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    level_order: Union[int, float] = Field(...)
    color_code: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContactsIdQueryParams(BaseModel):
    """Query parameter validation for get_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContactsIdQueryParams(BaseModel):
    """Query parameter validation for delete_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvitationsIdQueryParams(BaseModel):
    """Query parameter validation for get_invitations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvitationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_invitations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOccasionsIdQueryParams(BaseModel):
    """Query parameter validation for get_occasions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOccasionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_occasions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTiersIdQueryParams(BaseModel):
    """Query parameter validation for get_tiers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTiersIdQueryParams(BaseModel):
    """Query parameter validation for delete_tiers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
