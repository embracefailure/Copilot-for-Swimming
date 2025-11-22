#注：改代码我整理后按如下顺序组织：导入库-->全局变量定义区-->全局函数区-->页面网页路由区-->功能网页路由区-->启动区
#核心数据流向：data_input.html页面拖动-->upload.js打包上传-->/upload来save这个文件-->/dashboard新建窗口-->getprediction()返回结果(决定分析算法)向服务器请求
#-->回到/dashboard（不涉及算法）-->完成各种初始化之后到dashboard.html来完成对话
#随后dashboard.js根据输入的信息的来源决定信息的种类，由css来决定其显示方式:发送-->调用chat-->返回结果来组织
#而chat根初始化AI、设定参数（要保证正确性需要修改这里），开启新的会话（后续复用），随后返回结果（注意：存在的问题是人工输出的，所有窗口共用一个AI）
#####################以下是库的导入#############################
#region 库
from copy import deepcopy
from flask import Flask, redirect, render_template, request, send_from_directory, session, url_for,flash
import urllib.request
import json
import os
import ssl
from openai import AzureOpenAI
from dotenv import load_dotenv
import atexit
import pandas as pd
from collections import defaultdict
import re
from jinja2 import pass_eval_context
from markupsafe import Markup, escape
#endregion

#####################以下是全局变量#############################
#region 全局变量区域
app = Flask(__name__)
load_dotenv()

#文件上传路径
FILE_PATH=""
UPLOAD_FOLDER ='code\\static\\uploaded_data'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 允许上传的文件类型
ALLOWED_EXTENSIONS = {'xls', 'xlsx','csv'}

# 添加所有需要翻译的键值对
translation_dict = {
    "Correct":"正确动作",
    "Body":"身体晃动，躯干不稳定",
    "Breath":"过度抬头呼吸",
    "Lackturn":"没有转肩",
    "Upper":"上本身倾斜，腿没打起来"
}
#不会变的videolink，用来当基础
const_video_links = {
    "正确动作": [{
        "link": 'video/呼吸.mp4',
        "cover": 'img/呼吸.png',
        "title": "虽然你的动作很好,但也可以看看有没呼吸问题哦"
    }],
    "身体晃动，躯干不稳定": [{
        "link": 'video/躯干.mp4',
        "cover": 'img/躯干.png',
        "title": "躯干不稳定的改善方法"
    },
    {
        "link": 'video/手臂.mp4',
        "cover": 'img/手臂.png',
        "title": "划手的位置对躯干稳定有关键作用"
    }],
    "过度抬头呼吸": [{
        "link": 'video/呼吸.mp4',
        "cover": 'img/呼吸.png',
        "title": "如何改善过度抬头呼吸"
    }],
    "没有转肩": [{
        "link": 'video/躯干.mp4',
        "cover": 'img/躯干.png',
        "title": "躯干旋转角度的控制"
    },
    {
        "link": 'video/手臂.mp4',
        "cover": 'img/手臂.png',
        "title": "改善手臂动作以完善转肩"
    }
    ],
    "上本身倾斜，腿没打起来": [{
        "link": 'video/躯干.mp4',
        "cover":'img/躯干.png',
        "title": "如何控制躯干防止上半身倾斜"
    },
    {
        "link": 'video/腿部.mp4',
        "cover": 'img/腿部.png',
        "title": "通过充分打腿保持身体水平"
    }
    ]
}


# 聊天机器人配置
app.secret_key = b'_5#y2L"F4Q8z\n\xec]/' #密flask钥
azure_endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")  #API的endponit
azure_api_key = os.environ.get("AZURE_OPENAI_KEY") #API的密钥获取 从环境变量中获取
client = AzureOpenAI( #初始化openai客户端
    azure_endpoint=azure_endpoint,
    api_key=azure_api_key,
    api_version="2024-02-15-preview"
)

#endregion

#####################以下是全局函数#############################
#region 以下是全局函数

# 目的是把换行符转换为html中的<br>
@pass_eval_context
def nl2br(eval_ctx, value):
    br = "<br>\n"
    # 是否要自动转换
    if eval_ctx.autoescape:
        value = escape(value)
        br = Markup(br)
    
    result = "\n\n".join(
        f"<p>{br.join(p.splitlines())}</p>"
        for p in re.split(r"(?:\r\n|\r(?!\n)|\n){2,}", value)
    )
    # 根据是否自动传化传回必要的数据
    return Markup(result) if eval_ctx.autoescape else result

#如果正确的http且没有找到证书，则跳过自己改
def allowSelfSignedHttps(allowed):
    if allowed and not os.environ.get('PYTHONHTTPSVERIFY', '') and getattr(ssl, '_create_unverified_context', None):
        ssl._create_default_https_context = ssl._create_unverified_context
#激活
allowSelfSignedHttps(True) 

# 检查文件是否允许上传
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

#清空聊天框
def clear_chat_log():
    session.pop('chat_log', None)
    session.pop('prediction_result', None)
    session.pop('video_links', None)
    return "success"

