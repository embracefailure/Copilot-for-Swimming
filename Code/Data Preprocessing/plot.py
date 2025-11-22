import pandas as pd
import matplotlib.pyplot as plt

def plot_waveform_from_excel(file_path):
    """
    读取Excel文件中的6列数据，绘制波形图。

    :param file_path: Excel文件的路径
    """
    try:
        # 读取Excel文件
        df = pd.read_csv(file_path)
        
        # 确保数据有至少6列
        if df.shape[1] < 6:
            print("Error: The Excel file must contain at least 6 columns.")
            return

        # 提取前6列数据
        data = df.iloc[:, :6]
        

        # 绘制波形图
        plt.figure(figsize=(10, 6))
        for i in range(6):
            plt.plot(data.index, data.iloc[:, i], label=f'Column {i+1}')

        # 设置图表标题和标签
        plt.title('Waveform Plot from Excel Data')
        plt.xlabel('Row Index')
        plt.ylabel('Value')
        plt.legend()
        plt.grid(True)
        
        # 显示图表
        plt.show()

    except FileNotFoundError:
        print(f"Error: File not found at path {file_path}")
    except Exception as e:
        print(f"An error occurred: {e}")

# 使用示例
# 替换为你的Excel文件路径
file_path = "0302_body_calc.csv"
plot_waveform_from_excel(file_path)

#在当前代码中，pd.read_csv(file_path) 默认会将 CSV 文件的第一行作为列名。
# 如果 CSV 文件的第一行包含列名，这样的处理是正确的。
# 如果第一行不包含列名，而是数据的一部分，你需要指定 header=None 参数来读取数据