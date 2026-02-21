// 練習頁面專用JavaScript

class PracticeSession {
    constructor(options = {}) {
        this.sessionId = options.sessionId;
        this.questions = options.questions || [];
        this.currentQuestionIndex = options.currentIndex || 0;
        this.userAnswers = options.userAnswers || {};
        this.timeSpent = options.timeSpent || {};
        this.startTime = Date.now();
        this.isCompleted = false;
        
        this.init();
    }
    
    init() {
        // 初始化進度條
        this.initProgressBar();
        
        // 初始化計時器
        this.initTimer();
        
        // 綁定事件
        this.bindEvents();
        
        // 顯示第一題
        this.showQuestion(this.currentQuestionIndex);
    }
    
    initProgressBar() {
        const total = this.questions.length;
        const current = this.currentQuestionIndex + 1;
        const progress = (current / total) * 100;
        
        $('#progress-bar').css('width', `${progress}%`);
        $('#progress-text').text(`${current}/${total}`);
    }
    
    initTimer() {
        this.timerInterval = setInterval(() => {
            const elapsed = Math.floor((Date.now() - this.startTime) / 1000);
            const hours = Math.floor(elapsed / 3600);
            const minutes = Math.floor((elapsed % 3600) / 60);
            const seconds = elapsed % 60;
            
            $('#timer').text(
                `${hours.toString().padStart(2, '0')}:` +
                `${minutes.toString().padStart(2, '0')}:` +
                `${seconds.toString().padStart(2, '0')}`
            );
        }, 1000);
    }
    
    bindEvents() {
        // 上一題/下一題按鈕
        $('#prev-question').on('click', () => this.prevQuestion());
        $('#next-question').on('click', () => this.nextQuestion());
        
        // 提交答案按鈕
        $('#submit-answer').on('click', () => this.submitAnswer());
        
        // 完成練習按鈕
        $('#complete-practice').on('click', () => this.completePractice());
        
        // 放棄練習按鈕
        $('#abandon-practice').on('click', () => this.abandonPractice());
        
        // 答案選擇
        $(document).on('click', '.option-item', (e) => {
            const option = $(e.currentTarget);
            const questionId = option.data('question-id');
            const optionValue = option.data('option-value');
            
            // 更新選中狀態
            $(`.option-item[data-question-id="${questionId}"]`).removeClass('selected');
            option.addClass('selected');
            
            // 保存答案
            this.userAnswers[questionId] = optionValue;
        });
        
        // 填空題輸入
        $(document).on('input', '.fill-blank-input', (e) => {
            const input = $(e.currentTarget);
            const questionId = input.data('question-id');
            const blankIndex = input.data('blank-index');
            
            if (!this.userAnswers[questionId]) {
                this.userAnswers[questionId] = [];
            }
            
            this.userAnswers[questionId][blankIndex] = input.val();
        });
        
        // 頁面卸載前保存進度
        $(window).on('beforeunload', () => {
            if (!this.isCompleted) {
                this.saveProgress();
                return '您有未完成的練習，確定要離開嗎？';
            }
        });
    }
    
    showQuestion(index) {
        if (index < 0 || index >= this.questions.length) {
            return;
        }
        
        this.currentQuestionIndex = index;
        const question = this.questions[index];
        
        // 更新進度條
        this.initProgressBar();
        
        // 顯示題目
        this.renderQuestion(question);
        
        // 更新導航按鈕狀態
        this.updateNavigationButtons();
        
        // 恢復已保存的答案
        this.restoreAnswer(question.id);
    }
    
    renderQuestion(question) {
        const container = $('#question-container');
        let html = `
            <div class="question-card" data-question-id="${question.id}">
                <div class="question-header d-flex justify-content-between align-items-center mb-3">
                    <h4 class="question-title mb-0">第 ${this.currentQuestionIndex + 1} 題</h4>
                    <div>
                        <span class="badge bg-primary me-2">${question.type_display}</span>
                        <span class="badge bg-secondary">${question.difficulty_display}</span>
                    </div>
                </div>
                
                <div class="question-content mb-4">
                    ${question.content}
                </div>
        `;
        
        // 根據題型渲染不同的輸入方式
        switch (question.question_type) {
            case 'choice':
                html += this.renderChoiceOptions(question);
                break;
            case 'fill':
                html += this.renderFillOptions(question);
                break;
            case 'sentence':
                html += this.renderSentenceInput(question);
                break;
            case 'reading':
                html += this.renderReadingInput(question);
                break;
            default:
                html += this.renderTextInput(question);
        }
        
        html += '</div>';
        container.html(html);
        
        // 開始計時
        if (!this.timeSpent[question.id]) {
            this.timeSpent[question.id] = { start: Date.now() };
        }
    }
    
