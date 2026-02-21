from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models import User

class LoginForm(FlaskForm):
    """登入表單"""
    email = StringField('郵箱', validators=[
        DataRequired(message='請輸入郵箱'),
        Email(message='請輸入有效的郵箱地址')
    ])
    password = PasswordField('密碼', validators=[
        DataRequired(message='請輸入密碼'),
        Length(min=6, message='密碼至少6個字符')
    ])
    remember_me = BooleanField('記住我')
    submit = SubmitField('登入')

class RegistrationForm(FlaskForm):
    """註冊表單"""
    username = StringField('用戶名', validators=[
        DataRequired(message='請輸入用戶名'),
        Length(min=3, max=64, message='用戶名長度應在3-64個字符之間')
    ])
    email = StringField('郵箱', validators=[
        DataRequired(message='請輸入郵箱'),
        Email(message='請輸入有效的郵箱地址'),
        Length(max=120, message='郵箱長度不能超過120個字符')
    ])
    password = PasswordField('密碼', validators=[
        DataRequired(message='請輸入密碼'),
        Length(min=6, message='密碼至少6個字符'),
        EqualTo('password2', message='兩次輸入的密碼不一致')
    ])
    password2 = PasswordField('確認密碼', validators=[
        DataRequired(message='請確認密碼')
    ])
    submit = SubmitField('註冊')
    
    def validate_username(self, username):
        """驗證用戶名是否已存在"""
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('該用戶名已被使用，請選擇其他用戶名')
    
    def validate_email(self, email):
        """驗證郵箱是否已存在"""
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('該郵箱已被註冊，請使用其他郵箱')