import pandas as pd
import numpy as np
from scipy.stats import skew, kurtosis

def calculate_features(csv_file, output_file):
    # 读取 CSV 文件
    df = pd.read_csv(csv_file, header=None)
    
    # 定义统计特征计算函数
    def extract_features(window):
        return [
            np.mean(window),   # 平均值
            np.max(window),    # 最大值
            np.var(window),    # 方差
            np.std(window),    # 标准差
            np.sqrt(np.mean(np.square(window))),  # 均方根值
            skew(window),      # 偏度
            kurtosis(window),  # 峰度
            np.median(window)  # 中位数
        ]
    
    # 统计特征名称
    feature_names = ["avg", "max", "var", "std", "rms", "skew", "kurt", "median"]
    
    # 原始 CSV 文件的列名
    column_names = ["xacc", "yacc", "zacc", "x_w", "y_w", "z_w"]
    
    # 新 CSV 文件的列名
    new_columns = [f"{col}_{feature}" for col in column_names for feature in feature_names]
    
    # 存储计算结果
    results = []
    
    # 滑动窗口计算（窗口大小15，步长1，直到窗口底端触到最后一行为止）
    for start in range(len(df) - 14):
        if len(df) - start < 7:
            break
        
        window = df.iloc[start:start + 15]  # 取出窗口数据
        features = []
        
        # 计算每列的统计特征
        for col in range(df.shape[1]):
            features.extend(extract_features(window.iloc[:, col]))
        
        results.append(features)
    
    # 转换为 DataFrame 并写入 CSV 文件
    result_df = pd.DataFrame(results, columns=new_columns)
    result_df.to_csv(output_file, index=False)

if __name__ == "__main__":
    input_file = "0302_upper2high.csv"  # 修改为你的原始 CSV 文件路径
    output_file = "0302_upper2high.csv"  # 修改为你的新 CSV 文件路径
    calculate_features(input_file, output_file)