from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models import User

class LoginForm(FlaskForm):
    """登錄表單"""
    username = StringField('用戶名', validators=[DataRequired(message='請輸入用戶名')])
    password = PasswordField('密碼', validators=[DataRequired(message='請輸入密碼')])
    submit = SubmitField('登錄')

class RegistrationForm(FlaskForm):
    """註冊表單"""
    username = StringField('用戶名', validators=[
        DataRequired(message='請輸入用戶名'),
        Length(min=3, max=64, message='用戶名長度必須在3-64個字符之間')
    ])
    email = StringField('電子郵件', validators=[
        DataRequired(message='請輸入電子郵件'),
        Email(message='請輸入有效的電子郵件地址')
    ])
    password = PasswordField('密碼', validators=[
        DataRequired(message='請輸入密碼'),
        Length(min=6, message='密碼長度至少6個字符')
    ])
    password2 = PasswordField('確認密碼', validators=[
        DataRequired(message='請確認密碼'),
        EqualTo('password', message='兩次輸入的密碼不一致')
    ])
    real_name = StringField('真實姓名')
    grade = SelectField('年級', choices=[
        (1, '小一'), (2, '小二'), (3, '小三'),
        (4, '小四'), (5, '小五'), (6, '小六')
    ], coerce=int)
    school = StringField('學校')
    submit = SubmitField('註冊')
    
    def validate_username(self, username):
        """驗證用戶名是否已存在"""
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('該用戶名已被使用，請使用其他用戶名')
    
    def validate_email(self, email):
        """驗證郵箱是否已存在"""
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('該電子郵件已被使用，請使用其他郵箱')

class ProfileForm(FlaskForm):
    """個人資料表單"""
    real_name = StringField('真實姓名')
    grade = SelectField('年級', choices=[
        (1, '小一'), (2, '小二'), (3, '小三'),
        (4, '小四'), (5, '小五'), (6, '小六')
    ], coerce=int)
    school = StringField('學校')
    current_password = PasswordField('當前密碼')
    new_password = PasswordField('新密碼', validators=[
        Length(min=6, message='密碼長度至少6個字符')
    ])
    confirm_password = PasswordField('確認新密碼', validators=[
        EqualTo('new_password', message='兩次輸入的密碼不一致')
    ])
    submit = SubmitField('更新資料')
    
    def validate_current_password(self, current_password):
        """驗證當前密碼"""
        from flask_login import current_user
        if current_password.data and not current_user.verify_password(current_password.data):
            raise ValidationError('當前密碼不正確')