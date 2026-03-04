#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import tkinter as tk
from tkinter import filedialog

# 深度范围
DEPTH_SCALE_1 = 6371
DEPTH_SCALE_2 = 1200

# PNG 分辨率
SAVE_DPI = 600

# 弹窗选择数据、字体和保存目录
root = tk.Tk()
root.withdraw()
root.attributes("-topmost", True)

prem_file = filedialog.askopenfilename(
    title="请选择 PREM 数据文件（prem.txt）",
    filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
)

if not prem_file:
    print("未选择数据文件，程序结束。")
    root.destroy()
    sys.exit(0)

font_file = filedialog.askopenfilename(
    title="请选择中文字体文件（.ttf，可取消使用默认字体）",
    filetypes=[("字体文件", "*.ttf *.otf"), ("所有文件", "*.*")]
)

save_dir = filedialog.askdirectory(
    title="请选择图片保存文件夹",
    initialdir=os.path.dirname(prem_file)
)

if not save_dir:
    print("未选择保存文件夹，程序结束。")
    root.destroy()
    sys.exit(0)

root.destroy()

# 设置字体（可选）
if font_file:
    try:
        fm.fontManager.addfont(font_file)
        font_name = fm.FontProperties(fname=font_file).get_name()
        plt.rcParams["font.family"] = font_name
    except Exception as e:
        print("字体加载失败，使用默认字体:", e)

plt.rcParams["axes.unicode_minus"] = False

# 检查并读取数据
if not os.path.isfile(prem_file):
    print("数据文件不存在：", prem_file)
    sys.exit(1)

try:
    data = np.loadtxt(prem_file)
except Exception as e:
    print("读取数据失败：", e)
    sys.exit(1)

if data.ndim != 2 or data.shape[1] < 8:
    print("数据格式不正确，至少需要 8 列。")
    sys.exit(1)

# 取列
# depth, radius, vp, vs, rho, Qmu, Qkappa, pressure
depth = data[:, 0]
vp = data[:, 2]
vs = data[:, 3]
rho = data[:, 4]
qmu = data[:, 5]
qkappa = data[:, 6]

# 算 Q^-1
inv_qmu = np.full(len(qmu), np.nan)
inv_qkappa = np.full(len(qkappa), np.nan)

for i in range(len(qmu)):
    if qmu[i] > 0:
        inv_qmu[i] = 1.0 / qmu[i]

for i in range(len(qkappa)):
    if qkappa[i] > 0:
        inv_qkappa[i] = 1.0 / qkappa[i]

# 按深度排序
idx = np.argsort(depth)
depth = depth[idx]
vp = vp[idx]
vs = vs[idx]
rho = rho[idx]
inv_qmu = inv_qmu[idx]
inv_qkappa = inv_qkappa[idx]

# 图 1：速度
fig1 = plt.figure(figsize=(15, 5.2))
ax11 = plt.subplot(2, 1, 1)
ax11.plot(depth, vp, 'r-', linewidth=1.8, label='P 波速度 Vp')
ax11.plot(depth, vs, 'b-', linewidth=1.8, label='S 波速度 Vs')
ax11.set_xlim(0, DEPTH_SCALE_1)
ax11.set_xlabel('深度 (km)')
ax11.set_ylabel('速度 (km/s)')
ax11.set_title('速度剖面 | 0-6371 km')
ax11.grid(True, alpha=0.35)
ax11.legend(loc='upper right')
try:
    ax11.set_box_aspect(1 / 4.2)
except Exception:
    pass

ax12 = plt.subplot(2, 1, 2)
ax12.plot(depth, vp, 'r-', linewidth=1.8, label='P 波速度 Vp')
ax12.plot(depth, vs, 'b-', linewidth=1.8, label='S 波速度 Vs')
ax12.set_xlim(0, DEPTH_SCALE_2)
ax12.set_xlabel('深度 (km)')
ax12.set_ylabel('速度 (km/s)')
ax12.set_title('速度剖面 | 0-1200 km')
ax12.grid(True, alpha=0.35)
ax12.legend(loc='upper right')
try:
    ax12.set_box_aspect(1 / 4.2)
