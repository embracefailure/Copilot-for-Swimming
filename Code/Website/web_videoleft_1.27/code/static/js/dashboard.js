const sendBtn = document.querySelector("#send");
const input = document.querySelector("#content");
const chatLog = document.querySelector(".chat-log");

console.log(sendBtn, input);

// 绑定点击事件到发送按钮
sendBtn.addEventListener("click", sendMessage);

// 绑定回车键事件到输入框
input.addEventListener("keypress", function(event) {
    if (event.key === 'Enter') {
        event.preventDefault(); // 阻止默认的回车键行为
        sendMessage();
    }
});

function sendMessage() {
    const content = input.value;
    if(content.trim() !== '') {
        const divElement = document.createElement("div");
        divElement.className = "message user-message";
        divElement.innerHTML = `user:<br/>${content}`;
        chatLog.appendChild(divElement);
        input.value = "";

        fetch("/chat", {
            method: "POST",
            body: JSON.stringify({
                content
            }),
            headers: {
                "Content-Type": "application/json"
            }
        }).then(async (res) => {
            let data = await res.json();
            const content = data.content;
            const divElement = document.createElement("div");
            divElement.className = "message bot-message";
            divElement.innerHTML = `assistant:<br/>${content}`;
            chatLog.appendChild(divElement);
        });
    }
}

// 如果点击clear则清空
function refreshChat() {
    fetch("/clear").then(() => { window.location.reload(); });
}
