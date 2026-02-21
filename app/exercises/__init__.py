from flask import Blueprint

bp = Blueprint('exercises', __name__)

from app.exercises import routes