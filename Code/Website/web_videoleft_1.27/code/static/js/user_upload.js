function uploadFile() {
    var fileInput = document.getElementById('fileInput');
    var file = fileInput.files[0];
    var formData = new FormData();

    // 检查文件类型
    if (file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' ||
        file.type === 'application/vnd.ms-excel' ||
        file.type === 'text/csv') {
        
        formData.append('file', file);

        // 使用XMLHttpRequest发送文件
        var xhr = new XMLHttpRequest();
        xhr.open('POST', '/user_upload', true);
        xhr.onload = function () {
            if (xhr.status === 200) {
                alert('文件上传成功！');
            } else {
                alert('文件上传失败！');
            }
        };
        xhr.send(formData);
    } else {
        alert('不支持的文件类型，请上传.xlsx, .xls或.csv文件！');
    }
}