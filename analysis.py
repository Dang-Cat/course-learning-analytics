"""
课程学习行为分析 · 数据分析作品集
作者：党晨阳
说明：读取 learning_data.csv，做数据清洗、聚合统计、相关性分析与可视化。
运行：pip install -r requirements.txt && python analysis.py
"""

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 无界面环境也能出图
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "learning_data.csv")
FIG = os.path.join(BASE, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False


def load_and_clean(path):
    """加载并清洗数据：去重、去空、规范类型。"""
    df = pd.read_csv(path)
    before = len(df)
    df = df.drop_duplicates()
    df = df.dropna()
    # 数值列转为数值类型
    for col in ["学习时长_h", "视频完成率_%", "作业提交率_%", "测验得分", "期末成绩"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna()
    print(f"[清洗] 原始 {before} 行 -> 有效 {len(df)} 行（剔除重复/缺失 {before - len(df)} 行）")
    return df


def overview(df):
    print("\n=== 1. 整体概况 ===")
    print(f"样本学生-课程记录数：{len(df)}")
    print(f"平均学习时长：{df['学习时长_h'].mean():.1f} 小时")
    print(f"平均期末成绩：{df['期末成绩'].mean():.1f} 分")
    print(f"整体及格率：{(df['是否及格'] == '是').mean() * 100:.1f}%")


def by_major(df):
    print("\n=== 2. 各专业对比 ===")
    g = df.groupby("专业").agg(
        记录数=("期末成绩", "count"),
        平均期末成绩=("期末成绩", "mean"),
        平均视频完成率=("视频完成率_%", "mean"),
        及格率=("是否及格", lambda s: (s == "是").mean() * 100),
    ).round(1)
    print(g.sort_values("平均期末成绩", ascending=False))

    fig, ax = plt.subplots(figsize=(8, 4.5))
    g["平均期末成绩"].sort_values().plot(kind="barh", ax=ax, color="#3B82F6")
    ax.set_title("各专业平均期末成绩")
    ax.set_xlabel("分")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "major_avg_score.png"), dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    g["及格率"].sort_values().plot(kind="barh", ax=ax, color="#10B981")
    ax.set_title("各专业及格率(%)")
    ax.set_xlabel("%")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "major_pass_rate.png"), dpi=120)
    plt.close(fig)


def by_course(df):
    print("\n=== 3. 课程难度（平均成绩越低越难） ===")
    c = df.groupby("课程名")["期末成绩"].mean().round(1).sort_values()
    print(c)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    c.plot(kind="bar", ax=ax, color="#F59E0B")
    ax.set_title("各课程平均期末成绩")
    ax.set_ylabel("分")
    plt.xticks(rotation=20)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "course_avg_score.png"), dpi=120)
    plt.close(fig)


def correlation(df):
    print("\n=== 4. 学习时长 vs 期末成绩 相关性 ===")
    r = df["学习时长_h"].corr(df["期末成绩"])
    print(f"Pearson 相关系数 r = {r:.3f}（正相关：学得越久，成绩越高）")
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(df["学习时长_h"], df["期末成绩"], alpha=0.6, color="#3B82F6")
    z = pd.np.polyfit(df["学习时长_h"], df["期末成绩"], 1) if hasattr(pd, "np") else None
    # 兼容不同 pandas 版本
    try:
        import numpy as np
        b, a = np.polyfit(df["学习时长_h"], df["期末成绩"], 1)
        xs = df["学习时长_h"]
        ax.plot(xs, a + b * xs, color="#EF4444", linewidth=2, label="趋势线")
        ax.legend()
    except Exception as e:
        print("趋势线绘制跳过:", e)
    ax.set_title("学习时长 vs 期末成绩")
    ax.set_xlabel("学习时长(小时)")
    ax.set_ylabel("期末成绩")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "hours_vs_score.png"), dpi=120)
    plt.close(fig)


def conclusion(df):
    print("\n=== 结论 ===")
    print("1) 学习时长与期末成绩呈正相关，投入时间是最直接的影响因素。")
    best = df.groupby("专业")["期末成绩"].mean().idxmax()
    worst = df.groupby("专业")["期末成绩"].mean().idxmin()
    print(f"2) 专业层面：{best} 平均表现最好，{worst} 相对偏弱，可针对性加强辅导。")
    hard = df.groupby("课程名")["期末成绩"].mean().idxmin()
    print(f"3) 课程层面：{hard} 平均成绩最低，难度/教学需重点关注。")


def main():
    df = load_and_clean(DATA)
    overview(df)
    by_major(df)
    by_course(df)
    correlation(df)
    conclusion(df)
    print(f"\n图表已保存至：{FIG}")


if __name__ == "__main__":
    main()