#核心代码，返回预测
def get_prediction(all_data):
    # 定义这个数据结构，传入所有行的数据
    data = {
        "Inputs": {
            "input1": all_data
        },
        "GlobalParameters": {}
    }

    # 解码数据
    body = str.encode(json.dumps(data))

    # 网址和API密钥
    url = ''
    api_key = ''
    if not api_key:
        raise Exception("A key should be provided to invoke the endpoint")

    # 设置请求头
    headers = {'Content-Type': 'application/json', 'Authorization': ('Bearer ' + api_key)}

    # 发送请求
    req = urllib.request.Request(url, body, headers)

    # 处理响应 读取回应的具体内容
    try:
        response = urllib.request.urlopen(req)
        result = response.read().decode('utf-8')

        # 假设模型返回的是一个包含每个错误类型的结果列表
        prediction_results = json.loads(result)

        # 统计每个错误类型的出现次数
        result_counts = defaultdict(int)
        probability_sums = defaultdict(float)
        
        for prediction in prediction_results["Results"]["WebServiceOutput0"]:
            error_index = int(prediction['Mistake']) #用来得到错误动作类别的下标索引
            error_type = list(prediction.keys())[error_index+1]  
            probability = prediction[error_type]
            # 计数出现次数
            result_counts[error_type] += 1
            #可以优化算法
            # 直接用出现过的最大概率
            probability_sums[error_type] += probability

        # 找到出现次数最多的错误类型
        most_common_result = max(result_counts, key=result_counts.get)
        
        # 获取该错误类型对应的最高概率
        ave_probability = probability_sums[most_common_result] / result_counts[most_common_result]
        
        return most_common_result, ave_probability

    except urllib.error.HTTPError as error:
        return f"The request failed with status code: {error.code}"

def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in {'xlsx', 'xls', 'csv'}

#endregion

#####################以下是路由对应基本页面的渲染#############################
#region 网页路由
@app.route('/data_input', methods=['GET', 'POST'])
def index(): #首页路由函数
    return render_template('data_input.html')

@app.route('/main')
def show_main():
    return render_template('main.html')

@app.route('/communicate')
def show_communicate():
    images = [
        {'path': 'img/转肩不充分.png', 'caption': '转肩不充分'},
        {'path': 'img/打腿下沉，上半身倾斜.png', 'caption': '打腿下沉，上半身倾斜'},
        {'path': 'img/向外划手.png', 'caption': '向外划手'},
        {'path': 'img/过度转头呼吸.png', 'caption': '过度转头呼吸'},
        {'path': 'img/向前伸手过中线.png', 'caption': '向前伸手过中线'},
        {'path': 'img/过度抬头呼吸.png', 'caption': '过度抬头呼吸'},
        {'path': 'img/正确动作.png', 'caption': '正确动作'}
    ]
    return render_template('communicate.html',images=images)

@app.route('/videos')
def show_videos():
    return render_template('videos.html')

#endregion

#####################以下是路由对应功能页面的渲染#############################
#region 功能页面
@app.route('/user_upload', methods=['POST'])
def user_upload_file():
    # 检查是否有文件在请求中
    if 'file' not in request.files:
        return '没有文件部分', 400
    file = request.files['file']

    # 如果用户没有选择文件，浏览器也会提交一个没有文件名的空部分
    if file.filename == '':
        return '没有选择文件', 400

    # 确保文件类型正确 问题在于路径错了，模版之类的实在static
    if file and allowed_file(file.filename):
        filename = file.filename
        upload_folder = 'code\\static\\user_updata'
        file.save(os.path.join(upload_folder, filename))
        return '文件上传成功', 200

    return '不支持的文件类型', 400



#删除聊天记录、预测列表和视频列表
@app.route('/clear', methods=['GET', 'POST'])
def clear():
    clear_chat_log()
    return "success"

#上传文件
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return {'error': 'No file part'}, 400
    file = request.files['file']
    if file.filename == '':
        return {'error': 'No selected file'}, 400
    if file and allowed_file(file.filename):
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        global FILE_PATH
        FILE_PATH = file_path
        file.save(file_path)
        return {'message': f'File {filename} uploaded successfully!'}, 200
    else:
        return {'error': 'Invalid file type'}, 400


