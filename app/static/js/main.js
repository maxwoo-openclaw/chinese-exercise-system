// 小學練習題系統 - 主JavaScript文件

$(document).ready(function() {
    // 初始化工具提示
    $('[data-bs-toggle="tooltip"]').tooltip();
    
    // 初始化彈出框
    $('[data-bs-toggle="popover"]').popover();
    
    // 表單驗證增強
    $('form').on('submit', function() {
        const submitBtn = $(this).find('button[type="submit"]');
        if (submitBtn.length) {
            submitBtn.prop('disabled', true);
            submitBtn.html('<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> 處理中...');
        }
    });
    
    // 自動關閉警告框
    $('.alert').delay(5000).fadeOut('slow', function() {
        $(this).alert('close');
    });
    
    // 平滑滾動
    $('a[href^="#"]').on('click', function(e) {
        e.preventDefault();
        const target = $(this.getAttribute('href'));
        if (target.length) {
            $('html, body').animate({
                scrollTop: target.offset().top - 70
            }, 1000);
        }
    });
    
    // 回到頂部按鈕
    $(window).scroll(function() {
        if ($(this).scrollTop() > 300) {
            $('#back-to-top').fadeIn();
        } else {
            $('#back-to-top').fadeOut();
        }
    });
    
    // 創建回到頂部按鈕
    if ($('#back-to-top').length === 0) {
        $('body').append(
            '<button id="back-to-top" class="btn btn-primary rounded-circle" style="position: fixed; bottom: 30px; right: 30px; width: 50px; height: 50px; display: none; z-index: 1000;">' +
            '<i class="bi bi-arrow-up"></i>' +
            '</button>'
        );
        
        $('#back-to-top').on('click', function() {
            $('html, body').animate({ scrollTop: 0 }, 800);
            return false;
        });
    }
    
    // 複製到剪貼板功能
    $('.copy-to-clipboard').on('click', function() {
        const text = $(this).data('clipboard-text') || $(this).text();
        navigator.clipboard.writeText(text).then(function() {
            const originalText = $(this).html();
            $(this).html('<i class="bi bi-check"></i> 已複製');
            setTimeout(() => {
                $(this).html(originalText);
            }, 2000);
        }.bind(this)).catch(function(err) {
            console.error('複製失敗: ', err);
        });
    });
    
    // 確認對話框
    $('.confirm-action').on('click', function(e) {
        if (!confirm($(this).data('confirm-message') || '確定要執行此操作嗎？')) {
            e.preventDefault();
            e.stopPropagation();
            return false;
        }
    });
    
    // 實時表單驗證
    $('.needs-validation').each(function() {
        $(this).on('submit', function(event) {
            if (!this.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            $(this).addClass('was-validated');
        });
    });
    
    // 動態載入更多內容
    let isLoading = false;
    $(window).scroll(function() {
        if ($('.load-more-container').length && !isLoading) {
            const container = $('.load-more-container');
            const loadMoreUrl = container.data('load-more-url');
            const nextPage = container.data('next-page');
            
            if (loadMoreUrl && nextPage && $(window).scrollTop() + $(window).height() >= $(document).height() - 200) {
                isLoading = true;
                container.append('<div class="text-center py-3"><div class="loading-spinner"></div></div>');
                
                $.get(loadMoreUrl + '?page=' + nextPage, function(data) {
                    container.find('.loading-spinner').parent().remove();
                    container.append(data);
                    container.data('next-page', parseInt(nextPage) + 1);
                    isLoading = false;
                }).fail(function() {
                    container.find('.loading-spinner').parent().remove();
                    container.append('<div class="alert alert-warning text-center">載入失敗，請稍後再試</div>');
                    isLoading = false;
                });
            }
        }
    });
    
    // 主題切換
    const themeToggle = $('#theme-toggle');
    if (themeToggle.length) {
        const currentTheme = localStorage.getItem('theme') || 'light';
        $('html').attr('data-bs-theme', currentTheme);
        
        themeToggle.on('click', function() {
            const newTheme = $('html').attr('data-bs-theme') === 'dark' ? 'light' : 'dark';
            $('html').attr('data-bs-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            $(this).html(newTheme === 'dark' ? '<i class="bi bi-sun"></i>' : '<i class="bi bi-moon"></i>');
        });
        
        themeToggle.html(currentTheme === 'dark' ? '<i class="bi bi-sun"></i>' : '<i class="bi bi-moon"></i>');
    }
    
    // 練習計時器
    if ($('#practice-timer').length) {
        let startTime = Date.now();
        let timerInterval = setInterval(function() {
            const elapsed = Date.now() - startTime;
            const seconds = Math.floor(elapsed / 1000);
            const minutes = Math.floor(seconds / 60);
            const hours = Math.floor(minutes / 60);
            
            const displayHours = hours.toString().padStart(2, '0');
            const displayMinutes = (minutes % 60).toString().padStart(2, '0');
            const displaySeconds = (seconds % 60).toString().padStart(2, '0');
            
            $('#practice-timer').text(`${displayHours}:${displayMinutes}:${displaySeconds}`);
            
            // 更新隱藏的時間輸入框
            $('#time-spent').val(seconds);
        }, 1000);
        
        // 頁面卸載時停止計時器
        $(window).on('beforeunload', function() {
            clearInterval(timerInterval);
        });
    }
    
    // 題目選項選擇
    $('.option-select').on('click', function() {
        const questionId = $(this).data('question-id');
        const optionValue = $(this).data('option-value');
        
        // 移除其他選項的選中狀態
        $(`.option-select[data-question-id="${questionId}"]`).removeClass('selected');
        
        // 添加當前選項的選中狀態
        $(this).addClass('selected');
        
        // 更新隱藏的答案輸入框
        $(`#answer-${questionId}`).val(optionValue);
    });
    
    // AJAX表單提交
    $('.ajax-form').on('submit', function(e) {
        e.preventDefault();
        
        const form = $(this);
        const submitBtn = form.find('button[type="submit"]');
        const originalText = submitBtn.html();
        const url = form.attr('action');
        const method = form.attr('method') || 'POST';
        const data = form.serialize();
        
        submitBtn.prop('disabled', true);
        submitBtn.html('<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> 提交中...');
        
        $.ajax({
            url: url,
            type: method,
            data: data,
            success: function(response) {
                if (response.redirect) {
                    window.location.href = response.redirect;
                } else if (response.message) {
                    showToast(response.message, response.type || 'success');
                    if (response.reload) {
                        setTimeout(() => location.reload(), 1500);
                    }
                }
            },
            error: function(xhr) {
                let message = '請求失敗，請稍後再試';
                if (xhr.responseJSON && xhr.responseJSON.message) {
                    message = xhr.responseJSON.message;
                }
                showToast(message, 'danger');
            },
            complete: function() {
                submitBtn.prop('disabled', false);
                submitBtn.html(originalText);
            }
        });
    });
    
    // 顯示Toast通知
    function showToast(message, type = 'info') {
        const toastId = 'toast-' + Date.now();
        const toastHtml = `
            <div id="${toastId}" class="toast align-items-center text-bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex">
                    <div class="toast-body">
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        $('#toast-container').append(toastHtml);
        const toast = new bootstrap.Toast(document.getElementById(toastId));
        toast.show();
        
        // 自動移除
        setTimeout(() => {
            $(`#${toastId}`).remove();
        }, 5000);
    }
    
    // 創建Toast容器
    if ($('#toast-container').length === 0) {
        $('body').append('<div id="toast-container" class="toast-container position-fixed bottom-0 end-0 p-3" style="z-index: 1055;"></div>');
    }
    
    // 圖片預覽
    $('.image-preview-input').on('change', function() {
        const input = $(this);
        const preview = $(input.data('preview-target'));
        const file = input[0].files[0];
        
        if (file) {
            const reader = new FileReader();
            reader.onload = function(e) {
                preview.attr('src', e.target.result);
                preview.show();
            };
            reader.readAsDataURL(file);
        }
    });
    
    // 字符計數器
    $('.char-counter').each(function() {
        const input = $(this);
        const counter = $(input.data('counter-target'));
        const maxLength = input.attr('maxlength');
        
        if (maxLength && counter.length) {
            input.on('input', function() {
                const length = input.val().length;
                counter.text(`${length}/${maxLength}`);
                
                if (length > maxLength * 0.9) {
                    counter.addClass('text-warning');
                } else {
                    counter.removeClass('text-warning');
                }
                
                if (length >= maxLength) {
                    counter.addClass('text-danger');
                } else {
                    counter.removeClass('text-danger');
                }
            });
            
            // 初始化計數
            input.trigger('input');
        }
    });
});

// 全局函數
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-TW', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function formatTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
        return `${hours}小時${minutes}分鐘${secs}秒`;
    } else if (minutes > 0) {
        return `${minutes}分鐘${secs}秒`;
    } else {
        return `${secs}秒`;
    }
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// 導出全局函數
window.App = {
    formatDate,
    formatTime,
    debounce
};