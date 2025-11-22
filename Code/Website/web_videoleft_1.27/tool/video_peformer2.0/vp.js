// 获取视频播放器元素
const videoPlayer = document.getElementById('videoPlayer');

// 获取所有视频链接元素
const videoItems = document.querySelectorAll('.videoItem');

// 为每个视频链接添加点击事件
videoItems.forEach(item => {
    item.addEventListener('click', function(event) {
        event.preventDefault(); // 阻止默认的链接跳转行为

        // 获取点击链接的视频源URL
        const videoSrc = this.href;

        // 更新视频播放器的src属性
        videoPlayer.src = videoSrc;
        // 加载新的视频源
        videoPlayer.load();
        // 播放视频
        videoPlayer.play();
    });
});
