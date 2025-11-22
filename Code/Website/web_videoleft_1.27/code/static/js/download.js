document.getElementById('download-button').addEventListener('click', function() {
    var fileUrl = '/static/download_data/download_resource.zip';
    var a = document.createElement('a');
    a.href = fileUrl;
    a.download = 'download_resource.zip';
    a.textContent = '点击这里下载文件'; // 可见文本，用于调试
    a.style.display = 'block'; // 让链接可见，用于调试
    document.body.appendChild(a);
    a.click();
    // document.body.removeChild(a); // 调试时可以注释掉这一行
});