except Exception:
    pass
fig1.tight_layout()

# 图 2：衰减
fig2 = plt.figure(figsize=(15, 5.2))
ax21 = plt.subplot(2, 1, 1)
ax21.semilogy(depth, inv_qkappa, '-', color=(0.1, 0.55, 0.1), linewidth=1.8, label=r'体积衰减 $Q_{\kappa}^{-1}$')
ax21.semilogy(depth, inv_qmu, 'm-', linewidth=1.8, label=r'剪切衰减 $Q_{\mu}^{-1}$')
ax21.set_xlim(0, DEPTH_SCALE_1)
ax21.set_xlabel('深度 (km)')
ax21.set_ylabel(r'衰减 ($Q^{-1}$)')
ax21.set_title('衰减剖面 | 0-6371 km')
ax21.grid(True, alpha=0.35)
ax21.legend(loc='upper right')
try:
    ax21.set_box_aspect(1 / 4.2)
except Exception:
    pass

ax22 = plt.subplot(2, 1, 2)
ax22.semilogy(depth, inv_qkappa, '-', color=(0.1, 0.55, 0.1), linewidth=1.8, label=r'体积衰减 $Q_{\kappa}^{-1}$')
ax22.semilogy(depth, inv_qmu, 'm-', linewidth=1.8, label=r'剪切衰减 $Q_{\mu}^{-1}$')
ax22.set_xlim(0, DEPTH_SCALE_2)
ax22.set_xlabel('深度 (km)')
ax22.set_ylabel(r'衰减 ($Q^{-1}$)')
ax22.set_title('衰减剖面 | 0-1200 km')
ax22.grid(True, alpha=0.35)
ax22.legend(loc='upper right')
try:
    ax22.set_box_aspect(1 / 4.2)
except Exception:
    pass
fig2.tight_layout()

# 图 3：密度
fig3 = plt.figure(figsize=(15, 5.2))
ax31 = plt.subplot(2, 1, 1)
ax31.plot(depth, rho, 'k-', linewidth=1.8)
ax31.set_xlim(0, DEPTH_SCALE_1)
ax31.set_xlabel('深度 (km)')
ax31.set_ylabel('密度 (g/cm^3)')
ax31.set_title('密度剖面 | 0-6371 km')
ax31.grid(True, alpha=0.35)
try:
    ax31.set_box_aspect(1 / 4.2)
except Exception:
    pass

ax32 = plt.subplot(2, 1, 2)
ax32.plot(depth, rho, 'k-', linewidth=1.8)
ax32.set_xlim(0, DEPTH_SCALE_2)
ax32.set_xlabel('深度 (km)')
ax32.set_ylabel('密度 (g/cm^3)')
ax32.set_title('密度剖面 | 0-1200 km')
ax32.grid(True, alpha=0.35)
try:
    ax32.set_box_aspect(1 / 4.2)
except Exception:
    pass
fig3.tight_layout()

# 保存高清 PNG
os.makedirs(save_dir, exist_ok=True)

fig1_path = os.path.join(save_dir, 'PREM_速度剖面_高清.png')
fig2_path = os.path.join(save_dir, 'PREM_衰减剖面_高清.png')
fig3_path = os.path.join(save_dir, 'PREM_密度剖面_高清.png')

fig1.savefig(fig1_path, dpi=SAVE_DPI, bbox_inches='tight')
fig2.savefig(fig2_path, dpi=SAVE_DPI, bbox_inches='tight')
fig3.savefig(fig3_path, dpi=SAVE_DPI, bbox_inches='tight')

print('图片已保存到：', save_dir)
print('PNG 分辨率：', SAVE_DPI, 'DPI')

plt.show()
