from flask_wtf import FlaskForm
from wtforms import (StringField, TextAreaField, SelectField, BooleanField, FloatField,
                     IntegerField, SubmitField, FieldList, FormField)
from wtforms.validators import DataRequired, Length, Optional, NumberRange


class ItemForm(FlaskForm):
    title = StringField("Название", validators=[Length(max=100)])
    year = IntegerField("Год", validators=[Optional()])
    rating = FloatField("Рейтинг (0–10)", validators=[Optional(), NumberRange(min=0, max=10)])
    status = SelectField("Статус", choices=[
        (1, "В планах"),
        (2, "В процессе"),
        (3, "Завершено"),
        (4, "Брошено")
    ], default=1, coerce=int)
    notes = TextAreaField("Заметки", validators=[Optional()])


class CollectionForm(FlaskForm):
    name = StringField("Название коллекции", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("Описание", validators=[DataRequired()])
    category = SelectField("Категория", choices=[
        (1, "Фильмы"), (2, "Сериалы"), (3, "Игры"), (4, "Книги"), (5, "Другое")
    ], default=5, coerce=int)
    is_private = BooleanField("Скрытая коллекция", default=True)
    items = FieldList(FormField(ItemForm), min_entries=1)
    submit = SubmitField("Создать")
