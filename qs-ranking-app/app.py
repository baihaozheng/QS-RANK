from flask import Flask, render_template, request
import pandas as pd
from fuzzywuzzy import process
import os

app = Flask(__name__)

# 加载QS数据（只加载一次，提高性能）
def load_data():
    csv_path = os.path.join(os.path.dirname(__file__), 'qs_top500.csv')
    try:
        df = pd.read_csv(csv_path)
        # 清理列名和数据
        df.columns = [col.strip().lower() for col in df.columns]  # 统一小写列名
        if 'rank' not in df.columns or 'university' not in df.columns or 'country' not in df.columns:
            raise ValueError("CSV必须包含 rank, university, country 三列")
        df['university'] = df['university'].astype(str).str.strip()
        df['country'] = df['country'].astype(str).str.strip()
        df['rank'] = df['rank'].astype(str).str.strip()
        return df
    except Exception as e:
        print(f"加载CSV失败: {e}")
        return pd.DataFrame()

df = load_data()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('query', '').strip()
    if not query:
        return render_template('index.html', error="请输入大学名称")
    
    if df.empty:
        return render_template('index.html', error="数据加载失败，请检查 qs_top500.csv 文件")
    
    # 模糊匹配（取前5个最相似，结果匹配度>=60）
    university_list = df['university'].tolist()
    matches = process.extract(query, university_list, limit=5)
    
    results = []
    for match_name, score in matches:
        if score >= 60:  # 可调整阈值
            row = df[df['university'] == match_name].iloc[0]
            results.append({
                '匹配度': f"{score}%",
                '大学名称': row['university'],
                'QS排名': row['rank'],
                '国家/地区': row['country']
            })
    
    if results:
        return render_template('index.html', results=results, query=query)
    else:
        return render_template('index.html', error=f"未找到与 '{query}' 匹配的大学，请尝试其他名称", query=query)

if __name__ == '__main__':
    app.run(debug=True)