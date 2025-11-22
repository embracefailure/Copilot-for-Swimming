    //先阻止浏览器默认行为，随后监听拖拽与打开，若是文件变化，直接调用函数上传
    
    // 获取元素
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const status = document.getElementById('status');

     // 文件上传
    function handleFiles(files) {
        const file = files[0];

        if (!file) {
            status.textContent = "请拖拽文件";
            return;
        }

        if (!file.name.match(/\.(xls|xlsx|csv)$/)) {
            status.textContent = "请上传Excel文件 (.xls或.xlsx或.csv)";
            return;
        }

        // 创建FormData并发送请求
        const formData = new FormData();
        formData.append('file', file);

        const xhr = new XMLHttpRequest();
        xhr.open('POST', '/upload', true); // 替换为你服务器的上传路径
        xhr.onload = function () {
            if (xhr.status === 200) {
                status.textContent = "文件上传成功！";
                window.open("/dashboard", '_blank');
            } else {
                const response = JSON.parse(xhr.responseText);
                status.textContent = response.error || "上传失败！";
            }
        };
        xhr.send(formData);
    }
    
    // 阻止浏览器默认行为
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    // 拖入文件时添加样式
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('hover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('hover'), false);
    });


    // 处理拖拽文件
    dropZone.addEventListener('drop', handleDrop, false);

    // 点击拖拽区域打开文件选择
    dropZone.addEventListener('click', () => fileInput.click());

    // 选择文件后自动上传
    fileInput.addEventListener('change', () => {
    handleFiles(fileInput.files);
    fileInput.value = ''; // 重置文件输入元素,这样点击之后传重复文件还是可以用的
    });

    function handleDrop(e) {
        const files = e.dataTransfer.files;
        handleFiles(files);
    }
