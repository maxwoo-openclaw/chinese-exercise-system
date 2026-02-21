import json
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, IntegerField, FieldList, FormField, BooleanField
from wtforms.validators import DataRequired, Length, NumberRange, Optional
from wtforms.widgets import TextArea

class ChoiceOptionForm(FlaskForm):
    """選擇題選項表單"""
    text = StringField('選項內容', validators=[DataRequired(message='請輸入選項內容')])
    is_correct = BooleanField('是否正確')

class QuestionForm(FlaskForm):
    """題目表單"""
    title = StringField('題目標題', validators=[
        DataRequired(message='請輸入題目標題'),
        Length(max=500, message='標題不能超過500個字符')
    ])
    content = TextAreaField('題目內容', validators=[
        DataRequired(message='請輸入題目內容')
    ], widget=TextArea())
    
    question_type = SelectField('題型', choices=[
        ('choice', '選擇題'),
        ('fill', '填空題'),
        ('sentence', '造句題'),
        ('reading', '閱讀理解'),
        ('match', '連線題'),
        ('sort', '排序題')
    ], validators=[DataRequired(message='請選擇題型')])
    
    difficulty = SelectField('難度', choices=[
        (1, '非常簡單'),
        (2, '簡單'),
        (3, '中等'),
        (4, '困難'),
        (5, '非常困難')
    ], coerce=int, default=3)
    
    points = IntegerField('分值', validators=[
        DataRequired(message='請輸入分值'),
        NumberRange(min=1, max=100, message='分值必須在1-100之間')
    ], default=10)
    
    answer = TextAreaField('正確答案', validators=[
        DataRequired(message='請輸入正確答案')
    ], widget=TextArea())
    
    explanation = TextAreaField('題目解析', widget=TextArea())
    hint = TextAreaField('提示', widget=TextArea())
    
    # 分類選擇（將在視圖中動態填充）
    grade_category = SelectField('年級', coerce=int, validators=[Optional()])
    subject_category = SelectField('科目', coerce=int, validators=[Optional()])
    difficulty_category = SelectField('難度分類', coerce=int, validators=[Optional()])
    tag_categories = SelectField('標籤', coerce=int, validators=[Optional()], multiple=True)
    
    submit = SubmitField('保存題目')
    
    def get_options_data(self):
        """獲取選項數據（用於選擇題）"""
        if self.question_type.data != 'choice':
            return None
        
        options = []
        for i in range(len(self.choice_options)):
            option_form = self.choice_options[i]
            options.append({
                'text': option_form.text.data,
                'is_correct': option_form.is_correct.data
            })
        
        return {'choices': options}
    
    def set_options_data(self, options_data):
        """設置選項數據"""
        if not options_data:
            return
        
        try:
            if isinstance(options_data, str):
                data = json.loads(options_data)
            else:
                data = options_data
            
            if self.question_type.data == 'choice' and 'choices' in data:
                for i, choice in enumerate(data['choices']):
                    if i < len(self.choice_options):
                        self.choice_options[i].text.data = choice.get('text', '')
                        self.choice_options[i].is_correct.data = choice.get('is_correct', False)
        except (json.JSONDecodeError, KeyError):
            pass

class QuestionFilterForm(FlaskForm):
    """題目篩選表單"""
    grade = SelectField('年級', coerce=int, validators=[Optional()])
    subject = SelectField('科目', coerce=int, validators=[Optional()])
    difficulty = SelectField('難度', coerce=int, validators=[Optional()])
    question_type = SelectField('題型', choices=[
        ('', '所有題型'),
        ('choice', '選擇題'),
        ('fill', '填空題'),
        ('sentence', '造句題'),
        ('reading', '閱讀理解'),
        ('match', '連線題'),
        ('sort', '排序題')
    ], validators=[Optional()])
    
    submit = SubmitField('篩選')