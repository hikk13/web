import datetime
import sqlalchemy
from sqlalchemy import orm
from .db_session import SqlAlchemyBase


class Collection(SqlAlchemyBase):
    __tablename__ = 'collections'

    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, autoincrement=True)
    name = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    description = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    category_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey('categories.id'))
    category = orm.relationship("Category")
    is_private = sqlalchemy.Column(sqlalchemy.Boolean, default=True)
    created_date = sqlalchemy.Column(sqlalchemy.DateTime, default=datetime.datetime.now)
    items = orm.relationship("Item", back_populates="collection")
    user_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey('users.id'))
    user = orm.relationship("User")

    @property
    def items_count(self):
        from . import db_session
        from .items import Item
        db_sess = db_session.create_session()
        try:
            return db_sess.query(Item).filter(Item.collection_id == self.id).count()
        finally:
            db_sess.close()

    @property
    def category_name(self):
        from . import db_session
        from .category import Category
        db_sess = db_session.create_session()
        try:
            category = db_sess.query(Category).filter(Category.id == self.category_id).first()
            return category.name
        finally:
            db_sess.close()
