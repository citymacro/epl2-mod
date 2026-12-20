# 更新记录 · Changelog

## A4 · 2026-12-20 · 仅离线 / Offline only

- A4 保留峰值和禁用防抖，恢复原厂 250 ms 状态通知间隔。五档间隔、两种故障模型均保存两张。尚无实机验证，请勿刷机。B 保持不变。
- A4 restores the stock notification timer while retaining focus peaking and disabled IBIS. All ten two-shot simulations completed. Hardware testing is pending. Do not flash A4. B is unchanged.

[测试与评审摘要 / Test and review summary](checks/a4.md)

## v0.1.0-beta.3 · 2026-12-19

- **A** 在峰值对焦基础上禁用机身防抖。第二次模拟拍摄未完成。仅供离线研究，请勿刷机。首次从原厂安装仍依赖防抖副控通信，故障原因不明请勿刷写。
- **B** 保留原有防抖设置。生成文件与 Beta 2 逐字节一致，已安装无需重刷。
- 解压 B 版补丁包并放入原厂 1.4 文件，运行 `python3 apply_patch.py` 即可生成 `DCOLYMP/E0819999.BIN`。

**A** adds experimental IBIS disable to focus peaking. Offline only. The second shot stalled in simulation. Do not flash A. Installation from stock still requires a responsive IBIS controller. Avoid flashing an undiagnosed body. **B** retains stock stabilization behavior and generates the exact Beta 2 image. B builds the SD folder with one command. A outputs a simulation image.

[下载和安装 / Downloads and installation](https://github.com/citymacro/epl2-mod/blob/v0.1.0-beta.3/README.md)

## v0.1.0-beta.2 · 2026-12-12

### 中文

- **峰值颜色可以单独选了。** 在自定义菜单 A 里，先用「峰值对焦」选强、标准、弱或关闭，再在下一行「峰值颜色」选红、黄、白或蓝。修复了菜单记住新颜色、取景轮廓却一直显示红色的问题。
- **普通和放大取景的重绘等待从 60 ms 缩短到 33 ms。** 两种模式的实际峰值帧率还需要真机计时，30 FPS 仍待验证。
- **中文菜单标签更小，弹窗标题居中。** 列表中的「峰值对焦」和「峰值颜色」与同一行的设置值垂直对齐。
- **可以分别测两种取景模式的刷新率。** 相机为每种模式记录一个至少 3 秒的采样窗口，每次开机最多写两份日志，保留卡上的旧日志。随附的 `decode-state-log.py` 可读取新轮廓生成速率和显示层提交速率。

### English

- **Choose the peaking color independently of strength.** In Custom Menu A, set Focus Peaking to High, Standard, Low or Off, then choose red, yellow, white or blue under Peaking Color. This fixes a bug where the menu remembered the new color but the live-view outlines stayed red.
- **The redraw cooldown drops from 60 ms to 33 ms** in both normal and magnified live view. Actual peaking rates still need on-camera timing in each mode. A sustained 30 fps has yet to be verified.
- **Chinese menu labels are smaller.** Both labels align vertically with the value on their row, and the smaller pop-up titles are centered.
- **Measure normal and magnified live view separately.** The camera records one window of at least three seconds per mode, writing up to two new logs per boot and preserving existing logs. The included `decode-state-log.py` reports rates for fresh contours and display-layer submissions.

### 获取补丁 · Get the patch

下载并解压 `epl2-mod-v0.1.0-beta.2.zip`，用 Python 3 和自备的 Olympus E-PL2 原厂 1.4 固件生成更新文件。Extract the ZIP and use Python 3 with your own stock Olympus E-PL2 1.4 update file. [生成步骤与校验值 / Build instructions and checksums](https://github.com/citymacro/epl2-mod/blob/v0.1.0-beta.2/README.md)

生成固件的 SHA-256 / Generated firmware SHA-256

`492f6a9dc32238fac17b98e75a4293e2bbf276f69393ed44426f90cea30671c2`
