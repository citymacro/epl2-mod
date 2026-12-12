# EPL2 Mod

为 **Olympus PEN E-PL2** 开发和实测非官方固件改进。当前支持机身固件 1.4（E081 / 1402），首个功能是峰值对焦。

Unofficial firmware modifications for the Olympus PEN E-PL2 running stock firmware 1.4 (E081 / 1402), starting with focus peaking.

**v0.1.0-beta.2** · [中英更新说明 / Release notes](CHANGELOG.md) · [下载补丁 / Download the patch](https://github.com/enzokin1717/epl2-mod/releases/download/v0.1.0-beta.2/epl2-mod-v0.1.0-beta.2.zip)

## 峰值对焦 · Focus peaking

转动对焦环时，峰值线会标出画面里的清晰边缘。普通取景和放大取景都可使用。在自定义菜单 A 的「峰值对焦」中选强、标准、弱或关闭，再到下一行「峰值颜色」选红、黄、白或蓝。半按快门隐藏峰值，松开后随新画面恢复。

![E-PL2 机背实拍，对焦时瓶口和桌面轮廓出现红线](demo/peaking.gif)

动图是开发期间的机背实拍，展示红色峰值如何跟随瓶口和桌沿。Beta 2 已在一台 E-PL2 上试用。普通和放大取景的重绘等待均设为 33 ms，两种模式的实际峰值帧率仍待测定。

## 在电脑上生成测试版

下载本仓库的 ZIP 并解压。在解压目录打开终端，自备未修改的 Olympus E-PL2 1.4 固件，用 Python 3 运行：

```sh
python3 apply_patch.py /path/to/OLY_E_081_1402_0000_0000.BIN E0819999.BIN
```

在电脑本地磁盘运行，第二个参数填写尚不存在的输出文件。工具核对原厂文件及两段补丁的 SHA-256，然后生成可供 E-PL2 卡更新流程使用的文件。卡内目标路径为 `DCOLYMP/E0819999.BIN`。此命令仅生成文件，运行它不会给机身刷写固件。安装属于实验性固件写入，电源中断可能导致相机无法启动，项目尚无经验证的故障恢复流程。请只在熟悉这台机身卡更新流程后再安装。测试版开机后可能在卡上留下编号为 `EPnnnnnn.BIN` 的诊断文件。

| 文件 | SHA-256 |
| --- | --- |
| 原厂输入，49,610,816 字节 | `dec239b7b882ae77ecaf1efe71f67223aaf9bfeba45671bfa4ca5bae4bc25470` |
| Beta 2 输出 / Generated firmware | `492f6a9dc32238fac17b98e75a4293e2bbf276f69393ed44426f90cea30671c2` |

## English

In Custom Menu A, choose High, Standard, Low or Off under Focus Peaking (峰值对焦). The next row, Peaking Color (峰值颜色), offers red, yellow, white or blue. The overlay follows focus in normal and magnified live view. A shutter half-press hides it. Releasing the shutter button restores it using a fresh frame. The recording above shows red peaking on the bottle and table edge during development.

Beta 2 has been tried on one E-PL2 body. Both views use a 33 ms redraw cooldown. Their actual peaking frame rates still need to be measured.

Extract the ZIP and run the Python 3 command above on a local disk with your own stock update file. Use a new output filename. The tool verifies the input and both patches, then writes the update on your computer. The camera's SD update path is `DCOLYMP/E0819999.BIN`. Installing experimental firmware carries a risk of rendering the camera unusable. Recovery after a failed update has not been demonstrated.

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

- [Ilia / pen-ep-mods](https://github.com/Ilia/pen-ep-mods/tree/fc8866165608d5354dc94c21ee8bd0dc136c008c) 提供了 E-P1 峰值研究、菜单扩展方法和跨机型记录。
- [leanderkuehnel0 / fovea](https://github.com/leanderkuehnel0/fovea/tree/2d9d3b8d4fd546c3c915739330a2d9ac0860a9ba) 的 E-PL3 实现用于对照取景帧与峰值图层的更新时机。
- [cfu288 / om-emu](https://github.com/cfu288/om-emu/tree/291b4ab96180655dbcd89f1fb5f1491a1bc18c8e) 的 MN10300 模拟器用于回放 E-PL2 绘图与输入逻辑。

## 许可 · License

本项目的原创代码采用 [MIT 许可证](LICENSE)。引用项目的作者和许可证见 [notices](notices/)。真机演示影像由项目作者拍摄，保留其权利。中文菜单标签和颜色名称是使用 Hiragino Sans GB W3 渲染的固定位图。第三方字体及 Olympus 固件的权利归各自权利人。发布包提供差分补丁，使用者自行取得原厂固件。

The MIT license covers this project’s original code. The author retains rights to the camera footage. Third-party software, fonts, and Olympus firmware retain their respective rights and notices.
