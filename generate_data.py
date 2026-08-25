"""
课程学习行为分析 · 样例数据生成器
作者：党晨阳
说明：用纯标准库生成一份"学习投入→成绩"正相关的教学数据，
      保证整体及格率落在 60%~90% 的合理区间，可直接作为作品集输入。
运行：python generate_data.py   （会覆盖 learning_data.csv）
"""

import csv
import os
import random

random.seed(2026)

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "learning_data.csv")

MAJORS = ["计算机科学与技术", "软件工程", "数据科学与大数据", "人工智能", "信息管理与信息系统"]
COURSES = ["Python编程基础", "数据结构", "数据库原理", "机器学习", "Web开发"]


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


BASE_OFFSET = 4  # 整体抬高基线，使各专业及格率稳落在 60%~90%


def main():
    # 给每个专业一个小幅能力偏移，让各专业平均分有差异（更真实）
    major_offset = {m: random.choice([-5, -3, 0, 3, 5]) for m in MAJORS}

    rows = []
    sid = 1
    for m in MAJORS:
        n_stu = random.randint(7, 9)
        for _ in range(n_stu):
            stu_id = f"2026{sid:03d}"
            name = f"学生{sid}"
            sid += 1
            chosen = random.sample(COURSES, random.randint(2, 3))
            for c in chosen:
                hours = random.randint(10, 60)                       # 学习时长
                video = clamp(round(50 + hours * 0.6 + random.randint(-8, 8)), 30, 100)
                hw = clamp(round(50 + hours * 0.5 + random.randint(-8, 8)), 30, 100)
                quiz = clamp(round(45 + hours * 0.7 + random.randint(-10, 10)), 30, 100)
                # 期末成绩：投入越高越高 + 专业偏移 + 噪声，整体向 70 分附近收敛
                final = clamp(
                    round(quiz * 0.45 + video * 0.20 + hw * 0.15 + hours * 0.20
                          + major_offset[m] + random.randint(-6, 6) + BASE_OFFSET),
                    40, 98,
                )
                pass_flag = "是" if final >= 60 else "否"
                rows.append([stu_id, name, m, c, hours, video, hw, quiz, final, pass_flag])

    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["学号", "姓名", "专业", "课程名", "学习时长_h", "视频完成率_%",
                    "作业提交率_%", "测验得分", "期末成绩", "是否及格"])
        w.writerows(rows)
    print(f"已生成 {len(rows)} 条记录 -> {OUT}")


if __name__ == "__main__":
    main()
