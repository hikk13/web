import sqlalchemy
from sqlalchemy import orm
from .db_session import SqlAlchemyBase


class Status(SqlAlchemyBase):
    __tablename__ = 'status'
    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, autoincrement=True)
    status = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    items = orm.relationship("Item", back_populates='status')