    renderChoiceOptions(question) {
        let html = '<div class="question-options">';
        
        question.options.forEach((option, index) => {
            const optionValue = String.fromCharCode(65 + index); // A, B, C, D...
            html += `
                <div class="option-item" data-question-id="${question.id}" data-option-value="${optionValue}">
                    <div class="d-flex align-items-center">
                        <div class="option-letter me-3">${optionValue}.</div>
                        <div class="option-text">${option}</div>
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
        return html;
    }
    
    renderFillOptions(question) {
        // 解析填空題內容，將 ___ 替換為輸入框
        const content = question.content;
        const parts = content.split('___');
        let html = '<div class="fill-blank-container">';
        
        parts.forEach((part, index) => {
            html += `<span>${part}</span>`;
            if (index < parts.length - 1) {
                html += `
                    <input type="text" 
                           class="form-control fill-blank-input d-inline-block" 
                           style="width: 120px;" 
                           data-question-id="${question.id}"
                           data-blank-index="${index}"
                           placeholder="答案">
                `;
            }
        });
        
        html += '</div>';
        return html;
    }
    
    renderSentenceInput(question) {
        return `
            <div class="sentence-input-container">
                <textarea class="form-control" 
                          rows="3" 
                          data-question-id="${question.id}"
                          placeholder="請在此輸入您的造句..."></textarea>
            </div>
        `;
    }
    
    renderReadingInput(question) {
        return `
            <div class="reading-input-container">
                <div class="reading-passage mb-3 p-3 bg-light rounded">
                    ${question.content}
                </div>
                <textarea class="form-control" 
                          rows="4" 
                          data-question-id="${question.id}"
                          placeholder="請回答閱讀理解問題..."></textarea>
            </div>
        `;
    }
    
    renderTextInput(question) {
        return `
            <div class="text-input-container">
                <textarea class="form-control" 
                          rows="3" 
                          data-question-id="${question.id}"
                          placeholder="請輸入您的答案..."></textarea>
            </div>
        `;
    }
    
    restoreAnswer(questionId) {
        const savedAnswer = this.userAnswers[questionId];
        if (!savedAnswer) return;
        
        const question = this.questions.find(q => q.id === questionId);
        if (!question) return;
        
        switch (question.question_type) {
            case 'choice':
                $(`.option-item[data-question-id="${questionId}"][data-option-value="${savedAnswer}"]`).addClass('selected');
                break;
            case 'fill':
                if (Array.isArray(savedAnswer)) {
                    savedAnswer.forEach((answer, index) => {
                        $(`.fill-blank-input[data-question-id="${questionId}"][data-blank-index="${index}"]`).val(answer);
                    });
                }
                break;
            default:
                $(`textarea[data-question-id="${questionId}"]`).val(savedAnswer);
        }
    }
    
    updateNavigationButtons() {
        const isFirst = this.currentQuestionIndex === 0;
        const isLast = this.currentQuestionIndex === this.questions.length - 1;
        
        $('#prev-question').prop('disabled', isFirst);
        $('#next-question').prop('disabled', isLast);
        $('#submit-answer').toggle(!isLast);
        $('#complete-practice').toggle(isLast);
    }
    
    prevQuestion() {
        this.saveCurrentAnswer();
        this.showQuestion(this.currentQuestionIndex - 1);
    }
    
    nextQuestion() {
        this.saveCurrentAnswer();
        this.showQuestion(this.currentQuestionIndex + 1);
    }
    
    saveCurrentAnswer() {
        const currentQuestion = this.questions[this.currentQuestionIndex];
        if (!currentQuestion) return;
        
        // 停止計時
        if (this.timeSpent[currentQuestion.id]) {
            this.timeSpent[currentQuestion.id].end = Date.now();
        }
        
        // 保存答案
        switch (currentQuestion.question_type) {
            case 'choice':
                const selectedOption = $(`.option-item.selected[data-question-id="${currentQuestion.id}"]`);
                if (selectedOption.length) {
                    this.userAnswers[currentQuestion.id] = selectedOption.data('option-value');
                }
                break;
            case 'fill':
                const inputs = $(`.fill-blank-input[data-question-id="${currentQuestion.id}"]`);
                const answers = inputs.map((_, input) => $(input).val()).get();
                this.userAnswers[currentQuestion.id] = answers;
                break;
            default:
                const textarea = $(`textarea[data-question-id="${currentQuestion.id}"]`);
                this.userAnswers[currentQuestion.id] = textarea.val();
        }
    }
    
    async submitAnswer() {
        this.saveCurrentAnswer();
        
        const currentQuestion = this.questions[this.currentQuestionIndex];
        const userAnswer = this.userAnswers[currentQuestion.id];
        
        if (!userAnswer) {
            alert('請先輸入答案');
            return;
        }
        
        // 計算用時
        const timeSpent = this.timeSpent[currentQuestion.id];
        const seconds = timeSpent ? Math.floor((timeSpent.end - timeSpent.start) / 1000) : 0;
        
        try {
            const response = await fetch('/practice/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: this.sessionId,
                    question_id: currentQuestion.id,
                    answer: userAnswer,
                    time_spent: seconds
                })
            });
            
            const result = await response.json();
            
            if (response.ok) {
                this.showAnswerFeedback(result, currentQuestion);
                this.nextQuestion();
            } else {
                alert(result.error || '提交失敗');
            }
        } catch (error) {
            console.error('提交錯誤:', error);
            alert('網絡錯誤，請稍後再試');
        }
    }
    
    showAnswerFeedback(result, question) {
        // 顯示答案反饋
        const feedback = `
            <div class="alert ${result.is_correct ? 'alert-success' : 'alert-danger'}">
                <h5>${result.is_correct ? '✓ 回答正確！' : '✗ 回答錯誤'}</h5>
                <p><strong>您的答案：</strong> ${this.userAnswers[question.id]}</p>
                <p><strong>正確答案：</strong> ${result.correct_answer}</p>
                ${result.explanation ? `<p><strong>解析：</strong> ${result.explanation}</p>` : ''}
                <p><strong>得分：</strong> ${result.score || 0} 分</p>
            </div>
        `;
        
        // 顯示反饋（可以改為Toast或彈窗）
        $('#feedback-container').html(feedback).fadeIn();
        setTimeout(() => $('#feedback-container').fadeOut(), 5000);
    }
    
    async completePractice() {
        this.saveCurrentAnswer();
        
        if (!confirm('確定要完成練習嗎？完成後將無法修改答案。')) {
            return;
        }
        
        try {
            const response = await fetch('/practice/complete', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: this.sessionId
                })
            });
            
            const result = await response.json();
            
            if (response.ok) {
                this.isCompleted = true;
                this.showCompletionSummary(result);
                clearInterval(this.timerInterval);
            } else {
                alert(result.error || '完成練習失敗');
            }
        } catch (error) {
            console.error('完成練習錯誤:', error);
            alert('網絡錯誤，請稍後再試');
        }
    }
    
    showCompletionSummary(summary) {
        const summaryHtml = `
            <div class="card border-success">
                <div class="card-header bg-success text-white">
                    <h4 class="mb-0">練習完成！</h4>
                </div>
                <div class="card-body">
                    <div class="row text-center mb-4">
                        <div class="col-md-3">
                            <div class="p-3 border rounded">
                                <h3 class="text-primary">${summary.total_questions}</h3>
                                <p class="mb-0 text-muted">總題數</p>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="p-3 border rounded">
                                <h3 class="text-success">${summary.correct_count}</h3>
                                <p class="mb-0 text-muted">正確數</p>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="p-3 border rounded">
                                <h3 class="text-warning">${summary.accuracy}%</h3>
                                <p class="mb-0 text-muted">準確率</p>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="p-3 border rounded">
                                <h3 class="text-info">${summary.total_score}</h3>
                                <p class="mb-0 text-muted">總分</p>
                            </div>
                        </div>
                    </div>
                    
                    <div class="text-center">
                        <a href="/records/sessions/${summary.session_id}" class="btn btn-primary me-2">
                            <i class="bi bi-journal-text"></i> 查看詳細報告
                        </a>
                        <a href="/question/question_list" class="btn btn-outline-primary">
                            <i class="bi bi-arrow-repeat"></i> 繼續練習
                        </a>
                    </div>
                </div>
            </div>
        `;
        
        $('#practice-container').html(summaryHtml);
    }
    
    async abandonPractice() {
        if (!confirm('確定要放棄練習嗎？所有進度將會丟失。')) {
            return;
        }
        
        try {
            const response = await fetch('/practice/complete', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: this.sessionId,
                    action: 'abandon'
                })
            });
            
            if (response.ok) {
                this.isCompleted = true;
                clearInterval(this.timerInterval);
                window.location.href = '/';
            }
        } catch (error) {
            console.error('放棄練習錯誤:', error);
            alert('網絡錯誤，請稍後再試');
        }
    }
    
    saveProgress() {
        // 保存練習進度到本地存儲
        const progress = {
            sessionId: this.sessionId,
            questions: this.questions,
            currentIndex: this.currentQuestionIndex,
            userAnswers: this.userAnswers,
            timeSpent: this.timeSpent,
            timestamp: Date.now()
        };
        
        localStorage.setItem(`practice_${this.sessionId}`, JSON.stringify(progress));
    }
    
    static loadProgress(sessionId) {
        // 從本地存儲加載練習進度
        const saved = localStorage.getItem(`practice_${sessionId}`);
        if (saved) {
            try {
                return JSON.parse(saved);
            } catch (error) {
                console.error('加載進度失敗:', error);
            }
        }
        return null;
    }
    
    static clearProgress(sessionId) {
        // 清除本地存儲中的練習進度
        localStorage.removeItem(`practice_${sessionId}`);
    }
}

// 初始化練習會話
$(document).ready(function() {
    if ($('#practice-container').length) {
        const sessionData = $('#practice-container').data('session');
        const questionsData = $('#practice-container').data('questions');
        
        if (sessionData && questionsData) {
            // 嘗試加載保存的進度
            const savedProgress = PracticeSession.loadProgress(sessionData.session_id);
            
            const options = {
                sessionId: sessionData.session_id,
                questions: questionsData,
                currentIndex: savedProgress ? savedProgress.currentIndex : 0,
                userAnswers: savedProgress ? savedProgress.userAnswers : {},
                timeSpent: savedProgress ? savedProgress.timeSpent : {}
            };
            
            window.practiceSession = new PracticeSession(options);
        }
    }
});