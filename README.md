# EPL2 Mod

**Olympus PEN E-PL2 · 机身固件 1.4（E081 / 1402）· A4 离线研究 / B Beta 3**

两个版本都带峰值对焦。需要自备原厂 1.4 固件。A4 仅供离线研究，正常机身请选择 B。

Choose **one** patch for your own stock 1.4 file. Both editions include focus peaking.

| 下载补丁 / Download | 防抖 / Stabilization | 适用情况 / Use |
| --- | --- | --- |
| [A4 · 仅离线 / Offline only](https://raw.githubusercontent.com/citymacro/epl2-mod/main/downloads/epl2-mod-A4-peaking-ibis-off-OFFLINE-ONLY.zip) | 禁用机身防抖 / IBIS disabled | 10 组模拟均完成两张，未实机验证 / Do not flash |
| [B · 常规版 / Standard](https://github.com/citymacro/epl2-mod/releases/download/v0.1.0-beta.3/epl2-mod-v0.1.0-beta.3-B-peaking-stock-ibis.zip) | 保留原有防抖设置 / Stock IBIS behavior | 与 Beta 2 完全相同，已安装无需重刷 / Identical to Beta 2, no reflash needed |

> **A4 仅供电脑研究，请勿刷机。** 在五个快门间隔、两种故障模型中，每组均保存了两张照片。六组在第二次全按后仍启动了一次取景任务。实机稳定性、故障提示和峰值跟随速度尚未验证。首次从原厂安装仍依赖防抖副控通信，故障原因不明时两个版本都不要刷。
>
> **A4 is for offline research only. Do not flash it.** All ten simulations saved both shots. Six still started a preview job after the second full press. Stability, warning behavior and peaking speed remain unverified on hardware. The stock updater needs a responsive IBIS controller. Avoid either edition on an undiagnosed body.

[中文刷机教程](#用-sd-卡刷机) · [English installation guide](#install-from-an-sd-card) · [更新记录 / Changelog](CHANGELOG.md) · [验证范围 / Test coverage](checks/a4.md)

## 峰值对焦 · Focus peaking

转动对焦环时，峰值线会标出画面里的清晰边缘。普通取景和放大取景都可使用。在自定义菜单 A 的「峰值对焦」中选强、标准、弱或关闭，再到下一行「峰值颜色」选红、黄、白或蓝。半按快门隐藏峰值，松开后随新画面恢复。

![E-PL2 机背实拍，对焦时瓶口和桌面轮廓出现红线](demo/peaking.gif)

动图是开发期间的机背实拍，展示红色峰值如何跟随瓶口和桌沿。Beta 2 已在一台 E-PL2 上试用。B 在普通和放大取景下使用 33 ms 通知间隔，A4 恢复原厂 250 ms，峰值跟随可能变慢。实际帧率仍待测定。

## 用 SD 卡刷机

**以下步骤仅适用于 B 版。** 非官方固件。B 版对应的 Beta 2 在一台 E-PL2 上试用过。请先备份照片，充满电池，准备机身能读写的 SD 卡。目前没有经过本项目验证的故障恢复办法。

1. **仅解压 B 版补丁包。** 将自备的 [E-PL2 原厂 1.4](https://support.jp.omsystem.com/en/support/imsg/digicamera/download/software/firm/pen/epl2.html) 文件 `OLY_E_081_1402_0000_0000.BIN` 放在 `apply_patch.py` 旁。
2. **生成文件。** 在该目录运行 `python3 apply_patch.py`（Windows 可用 `py -3 apply_patch.py`）。核对版本和下方 [SHA-256](#sha-256)。如有同名旧文件，先移走再生成。
3. **复制到卡根目录。** 把生成的 `DCOLYMP` 文件夹复制到与 `DCIM` 同一级。只保留一份更新文件 **`DCOLYMP/E0819999.BIN`**，不要合并 A4、B。保留照片和诊断日志，安全推出 SD 卡。
4. **按住 OK 开机。** 关机插卡，关好仓盖。按住方向键中央的 **OK**，按 **ON/OFF** 开机后松开 **OK**。
5. **观察机身正面橙灯。** 在测试机上，写入时橙灯常亮，结束后转为闪烁。黑屏期间保持供电，不开仓、不拔卡。等同一盏灯从常亮转为闪烁后按 **ON/OFF** 关机，完全关机后取卡。灯态异常时请勿强行断电。灯态本身无法证明所有数据写入正确。
6. **换拍摄卡正常开机。** 自定义菜单 A 中打开「峰值对焦」，选「峰值颜色」，用 MF 检查轮廓。记录 IS 提示是否仍出现，分别单拍两张并回放。

## English

In Custom Menu A, choose High, Standard, Low or Off under Focus Peaking (峰值对焦). The next row, Peaking Color (峰值颜色), offers red, yellow, white or blue. The overlay follows focus in normal and magnified live view. A shutter half-press hides it. Releasing the shutter button restores it using a fresh frame. The recording above shows red peaking on the bottle and table edge during development.

Beta 2 has been tried on one E-PL2 body. B uses a 33 ms notification interval in both views. A4 restores the stock 250 ms interval, which may slow peaking updates. Actual frame rates remain unmeasured.

## Install from an SD card

**B only.** Unofficial update. The Beta 2 image used for B was tried on one E-PL2. Fully charge the battery, back up photos and use a card the camera can read and write. There is no verified recovery procedure.

1. **Extract the B patch ZIP only.** Put your original `OLY_E_081_1402_0000_0000.BIN` next to `apply_patch.py`. [OM SYSTEM version history](https://support.jp.omsystem.com/en/support/imsg/digicamera/download/software/firm/pen/epl2.html)
2. **Generate the update.** Run `python3 apply_patch.py` or `py -3 apply_patch.py` on Windows. Move any previous output aside first. Check the edition and [SHA-256](#sha-256).
3. **Copy the generated folder** to the card root alongside `DCIM`. Keep only one update at **`DCOLYMP/E0819999.BIN`**. Never merge A4 and B. Preserve photos and diagnostic logs. Eject the card safely.
4. **Hold OK while powering on.** With the camera off, insert the card and close the compartment cover. Hold **OK** in the center of the rear arrow pad, then press the **ON/OFF** button on top of the camera. Release **OK** after powering on.
5. **Watch the front orange lamp.** On the test body it stayed lit during writing and blinked at the end. Keep the camera powered, the cover closed and the card in place even if the screen stays black. After the lamp changes from steady to blinking, switch off with **ON/OFF**. Wait for full shutdown before removing the card. Do not force a shutdown if the pattern differs. Lamp behavior alone cannot confirm data integrity.
6. **Start normally with a shooting card.** Check Focus Peaking and Peaking Color in Custom Menu A. Test MF, note any IS warning, take two individual photos and check playback.

## SHA-256

| 文件 / File | SHA-256 |
| --- | --- |
| 原厂 1.4 输入 / Stock 1.4 input (49,610,816 bytes) | `dec239b7b882ae77ecaf1efe71f67223aaf9bfeba45671bfa4ca5bae4bc25470` |
| A4 · 禁用防抖 / Offline only `EPL2-A4.sim-image` | `2c0484339c788e2d36f2582ca92be8fb237f10f1b66b3fe3a7291318fcbc9cad` |
| B · 保留防抖 / Stock IBIS `E0819999.BIN` | `492f6a9dc32238fac17b98e75a4293e2bbf276f69393ed44426f90cea30671c2` |

## 源码与验证 · Source and verification

A4 离线复现与 B 版使用相同的原厂输入。解压 A4 包，在脚本旁放入输入文件后运行 `python3 apply_patch.py`。输出留在电脑上，请勿上卡。

To reproduce A4, extract it separately, put the same stock input beside the script and run `python3 apply_patch.py`. Keep the simulation image on the computer.

`src/` 包含当前峰值绘图、预览帧选择、刷新、日志及菜单补丁源码。`patches/base.xor.z` 从原厂输入产生固定的前置开发版本。日常生成成品使用上面的 Python 命令，无需交叉编译器。

要重新编译最终阶段，使用 Python 3、NumPy 和 MN10300 交叉工具链（本次使用 GCC 16.2.0），运行 `sh build-source.sh STOCK.BIN /path/to/mn10300-elf-gcc new-build`。核对 `new-build/candidate.sim-image` 和上表的 B 版输出哈希。[构建清单与模拟检查记录](checks/)

To rebuild the final stage from source, run the command above with Python 3, NumPy and an MN10300 cross-compiler (tested with GCC 16.2.0). Compare the SHA-256 of `new-build/candidate.sim-image` with the B hash above.

在源码目录中，`python3 apply_patch.py` 默认生成 B，附加 `--ibis-off` 生成 A4。每个发布包已固定版本。

From source the default is B. Add `--ibis-off` for A4. Each release ZIP is pinned to its edition.

```sh
python3 test_packages.py OLY_E_081_1402_0000_0000.BIN
python3 package_release.py new-release
```

读取卡上的峰值测量记录 / Decode a peaking-rate log from the card

```sh
python3 decode-state-log.py EP000001.BIN
```

将文件名换成卡上的实际编号。`rate_window.view` 标识普通或放大取景，`fresh_contour_hz` 是每秒生成新轮廓的次数，`dma11_new_contour_hz` 是显示层每秒提交新轮廓的次数。

Use the actual numbered filename from your card. In `rate_window`, `view` identifies normal or magnified live view, `fresh_contour_hz` counts fresh contours generated per second, and `dma11_new_contour_hz` counts display-layer submissions carrying a new contour per second.

## 作者与参考

由 [citymacro](https://github.com/citymacro) 发起 E-PL2 适配，完成交互设计和真机迭代测试。Codex 辅助实现与验证。本项目与 Olympus / OM Digital Solutions 无隶属关系。

- [Ilia / pen-ep-mods](https://github.com/Ilia/pen-ep-mods/tree/fc8866165608d5354dc94c21ee8bd0dc136c008c) 提供了 E-P1 峰值研究、菜单扩展方法和跨机型记录。[E-P1 卡刷说明 / Quick start](https://github.com/Ilia/pen-ep-mods/blob/fc8866165608d5354dc94c21ee8bd0dc136c008c/README.md#quick-start)
- [leanderkuehnel0 / fovea](https://github.com/leanderkuehnel0/fovea/tree/2d9d3b8d4fd546c3c915739330a2d9ac0860a9ba) 的 E-PL3 实现用于对照取景帧与峰值图层的更新时机。[E-PL3 卡刷说明 / SD installation guide](https://github.com/leanderkuehnel0/fovea/blob/2d9d3b8d4fd546c3c915739330a2d9ac0860a9ba/README.md#4-flash-it-from-the-sd-card)
- [cfu288 / om-emu](https://github.com/cfu288/om-emu/tree/291b4ab96180655dbcd89f1fb5f1491a1bc18c8e) 的 MN10300 模拟器用于回放 E-PL2 绘图与输入逻辑。

## 许可 · License

本项目的原创代码采用 [MIT 许可证](LICENSE)。引用项目的作者和许可证见 [notices](notices/)。真机演示影像由项目作者拍摄，保留其权利。中文菜单标签和颜色名称是使用 Hiragino Sans GB W3 渲染的固定位图。第三方字体及 Olympus 固件的权利归各自权利人。发布包提供差分补丁，使用者自行取得原厂固件。

The MIT license covers this project’s original code. The author retains rights to the camera footage. Third-party software, fonts, and Olympus firmware retain their respective rights and notices.
