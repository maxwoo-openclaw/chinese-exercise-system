// 中文小學練習題系統 - 自定義JavaScript

$(document).ready(function() {
    console.log('中文小學練習題系統已加載');
    
    // 初始化工具提示
    $('[data-bs-toggle="tooltip"]').tooltip();
    
    // 初始化彈出框
    $('[data-bs-toggle="popover"]').popover();
    
    // 自動隱藏警告消息
    setTimeout(function() {
        $('.alert').alert('close');
    }, 5000);
    
    // 選擇題選項點擊事件
    $('.option-item').click(function() {
        var $this = $(this);
        var questionId = $this.data('question-id');
        var optionIndex = $this.data('option-index');
        
        // 移除同問題其他選項嘅選中狀態
        $('.option-item[data-question-id="' + questionId + '"]').removeClass('selected');
        
        // 添加當前選項嘅選中狀態
        $this.addClass('selected');
        
        // 更新隱藏輸入框
        $('#answer-' + questionId).val(optionIndex);
        
        // 啟用提交按鈕
        $('#submit-btn').prop('disabled', false);
    });
    
    // 表單提交確認
    $('form').submit(function() {
        var $submitBtn = $(this).find('button[type="submit"]');
        if ($submitBtn.length) {
            $submitBtn.prop('disabled', true);
            $submitBtn.html('<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> 處理中...');
        }
    });
    
    // 練習計時器
    if ($('#exercise-timer').length) {
        var startTime = new Date().getTime();
        var timerInterval = setInterval(function() {
            var currentTime = new Date().getTime();
            var elapsedSeconds = Math.floor((currentTime - startTime) / 1000);
            
            var hours = Math.floor(elapsedSeconds / 3600);
            var minutes = Math.floor((elapsedSeconds % 3600) / 60);
            var seconds = elapsedSeconds % 60;
            
            var timeString = '';
            if (hours > 0) timeString += hours + '時';
            if (minutes > 0) timeString += minutes + '分';
            timeString += seconds + '秒';
            
            $('#exercise-timer').text('用時: ' + timeString);
            
            // 更新隱藏嘅用時字段
            $('#time-spent').val(elapsedSeconds);
        }, 1000);
        
        // 表單提交時停止計時器
        $('form').submit(function() {
            clearInterval(timerInterval);
        });
    }
    
    // 題目難度標籤顏色
    $('.difficulty-badge').each(function() {
        var difficulty = $(this).text().trim();
        var $badge = $(this);
        
        switch(difficulty) {
            case '初級':
                $badge.removeClass().addClass('badge bg-success');
                break;
            case '中級':
                $badge.removeClass().addClass('badge bg-warning');
                break;
            case '高級':
                $badge.removeClass().addClass('badge bg-danger');
                break;
            default:
                $badge.removeClass().addClass('badge bg-secondary');
        }
    });
    
    // 年級標籤顏色
    $('.grade-badge').each(function() {
        var grade = $(this).text().trim();
        var $badge = $(this);
        
        var colors = {
            '小一': 'bg-primary',
            '小二': 'bg-info',
            '小三': 'bg-success',
            '小四': 'bg-warning',
            '小五': 'bg-danger',
            '小六': 'bg-dark'
        };
        
        if (colors[grade]) {
            $badge.removeClass().addClass('badge ' + colors[grade]);
        } else {
            $badge.removeClass().addClass('badge bg-secondary');
        }
    });
    
    // AJAX加載更多題目
    $('#load-more-questions').click(function() {
        var $btn = $(this);
        var page = $btn.data('page') || 2;
        
        $btn.prop('disabled', true);
        $btn.html('<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> 加載中...');
        
        $.ajax({
            url: '/api/questions',
            type: 'GET',
            data: {
                page: page,
                per_page: 10
            },
            success: function(data) {
                if (data.questions && data.questions.length > 0) {
                    // 添加新題目到列表
                    $.each(data.questions, function(index, question) {
                        var questionHtml = `
                            <div class="col-md-6">
                                <div class="card question-card fade-in">
                                    <div class="card-body">
                                        <h5 class="card-title">${question.title}</h5>
                                        <p class="card-text">${question.content.substring(0, 100)}...</p>
                                        <div class="d-flex justify-content-between align-items-center">
                                            <div>
                                                <span class="badge grade-badge">${question.grade_level}</span>
                                                <span class="badge difficulty-badge">${question.difficulty}</span>
                                            </div>
                                            <a href="/exercises/${question.id}" class="btn btn-sm btn-primary">開始練習</a>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        `;
                        $('#questions-container').append(questionHtml);
                    });
                    
                    // 更新頁碼
                    $btn.data('page', page + 1);
                    
                    // 如果沒有更多題目，隱藏按鈕
                    if (!data.has_more) {
                        $btn.hide();
                    }
                } else {
                    $btn.text('沒有更多題目');
                    $btn.prop('disabled', true);
                }
            },
            error: function() {
                alert('加載失敗，請刷新頁面重試');
            },
            complete: function() {
                $btn.prop('disabled', false);
                $btn.text('加載更多');
            }
        });
    });
    
    // 答案檢查功能
    $('.check-answer-btn').click(function() {
        var $btn = $(this);
        var questionId = $btn.data('question-id');
        var userAnswer = $('#user-answer-' + questionId).val();
        
        if (!userAnswer) {
            alert('請先輸入答案');
            return;
        }
        
        $btn.prop('disabled', true);
        $btn.html('<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> 檢查中...');
        
        $.ajax({
            url: '/api/check-answer',
            type: 'POST',
            data: {
                question_id: questionId,
                user_answer: userAnswer
            },
            success: function(response) {
                if (response.correct) {
                    $('#result-' + questionId).html(`
                        <div class="alert alert-success">
                            <i class="fas fa-check-circle"></i> 答案正確！
                            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                        </div>
                    `);
                } else {
                    $('#result-' + questionId).html(`
                        <div class="alert alert-danger">
                            <i class="fas fa-times-circle"></i> 答案錯誤
                            <p class="mb-0">正確答案：${response.correct_answer}</p>
                            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                        </div>
                    `);
                }
                
                if (response.explanation) {
                    $('#explanation-' + questionId).html(`
                        <div class="card mt-3">
                            <div class="card-header bg-light">
                                <i class="fas fa-lightbulb"></i> 題目解析
                            </div>
                            <div class="card-body">
                                ${response.explanation}
                            </div>
                        </div>
                    `).fadeIn();
                }
            },
            error: function() {
                alert('檢查失敗，請重試');
            },
            complete: function() {
                $btn.prop('disabled', false);
                $btn.html('<i class="fas fa-check"></i> 檢查答案');
            }
        });
    });
    
    // 搜索功能
    $('#search-form').submit(function(e) {
        e.preventDefault();
        
        var query = $('#search-input').val().trim();
        if (!query) return;
        
        window.location.href = '/exercises/search?q=' + encodeURIComponent(query);
    });
    
    // 篩選功能
    $('.filter-select').change(function() {
        var $form = $('#filters-form');
        $form.submit();
    });
    
    // 複製鏈接功能
    $('.copy-link').click(function() {
        var url = $(this).data('url');
        navigator.clipboard.writeText(url).then(function() {
            var $btn = $(this);
            var originalText = $btn.text();
            $btn.text('已複製！');
            setTimeout(function() {
                $btn.text(originalText);
            }, 2000);
        }.bind(this));
    });
    
    // 打印功能
    $('.print-page').click(function() {
        window.print();
    });
    
    // 分享功能
    $('.share-page').click(function() {
        if (navigator.share) {
            navigator.share({
                title: document.title,
                url: window.location.href
            });
        } else {
            // 後備方案：複製鏈接
            navigator.clipboard.writeText(window.location.href);
            alert('鏈接已複製到剪貼板');
        }
    });
});

// 全局函數
function confirmAction(message) {
    return confirm(message || '確定要執行此操作嗎？');
}

function showLoading() {
    $('#loading-overlay').fadeIn();
}

function hideLoading() {
    $('#loading-overlay').fadeOut();
}

function formatDate(dateString) {
    var date = new Date(dateString);
    return date.toLocaleDateString('zh-Hant', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function formatTime(seconds) {
    var hours = Math.floor(seconds / 3600);
    var minutes = Math.floor((seconds % 3600) / 60);
    var secs = seconds % 60;
    
    var parts = [];
    if (hours > 0) parts.push(hours + '時');
    if (minutes > 0) parts.push(minutes + '分');
    parts.push(secs + '秒');
    
    return parts.join('');
}

// 加載遮罩HTML（如果不存在）
if (!$('#loading-overlay').length) {
    $('body').append(`
        <div id="loading-overlay" style="display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); z-index: 9999; align-items: center; justify-content: center;">
            <div class="loading-spinner"></div>
        </div>
    `);
}