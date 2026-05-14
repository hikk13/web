import sqlalchemy
from sqlalchemy import orm
from .db_session import SqlAlchemyBase


class Item(SqlAlchemyBase):
    __tablename__ = 'items'

    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, autoincrement=True)
    title = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    year = sqlalchemy.Column(sqlalchemy.Integer, nullable=True)
    rating = sqlalchemy.Column(sqlalchemy.Float, nullable=True)
    status_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey('status.id'), nullable=True)
    status = orm.relationship("Status")
    notes = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    collection_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey('collections.id'))
    collection = orm.relationship("Collection")

    @property
    def status_name(self):
        from . import db_session
        from .status import Status
        db_sess = db_session.create_session()
        try:
            status = db_sess.query(Status).filter(Status.id == self.status_id).first()
            return status.status
        finally:
            db_sess.close()