#下载文件
@app.route('/upload/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# 调用聊天机器人
@app.route('/chat', methods=['GET', 'POST'])
def chat():
    # 获取用户信息和聊天内容
    user_message = request.get_json()['content']
    chat_log = session.get('chat_log', [])
    #如果还没开始聊天 进行AI的初始化
    if len(chat_log) == 0:
        system_message = {
            "role": "system",
            "content": (
                "你是一名专业的游泳教练。用鼓励的语气说话，并提供关于游泳技巧和训练的建议、提示和反馈。"
            )
        }
        #并且把设置和回应的结果添加进去
        chat_log.append(system_message)
    #一般情况，把用户的信息添加到聊天内容中
    chat_log.append({"role": "user", "content": user_message})
    #之后调用AI模型进行回复并且返回值 一些调节AI回复的参数
    completion = client.chat.completions.create(
        model="edith",
        messages=chat_log,
        temperature=0.7,
        max_tokens=800,
        top_p=0.95,
        frequency_penalty=0,
        presence_penalty=0,
        stop=None
    )
    # 返回AI的内容并且加到对话框中
    bot_message = completion.choices[0].message.content
    chat_log.append({"role": "assistant", "content": bot_message})
    #跟新chatloh中的内容并且返回AI回复的结果
    session['chat_log'] = chat_log
    return {"content" : bot_message}

#初始化这个聊天界面
@app.route('/dashboard')
def show_result():
    filtered_result_str = "" #存储过滤后的字符串
    video_link_list = [] #视频的列表
    
    df = pd.read_csv(FILE_PATH)
    # 初始化一个列表来存储所有行的数据
    all_data = []

    # 遍历每一行数据
    for index,row in df.iterrows():
        # 将每行数据作为一个字典，加入到 all_data 列表中
        data_row = {
            "xacc_max": float(row[0]),
            "xacc_var": float(row[1]),
            "yacc_max": float(row[2]),
            "yacc_kurt": float(row[3]),
            "zacc_max": float(row[4]),
            "zacc_std": float(row[5]),
            "x_w_std": float(row[6]),
            "y_w_std": float(row[7]),
            "z_w_var": float(row[8]),
            "z_w_rms": float(row[9])
        }
        all_data.append(data_row)
    #根据调用getprediction返回预测结果
    filtered_result = get_prediction(all_data)
    # print(filtered_result)
    filtered_result = ":".join(str(item) for item in filtered_result)
    
    filtered_result_lines = []
    #但是只有一行
    for line in filtered_result.split('\n'):#按行分割
        #忽略空行
        if line.strip():
            key, value = line.split(':')
            #如果不是mistake，转化为百分比并加入结果
            if key.strip() != 'Mistake':
                value = float(value.rstrip().replace('<br>', ''))
                value_percent = f"{value * 100:.2f}%"
                line = f"{key.strip()}: {value_percent}"
            filtered_result_lines.append(line)
    
    #进行格式化
    filtered_result_str = '\n'.join(filtered_result_lines)
    modified_result_lines = []
    for line in filtered_result_str.split('\n'):
        if line.strip():
            key, value_percent = line.split(': ')
            if key.strip() == '<br>Torso unstable':
                key = '<br>Torso Unstable'
            elif key.strip() == '<br>Stoking Outward':
                key = '<br>Stroking Outward'
        modified_result_lines.append(f"{key}: {value_percent}")

    modified_result_str = '\n'.join(modified_result_lines)

    # 翻译结果 把英文结果根据上面字典翻译成中文
    translated_result_lines = []

    for line in modified_result_str.split('\n'):
        if line.strip(): #空行
            key, value_percent = line.split(': ') #分割
            #重组
            key = key.replace('<br>', '').strip() 
            translated_key = translation_dict.get(key, key)
            translated_result_lines.append(f"{translated_key}: {value_percent}")
            #根据结果获取视频
            # print(const_video_links.get(translated_key))
            video_link = deepcopy(const_video_links.get(translated_key, [])[:2])
            # print(video_link)
            # bug1:这里是同时传视频和连接的处理，把他通过会话的形式，以路由的方式存到前端，而不是文本
            video_link_list=[]
            for video_link in video_link:  # 只取前两个视频
                video_link['link'] = url_for('static', filename=video_link['link'])
                video_link['cover'] = url_for('static', filename=video_link['cover'])
                video_link_list.append(video_link)
    #把结果存好
    translated_result_str = '\n'.join(translated_result_lines)
    # 确保在session中存储的是完整的video_link对象，而不是仅仅存储了链接字符串
    # #####################################################################################
    #用来清空之前对话：
    session.pop('chat_log', None)
    session.pop('prediction_result', None)
    session.pop('video_links', None)

    #用结果来初始化聊天框，并根据错误问题给出结果
    chat_log = session.get('chat_log', [])
    system_message = {
        "role": "system",
        "content": (
            "你是一名专业的游泳教练。用鼓励的语气说话，并提供关于游泳技巧和训练的建议、提示和反馈。"
        )
    }
    chat_log.append(system_message)
    if(translated_key=="正确动作"):
        assistant_message = {
            "role": "assistant",
            "content": f"你的动作很不错哦，如果有想要改进的问题，随时问我哦~~"
        }
    else:
        assistant_message = {
            "role": "assistant",
            "content": f"看起来你有{translated_key}的动作问题，你觉得有什么不懂的随时问我哦~"
        }
    chat_log.append(assistant_message)
    #更新结果
    session['chat_log'] = chat_log
    session['prediction_result'] = translated_result_str
    session['video_links'] = video_link_list
    return render_template('dashboard.html', prediction_result=translated_result_str, video_links=session.get('video_links', []), chat_log=session.get('chat_log', []))
#endregion

#####################以下是路由对应启动页面的渲染#############################
#region 启动页面
@app.route('/')
def redirect_to_main():
    return redirect('main')

if __name__ == '__main__':
    app.run(debug=True)
#endregion