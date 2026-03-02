from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Date, Time, ForeignKey, text
from sqlalchemy.orm import declarative_base, sessionmaker, scoped_session, relationship
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

Base = declarative_base()

# Definição dos modelos
class SensorType(Base):
    __tablename__ = 'sensor_type'
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True)
    description = Column(String(500))

class EffectorType(Base):
    __tablename__ = 'effector_type'
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True)
    description = Column(String(500))

class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    email = Column(String(300), unique=True)
    password = Column(String(255))
    is_admin = Column(Boolean, default=False)
    
    systems = relationship("System", back_populates="user", cascade="all, delete-orphan")

class System(Base):
    __tablename__ = 'system'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(50), nullable=False)
    
    user = relationship("User", back_populates="systems")
    sensors = relationship("Sensor", back_populates="system", cascade="all, delete-orphan")
    effectors = relationship("Effector", back_populates="system", cascade="all, delete-orphan")

class Sensor(Base):
    __tablename__ = 'sensor'
    
    id = Column(Integer, primary_key=True)
    system_id = Column(Integer, ForeignKey('system.id'))
    ip = Column(String(45), nullable=True)
    name = Column(String(100), nullable=False)
    sensor_type_id = Column(Integer, ForeignKey('sensor_type.id'))
    last_sensor_value = Column(Float, default=0.0)
    data_retention_days = Column(Integer, default=1)
    
    # Relationships
    system = relationship("System", back_populates="sensors")
    sensor_type = relationship("SensorType")
    sensor_data = relationship("SensorData", back_populates="sensor", cascade="all, delete-orphan")
    bounded_effectors = relationship("Effector", back_populates="bounded_sensor", foreign_keys="Effector.bounded_sensor_id")  # Relação reversa
    
    def __repr__(self):
        return f"<Sensor(id={self.id}, name='{self.name}')>"

class Effector(Base):
    __tablename__ = 'effector'
    
    id = Column(Integer, primary_key=True)
    system_id = Column(Integer, ForeignKey('system.id'))
    effector_type_id = Column(Integer, ForeignKey('effector_type.id'))
    name = Column(String(100), nullable=False)
    ip = Column(String(45), nullable=True)
    normal_on = Column(Boolean, default=True)
    power_on = Column(Boolean, default=False)
    scheduled = Column(Boolean, default=False)
    on_time = Column(Time, nullable=True)
    off_time = Column(Time, nullable=True)
    bounded = Column(Boolean, default=False)
    bounded_sensor_id = Column(Integer, ForeignKey('sensor.id'), nullable=True)
    threshold = Column(Float, default=0.0)
    last_request = Column(DateTime, default=datetime.now)
    
    # Relationships
    system = relationship("System", back_populates="effectors")
    effector_type = relationship("EffectorType")
    bounded_sensor = relationship("Sensor", foreign_keys=[bounded_sensor_id], back_populates="bounded_effectors")
    
    def __repr__(self):
        return f"<Effector(id={self.id}, name='{self.name}')>"

class SensorData(Base):
    __tablename__ = 'sensor_data'
    id = Column(Integer, primary_key=True)
    sensor_id = Column(Integer, ForeignKey('sensor.id'), nullable=False)
    value = Column(Float, nullable=False)
    datetime = Column(DateTime, default=datetime.now)
    
    sensor = relationship("Sensor", back_populates="sensor_data")