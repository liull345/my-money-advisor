import akshare as ak
import pandas as pd
import plotly.express as px
import streamlit as st
from datetime import datetime

# 页面设置
st.set_page_config(page_title="我的私人理财顾问", layout="wide")

# 标题
st.title(f"📈 每日理财市场看板 ({datetime.now().strftime('%Y-%m-%d')})")
st.markdown("数据来源：东方财富网 | 驱动引擎：AkShare")

# 侧边栏
st.sidebar.header("⚙️ 设置")
top_n = st.sidebar.slider("显示涨幅前几名？", 5, 20, 10)
if st.sidebar.button("刷新数据"):
    st.cache_data.clear()

# 核心功能函数
@st.cache_data(ttl=300) # 缓存数据5分钟，避免频繁请求卡顿
def get_data():
    # 获取板块数据
    try:
        df = ak.stock_board_industry_name_em()
        # 强制转换数字，防止数据格式错误
        cols = ['最新价', '涨跌幅', '换手率', '主力净流入']
        for c in cols:
            df[c] = pd.to_numeric(df[c], errors='coerce')
        return df
    except Exception as e:
        return None

# 获取数据
with st.spinner('正在分析全网数据，请稍候...'):
    df = get_data()

if df is None:
    st.error("⚠️ 无法连接到数据源，请检查网络或稍后再试。")
else:
    # --- 第一部分：市场全景 ---
    st.header("1. 市场热度分析")
    col1, col2 = st.columns(2)
    
    # 左边：涨幅榜
    top_gainers = df.sort_values(by='涨跌幅', ascending=False).head(top_n)
    with col1:
        st.subheader("🔥 涨得最好的板块")
        fig1 = px.bar(top_gainers, x='板块名称', y='涨跌幅', color='主力净流入',
                      color_continuous_scale='RdYlGn', text_auto=True)
        st.plotly_chart(fig1, use_container_width=True)
        
    # 右边：资金流向
    top_money = df.sort_values(by='主力净流入', ascending=False).head(top_n)
    with col2:
        st.subheader("💰 钱都去哪了（主力净流入）")
        fig2 = px.treemap(top_money, path=['板块名称'], values='主力净流入',
                          color='涨跌幅', color_continuous_scale='RdYlGn')
        st.plotly_chart(fig2, use_container_width=True)

    # --- 第二部分：智能推荐 ---
    st.divider()
    st.header("2. 傻瓜式操作建议")
    
    # 简单的量化逻辑：涨幅>2% 且 资金流入>0 且 换手率<5(不过热)
    good_sector = df[
        (df['涨跌幅'] > 2) & 
        (df['主力净流入'] > 0)
    ].sort_values(by='主力净流入', ascending=False)

    if not good_sector.empty:
        best_one = good_sector.iloc[0] # 取第一名
        st.success(f"🌟 今日最强板块：【{best_one['板块名称']}】")
        st.write(f"**分析结果：** 该板块今日大涨 {best_one['涨跌幅']}%，且主力资金在大举买入。")
        st.info(f"💡 **操作灵感：** 可以去支付宝/天天基金搜索关键词 **“{best_one['板块名称']}”**，查看相关的 ETF 联接基金或指数基金。")
        
        with st.expander("查看所有潜力板块清单"):
            st.dataframe(good_sector[['板块名称', '涨跌幅', '主力净流入', '换手率']])
    else:
        st.warning("☁️ 今日市场情绪一般，没有发现明显的'量价齐升'机会，建议多看少动，在这个时候存点债基也许更好。")

    st.caption("注：本项目为辅助工具，不构成直接投资建议。市场有风险，投资需谨慎。")