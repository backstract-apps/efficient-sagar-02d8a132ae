from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CommunityComments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    comment_text: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCommunityComments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    comment_text: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CommunityPosts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    content: Optional[str]=None
    upvotes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCommunityPosts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    content: Optional[str]=None
    upvotes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CropCycles(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    crop_id: Optional[Union[int, float]]=None
    planting_date_dt: Optional[Any]=None
    expected_harvest_date_dt: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCropCycles(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    crop_id: Optional[Union[int, float]]=None
    planting_date_dt: Optional[Any]=None
    expected_harvest_date_dt: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Crops(BaseModel):
    name: Optional[str]=None
    season: Optional[str]=None
    duration_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCrops(BaseModel):
    name: Optional[str]=None
    season: Optional[str]=None
    duration_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DiseaseScans(BaseModel):
    user_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    result: Optional[str]=None
    confidence: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadDiseaseScans(BaseModel):
    user_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    result: Optional[str]=None
    confidence: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ExpertMessages(BaseModel):
    sender_id: Optional[Union[int, float]]=None
    receiver_id: Optional[Union[int, float]]=None
    message_content: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None


class ReadExpertMessages(BaseModel):
    sender_id: Optional[Union[int, float]]=None
    receiver_id: Optional[Union[int, float]]=None
    message_content: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FarmerProfiles(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    mobile_number: Optional[str]=None
    village: Optional[str]=None
    taluka: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    preferred_language: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFarmerProfiles(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    mobile_number: Optional[str]=None
    village: Optional[str]=None
    taluka: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    preferred_language: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Farmers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    location: Optional[str]=None
    land_area: Optional[float]=None
    soil_type: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadFarmers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    location: Optional[str]=None
    land_area: Optional[float]=None
    soil_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GovernmentSchemes(BaseModel):
    scheme_name: Optional[str]=None
    description: Optional[str]=None
    eligibility_criteria: Optional[str]=None
    application_link: Optional[str]=None
    state: Optional[str]=None
    valid_until_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadGovernmentSchemes(BaseModel):
    scheme_name: Optional[str]=None
    description: Optional[str]=None
    eligibility_criteria: Optional[str]=None
    application_link: Optional[str]=None
    state: Optional[str]=None
    valid_until_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IrrigationSchedules(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    crop_cycle_id: Optional[Union[int, float]]=None
    scheduled_date_dt: Optional[Any]=None
    duration_minutes: Optional[Union[int, float]]=None
    water_volume_liters: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadIrrigationSchedules(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    crop_cycle_id: Optional[Union[int, float]]=None
    scheduled_date_dt: Optional[Any]=None
    duration_minutes: Optional[Union[int, float]]=None
    water_volume_liters: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MarketPrices(BaseModel):
    crop_name: Optional[str]=None
    mandi_name: Optional[str]=None
    price: Optional[float]=None
    date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadMarketPrices(BaseModel):
    crop_name: Optional[str]=None
    mandi_name: Optional[str]=None
    price: Optional[float]=None
    date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserRoles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role_name: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUserRoles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role_name: Optional[str]=None
    created_at_dt: Optional[Any]=None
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


class WeatherLogs(BaseModel):
    location_name: Optional[str]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    temperature_c: Optional[float]=None
    humidity_percent: Optional[Union[int, float]]=None
    rainfall_mm: Optional[float]=None
    wind_speed_kmh: Optional[float]=None
    weather_date_dt: Optional[Any]=None
    recorded_at_dt: Optional[Any]=None


class ReadWeatherLogs(BaseModel):
    location_name: Optional[str]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    temperature_c: Optional[float]=None
    humidity_percent: Optional[Union[int, float]]=None
    rainfall_mm: Optional[float]=None
    wind_speed_kmh: Optional[float]=None
    weather_date_dt: Optional[Any]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostIrrigationSchedules(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    crop_cycle_id: Optional[Union[int, float]]=None
    scheduled_date_dt: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    water_volume_liters: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIrrigationSchedulesId(BaseModel):
    id: str = Field(..., max_length=100)
    farmer_id: Optional[Union[int, float]]=None
    crop_cycle_id: Optional[Union[int, float]]=None
    scheduled_date_dt: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    water_volume_liters: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCrops(BaseModel):
    name: Optional[str]=None
    season: Optional[str]=None
    duration_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCropsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: Optional[str]=None
    season: Optional[str]=None
    duration_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFarmers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    location: Optional[str]=None
    land_area: Optional[Any]=None
    soil_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWeatherLogs(BaseModel):
    location_name: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    temperature_c: Optional[Any]=None
    humidity_percent: Optional[Union[int, float]]=None
    rainfall_mm: Optional[Any]=None
    wind_speed_kmh: Optional[Any]=None
    weather_date_dt: Optional[str]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWeatherLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    location_name: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    temperature_c: Optional[Any]=None
    humidity_percent: Optional[Union[int, float]]=None
    rainfall_mm: Optional[Any]=None
    wind_speed_kmh: Optional[Any]=None
    weather_date_dt: Optional[str]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExpertMessages(BaseModel):
    sender_id: Optional[Union[int, float]]=None
    receiver_id: Optional[Union[int, float]]=None
    message_content: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExpertMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    sender_id: Optional[Union[int, float]]=None
    receiver_id: Optional[Union[int, float]]=None
    message_content: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCommunityComments(BaseModel):
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    comment_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommunityCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    comment_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCropCycles(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    crop_id: Optional[Union[int, float]]=None
    planting_date_dt: Optional[str]=None
    expected_harvest_date_dt: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCropCyclesId(BaseModel):
    id: str = Field(..., max_length=100)
    farmer_id: Optional[Union[int, float]]=None
    crop_id: Optional[Union[int, float]]=None
    planting_date_dt: Optional[str]=None
    expected_harvest_date_dt: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGovernmentSchemes(BaseModel):
    scheme_name: Optional[str]=None
    description: Optional[str]=None
    eligibility_criteria: Optional[str]=None
    application_link: Optional[str]=None
    state: Optional[str]=None
    valid_until_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGovernmentSchemesId(BaseModel):
    id: str = Field(..., max_length=100)
    scheme_name: Optional[str]=None
    description: Optional[str]=None
    eligibility_criteria: Optional[str]=None
    application_link: Optional[str]=None
    state: Optional[str]=None
    valid_until_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDiseaseScans(BaseModel):
    user_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    result: Optional[str]=None
    confidence: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDiseaseScansId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    result: Optional[str]=None
    confidence: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserRoles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role_name: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserRolesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    role_name: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMarketPrices(BaseModel):
    crop_name: Optional[str]=None
    mandi_name: Optional[str]=None
    price: Optional[Any]=None
    date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMarketPricesId(BaseModel):
    id: str = Field(..., max_length=100)
    crop_name: Optional[str]=None
    mandi_name: Optional[str]=None
    price: Optional[Any]=None
    date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFarmersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    location: Optional[str]=None
    land_area: Optional[Any]=None
    soil_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCommunityPosts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    content: Optional[str]=None
    upvotes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommunityPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    content: Optional[str]=None
    upvotes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostFarmerProfiles(BaseModel):
    farmer_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    mobile_number: Optional[str]=None
    village: Optional[str]=None
    taluka: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    preferred_language: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFarmerProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    farmer_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    mobile_number: Optional[str]=None
    village: Optional[str]=None
    taluka: Optional[str]=None
    district: Optional[str]=None
    state: Optional[str]=None
    preferred_language: Optional[str]=None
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



# Query Parameter Validation Schemas

class GetIrrigationSchedulesIdQueryParams(BaseModel):
    """Query parameter validation for get_irrigation_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCropsIdQueryParams(BaseModel):
    """Query parameter validation for get_crops_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFarmersIdQueryParams(BaseModel):
    """Query parameter validation for get_farmers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDiseaseScansIdQueryParams(BaseModel):
    """Query parameter validation for get_disease_scans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserRolesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_roles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWeatherLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_weather_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExpertMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_expert_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExpertMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_expert_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommunityCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_community_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommunityCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_community_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCropCyclesIdQueryParams(BaseModel):
    """Query parameter validation for get_crop_cycles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCropCyclesIdQueryParams(BaseModel):
    """Query parameter validation for delete_crop_cycles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGovernmentSchemesIdQueryParams(BaseModel):
    """Query parameter validation for get_government_schemes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGovernmentSchemesIdQueryParams(BaseModel):
    """Query parameter validation for delete_government_schemes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDiseaseScansIdQueryParams(BaseModel):
    """Query parameter validation for delete_disease_scans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserRolesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_roles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMarketPricesIdQueryParams(BaseModel):
    """Query parameter validation for get_market_prices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMarketPricesIdQueryParams(BaseModel):
    """Query parameter validation for delete_market_prices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFarmersIdQueryParams(BaseModel):
    """Query parameter validation for delete_farmers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCropsIdQueryParams(BaseModel):
    """Query parameter validation for delete_crops_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFarmerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_farmer_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommunityPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_community_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommunityPostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_community_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWeatherLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_weather_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFarmerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_farmer_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIrrigationSchedulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_irrigation_schedules_id"""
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
