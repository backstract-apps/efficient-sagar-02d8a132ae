from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CommunityComments(Base):
    __tablename__ = "community_comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, nullable=True)
    user_id = Column(Integer, nullable=True)
    comment_text = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CommunityPosts(Base):
    __tablename__ = "community_posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    title = Column(String, nullable=True)
    content = Column(String, nullable=True)
    upvotes = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CropCycles(Base):
    __tablename__ = "crop_cycles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, nullable=True)
    crop_id = Column(Integer, nullable=True)
    planting_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    expected_harvest_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Crops(Base):
    __tablename__ = "crops"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=True)
    season = Column(String, nullable=True)
    duration_days = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DiseaseScans(Base):
    __tablename__ = "disease_scans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    image_url = Column(String, nullable=True)
    result = Column(String, nullable=True)
    confidence = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ExpertMessages(Base):
    __tablename__ = "expert_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_id = Column(Integer, nullable=True)
    receiver_id = Column(Integer, nullable=True)
    message_content = Column(String, nullable=True)
    is_read = Column(Integer, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FarmerProfiles(Base):
    __tablename__ = "farmer_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, nullable=True)
    full_name = Column(String, nullable=True)
    mobile_number = Column(String, nullable=True)
    village = Column(String, nullable=True)
    taluka = Column(String, nullable=True)
    district = Column(String, nullable=True)
    state = Column(String, nullable=True)
    preferred_language = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Farmers(Base):
    __tablename__ = "farmers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    location = Column(String, nullable=True)
    land_area = Column(Float, nullable=True)
    soil_type = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GovernmentSchemes(Base):
    __tablename__ = "government_schemes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scheme_name = Column(String, nullable=True)
    description = Column(String, nullable=True)
    eligibility_criteria = Column(String, nullable=True)
    application_link = Column(String, nullable=True)
    state = Column(String, nullable=True)
    valid_until_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IrrigationSchedules(Base):
    __tablename__ = "irrigation_schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, nullable=True)
    crop_cycle_id = Column(Integer, nullable=True)
    scheduled_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    duration_minutes = Column(Integer, nullable=True)
    water_volume_liters = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MarketPrices(Base):
    __tablename__ = "market_prices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    crop_name = Column(String, nullable=True)
    mandi_name = Column(String, nullable=True)
    price = Column(Float, nullable=True)
    date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserRoles(Base):
    __tablename__ = "user_roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    role_name = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WeatherLogs(Base):
    __tablename__ = "weather_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    location_name = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    temperature_c = Column(Float, nullable=True)
    humidity_percent = Column(Integer, nullable=True)
    rainfall_mm = Column(Float, nullable=True)
    wind_speed_kmh = Column(Float, nullable=True)
    weather_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    recorded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


