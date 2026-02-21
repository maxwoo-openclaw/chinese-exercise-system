# 導出所有藍圖
from .auth import bp as auth_bp
from .main import bp as main_bp
from .question import bp as question_bp
from .record import bp as record_bp

__all__ = ['auth_bp', 'main_bp', 'question_bp', 'record_bp']