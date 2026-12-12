# EPL2 Mod

为 **Olympus PEN E-PL2** 开发和实测非官方固件改进。当前支持机身固件 1.4（E081 / 1402），首个功能是峰值对焦。

Unofficial firmware modifications for the Olympus PEN E-PL2 running stock firmware 1.4 (E081 / 1402), starting with focus peaking.

**v0.1.0-beta.2** · [中英更新说明 / Release notes](CHANGELOG.md) · [下载补丁 / Download the patch](https://github.com/enzokin1717/epl2-mod/releases/download/v0.1.0-beta.2/epl2-mod-v0.1.0-beta.2.zip)

[中文刷机教程](#用-sd-卡刷机) · [English installation guide](#install-from-an-sd-card)

## 峰值对焦 · Focus peaking

转动对焦环时，峰值线会标出画面里的清晰边缘。普通取景和放大取景都可使用。在自定义菜单 A 的「峰值对焦」中选强、标准、弱或关闭，再到下一行「峰值颜色」选红、黄、白或蓝。半按快门隐藏峰值，松开后随新画面恢复。

![E-PL2 机背实拍，对焦时瓶口和桌面轮廓出现红线](demo/peaking.gif)

动图是开发期间的机背实拍，展示红色峰值如何跟随瓶口和桌沿。Beta 2 已在一台 E-PL2 上试用。普通和放大取景的重绘等待均设为 33 ms，两种模式的实际峰值帧率仍待测定。

## 用 SD 卡刷机

以下步骤已在一台 **Olympus PEN E-PL2** 上实测。先充满电池，备份卡上的照片，准备一张这台相机能正常读写的 SD 卡。写入固件时断电可能导致机身无法启动，目前没有经过本项目验证的故障恢复办法。

1. **准备文件。** 在电脑上解压本页顶部的 Beta 2 补丁 ZIP，将自备的 E-PL2 原厂 1.4 文件 `OLY_E_081_1402_0000_0000.BIN` 放到与 `apply_patch.py` 同一目录。[OM SYSTEM 原厂版本记录](https://support.jp.omsystem.com/en/support/imsg/digicamera/download/software/firm/pen/epl2.html)
2. **生成更新文件。** 在这个目录打开终端，用 Python 3 运行下面的命令。如果目录里已经有旧的 `E0819999.BIN`，先把旧文件移走。工具会校验原厂文件和补丁，再打印生成文件的 SHA-256。复制上卡前，核对下表中的完整数值。[SHA-256](#sha-256)

   ```sh
   python3 apply_patch.py OLY_E_081_1402_0000_0000.BIN E0819999.BIN
   ```

3. **复制到 SD 卡。** 在卡的根目录打开或新建 `DCOLYMP` 文件夹，与存照片的 `DCIM` 同级。把生成的文件复制进去，最终路径应为 **`DCOLYMP/E0819999.BIN`**。`DCOLYMP` 里只放这一份固件。若有上一版同名文件，直接替换，保留卡上的照片和 `EPnnnnnn.BIN` 诊断日志。复制完成后，在电脑上安全推出 SD 卡。
4. **按住 OK 开机。** 在相机关机时插入 SD 卡并关好仓盖。先按住机背方向键中央的 **OK**，再按机顶 **ON/OFF** 开机，开机后松开 **OK**。
5. **看机身正面的小橙灯。** **橙灯常亮表示正在写入。** 即使屏幕是黑的，也请保持供电、仓盖关闭，让卡留在机内。**等同一盏橙灯从常亮转为闪烁，才表示刷写完成。** 此时按 **ON/OFF** 关机，等机身完全关闭后再开仓取卡。
6. **正常开机检查。** 换回拍摄卡，或在电脑上移走更新卡里的 `DCOLYMP/E0819999.BIN`，安全推出后装回。直接按 **ON/OFF** 开机。进入自定义菜单 A，找到「峰值对焦」和「峰值颜色」。可选「弱」和「黄」，切到 MF，对准书脊或文字转动对焦环，检查黄色轮廓是否跟随焦点变化。

## English

In Custom Menu A, choose High, Standard, Low or Off under Focus Peaking (峰值对焦). The next row, Peaking Color (峰值颜色), offers red, yellow, white or blue. The overlay follows focus in normal and magnified live view. A shutter half-press hides it. Releasing the shutter button restores it using a fresh frame. The recording above shows red peaking on the bottle and table edge during development.

Beta 2 has been tried on one E-PL2 body. Both views use a 33 ms redraw cooldown. Their actual peaking frame rates still need to be measured.

## Install from an SD card

These steps were tested on one **Olympus PEN E-PL2**. Fully charge the battery, back up your photos, and use an SD card the camera can already read and write. Losing power during the update can leave the camera unable to start. This project has no verified recovery procedure for a failed flash.

1. **Prepare the files.** Extract the Beta 2 patch ZIP linked at the top of this page onto your computer. Place your own unmodified E-PL2 1.4 firmware file, `OLY_E_081_1402_0000_0000.BIN`, in the same folder as `apply_patch.py`. [OM SYSTEM firmware version history](https://support.jp.omsystem.com/en/support/imsg/digicamera/download/software/firm/pen/epl2.html)
2. **Generate the update.** Open a terminal in that folder. If it already contains an older `E0819999.BIN`, move that file aside. Run the Python 3 command below. It verifies the stock file and both patches, then prints the SHA-256 of the generated file. Check the full value before copying it to the card. [SHA-256 checksums](#sha-256)

   ```sh
   python3 apply_patch.py OLY_E_081_1402_0000_0000.BIN E0819999.BIN
   ```

3. **Copy the file to the SD card.** At the top level of the card, alongside the `DCIM` photo folder, open or create a folder named `DCOLYMP`. Copy the generated file into it. The final path must be **`DCOLYMP/E0819999.BIN`**. Keep just this one firmware file in `DCOLYMP`, replacing an older one of the same name if present. Keep your photos and any existing `EPnnnnnn.BIN` diagnostic logs. When the copy finishes, eject the card from the computer.
4. **Hold OK while powering on.** With the camera off, insert the card and close the compartment cover. Hold **OK** in the center of the rear arrow pad, then press the **ON/OFF** button on top of the camera. Release **OK** after powering on.
5. **Watch the small orange lamp on the front of the camera.** **Steady orange means the firmware is being written.** The screen may stay black. Keep the camera powered, the cover closed, and the card in place. **When that same lamp changes from steady to blinking, the update is complete.** Press **ON/OFF** to switch off. Wait until the camera has fully powered down before opening the cover and removing the card.
6. **Check the installation.** Use your shooting card, or remove `DCOLYMP/E0819999.BIN` from the update card on your computer, eject it, and put it back in the camera. Power on normally with **ON/OFF**. In Custom Menu A, look for Focus Peaking (峰值对焦) and Peaking Color (峰值颜色). Try Low and Yellow, switch to MF, and turn the focus ring while aiming at a book spine or printed text. The yellow outlines should follow the edges that come into focus.

## SHA-256

| 文件 / File | SHA-256 |
| --- | --- |
| 原厂 1.4 输入 / Stock 1.4 input (49,610,816 bytes) | `dec239b7b882ae77ecaf1efe71f67223aaf9bfeba45671bfa4ca5bae4bc25470` |
| Beta 2 生成文件 / Generated `E0819999.BIN` | `492f6a9dc32238fac17b98e75a4293e2bbf276f69393ed44426f90cea30671c2` |

## 源码与验证 · Source and verification

`src/` 包含当前峰值绘图、预览帧选择、刷新、日志及菜单补丁源码。`patches/base.xor.z` 从原厂输入产生固定的前置开发版本。日常生成成品使用上面的 Python 命令，无需交叉编译器。

要重新编译最终阶段，使用 Python 3、NumPy 和 MN10300 交叉工具链（本次使用 GCC 16.2.0），运行 `sh build-source.sh STOCK.BIN /path/to/mn10300-elf-gcc new-build`。核对 `new-build/candidate.sim-image` 和上表的输出哈希。[构建清单与模拟检查记录](checks/)

To rebuild the final stage from source, run the command above with Python 3, NumPy and an MN10300 cross-compiler (tested with GCC 16.2.0). Compare the SHA-256 of `new-build/candidate.sim-image` with the output hash above.

读取卡上的峰值测量记录 / Decode a peaking-rate log from the card

```sh
python3 decode-state-log.py EP000001.BIN
```

将文件名换成卡上的实际编号。`rate_window.view` 标识普通或放大取景，`fresh_contour_hz` 是每秒生成新轮廓的次数，`dma11_new_contour_hz` 是显示层每秒提交新轮廓的次数。

Use the actual numbered filename from your card. In `rate_window`, `view` identifies normal or magnified live view, `fresh_contour_hz` counts fresh contours generated per second, and `dma11_new_contour_hz` counts display-layer submissions carrying a new contour per second.

## 作者与参考

由 [enzokin1717](https://github.com/enzokin1717) 发起 E-PL2 适配，完成交互设计和真机迭代测试。Codex 辅助实现与验证。本项目与 Olympus / OM Digital Solutions 无隶属关系。

- [Ilia / pen-ep-mods](https://github.com/Ilia/pen-ep-mods/tree/fc8866165608d5354dc94c21ee8bd0dc136c008c) 提供了 E-P1 峰值研究、菜单扩展方法和跨机型记录。[E-P1 卡刷说明 / Quick start](https://github.com/Ilia/pen-ep-mods/blob/fc8866165608d5354dc94c21ee8bd0dc136c008c/README.md#quick-start)
- [leanderkuehnel0 / fovea](https://github.com/leanderkuehnel0/fovea/tree/2d9d3b8d4fd546c3c915739330a2d9ac0860a9ba) 的 E-PL3 实现用于对照取景帧与峰值图层的更新时机。[E-PL3 卡刷说明 / SD installation guide](https://github.com/leanderkuehnel0/fovea/blob/2d9d3b8d4fd546c3c915739330a2d9ac0860a9ba/README.md#4-flash-it-from-the-sd-card)
- [cfu288 / om-emu](https://github.com/cfu288/om-emu/tree/291b4ab96180655dbcd89f1fb5f1491a1bc18c8e) 的 MN10300 模拟器用于回放 E-PL2 绘图与输入逻辑。

## 许可 · License

本项目的原创代码采用 [MIT 许可证](LICENSE)。引用项目的作者和许可证见 [notices](notices/)。真机演示影像由项目作者拍摄，保留其权利。中文菜单标签和颜色名称是使用 Hiragino Sans GB W3 渲染的固定位图。第三方字体及 Olympus 固件的权利归各自权利人。发布包提供差分补丁，使用者自行取得原厂固件。

The MIT license covers this project’s original code. The author retains rights to the camera footage. Third-party software, fonts, and Olympus firmware retain their respective rights and notices.
