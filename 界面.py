# ============================================================
#  狗狗一点通 AI —— 界面文件
#  它只干两件事：把你说的话送进"大脑"，把大脑的答案摆到屏幕上。
#  真正的思考全在 大脑.py 里，以后换大脑不用动这个文件。
# ============================================================

import tkinter as tk          # 窗口和按钮，都是它给画的
import threading              # 让大脑在后台想，不卡界面
import queue                  # 后台想好了，把答案送回来的通道
import sys
import os

import 大脑                   # 我们自己写的大脑

字体名 = "微软雅黑"
答案队列 = queue.Queue()      # 大脑想好的答案先放这里

# ---------------- 主窗口 ----------------
主窗口 = tk.Tk()
主窗口.title("狗狗一点通 AI")
主窗口.geometry("580x720")
主窗口.minsize(420, 520)
主窗口.configure(bg="#f2f3f5")

# ---------------- 顶部标题条 ----------------
顶栏 = tk.Frame(主窗口, bg="#4a90d9", height=64)
顶栏.pack(fill="x")
顶栏.pack_propagate(False)

tk.Label(顶栏, text="狗狗一点通  AI", bg="#4a90d9", fg="white",
         font=(字体名, 16, "bold")).pack(side="left", padx=18)
tk.Label(顶栏, text="汪 · 在线", bg="#4a90d9", fg="#d8ecff",
         font=(字体名, 10)).pack(side="right", padx=18)

# ---------------- 对话记录区 ----------------
记录区 = tk.Text(主窗口, wrap="word", bg="white", bd=0,
                font=(字体名, 11), padx=14, pady=12,
                spacing1=4, spacing3=10, cursor="arrow")
记录区.pack(fill="both", expand=True, padx=10, pady=10)

# 右边是"我"说的话，浅绿底
记录区.tag_configure("我", justify="right", background="#d9f0c4",
                     foreground="#20400f", lmargin1=120, rmargin=6)
# 左边是狗狗说的话，浅蓝底
记录区.tag_configure("狗狗", justify="left", background="#e6f1fb",
                     foreground="#173a5e", lmargin1=6, rmargin=120)

记录区.configure(state="disabled")

# ---------------- 底部输入区 ----------------
底部 = tk.Frame(主窗口, bg="#f2f3f5")
底部.pack(fill="x", padx=10, pady=(0, 12))

输入框 = tk.Entry(底部, font=(字体名, 12), bd=1, relief="solid",
                 bg="white", fg="#222")
输入框.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))

发送按钮 = tk.Button(底部, text="发送", font=(字体名, 12, "bold"),
                  bg="#4a90d9", fg="white", bd=0, activebackground="#3a7fc4",
                  activeforeground="white", cursor="hand2", width=8)
发送按钮.pack(side="right", ipady=6)


# ---------------- 把一句话摆到屏幕上 ----------------
def 显示(谁, 内容):
    记录区.configure(state="normal")
    记录区.insert("end", 内容 + "\n", 谁)
    记录区.configure(state="disabled")
    记录区.see("end")          # 自动滚到最下面


# ---------------- 后台让大脑想 ----------------
def 后台思考(话):
    try:
        答案 = 大脑.回答(话)
    except Exception as 错误:
        答案 = "我的脑子卡了一下：" + repr(错误)
    答案队列.put(答案)


# ---------------- 定时把答案取出来显示 ----------------
def 收取答案():
    while not 答案队列.empty():
        显示("狗狗", 答案队列.get())
    主窗口.after(80, 收取答案)   # 每 0.08 秒看一次


# ---------------- 按发送 / 按回车 ----------------
def 发送(事件=None):
    话 = 输入框.get().strip()
    if not 话:
        return

    输入框.delete(0, "end")

    if 话 in ("清空", "清屏", "从头开始"):
        记录区.configure(state="normal")
        记录区.delete("1.0", "end")
        记录区.configure(state="disabled")
        显示("狗狗", "屏幕擦干净了，我们重新开始。")
        return

    显示("我", 话)
    threading.Thread(target=后台思考, args=(话,), daemon=True).start()


发送按钮.configure(command=发送)
输入框.bind("<Return>", 发送)
输入框.focus_set()

# ---------------- 开机第一句话 ----------------
显示("狗狗", "汪！我是狗狗一点通。\n这里只有我们两个，想聊什么都可以。\n（想清屏就说：清空）")

# 刚打开时跳到最前面，别让浏览器压在它上面；半秒后把这个特权收回去
主窗口.lift()
主窗口.attributes("-topmost", True)
主窗口.after(600, lambda: 主窗口.attributes("-topmost", False))

收取答案()

# ---------------- 自测开关：只有带 --自测 启动才会跑 ----------------
def 程序目录():
    # 打包成 exe 之后，文件要放在 exe 旁边；没打包就放在源码旁边
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


if "--自测" in sys.argv:
    输入框.insert(0, "你好，你会什么")
    主窗口.after(400, 发送)

    def 自测收工():
        位置 = os.path.join(程序目录(), "自测结果.txt")
        with open(位置, "w", encoding="utf-8") as 文件:
            文件.write("窗口尺寸：%d x %d\n" % (主窗口.winfo_width(), 主窗口.winfo_height()))
            文件.write("--- 对话内容 ---\n")
            文件.write(记录区.get("1.0", "end"))
        主窗口.destroy()

    主窗口.after(3500, 自测收工)

主窗口.mainloop()
