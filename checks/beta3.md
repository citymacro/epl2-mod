# E-PL2 1.4 · Beta 3 版本对照与离线结果

**A 第二次单拍未通过，仅限电脑研究，请勿刷机。** B 与已在一台 E-PL2 试用的 Beta 2 逐字节相同。两版都保留峰值对焦。A 在故障机上的红色 IS 提示、机械动作、成像偏移和温升均未验证。

## 其他机型怎样禁用防抖

| 项目 | 做法与实测边界 |
| --- | --- |
| [MrJoshMurray · E-P1](https://github.com/MrJoshMurray/ep1-no-ibis-mod#what-it-changes) | 启动时将机身防抖类型从 1 改成 0。版本号另改作识别。作者报告一台故障机红色 IS 图标不再闪烁，未验证回刷。 |
| [Ilia · E-P2](https://github.com/Ilia/pen-ep-mods/blob/main/bodies/e-p2/NOTES.md) · [E-P1 峰值组合](https://github.com/Ilia/pen-ep-mods/blob/main/builds/e-p1-no-ibis-peaking-v20.json) | E-P2 的同步分发没有请求 30，功能上只需将类型置零。机主报告 IS 不再闪烁、照片清晰。E-P1 另有禁用防抖和峰值共存的版本。 |
| [cfu288 · E-PM2](https://github.com/cfu288/EPM2Mod/blob/main/data/specs/no-ibis.json) · [Ilia · E-P3](https://github.com/Ilia/pen-ep-mods/blob/main/bodies/e-p3/NOTES.md) | 两机都还有一条不检查类型的同步请求 30，额外让它走机身已有的“不可用”回复。[E-PM2 使用说明](https://github.com/cfu288/EPM2Mod/blob/main/docs/guide/disable-ibis.md)记录了菜单变灰，开机仍可能有短声。 |

E-PL2 的同步分发只识别 2、7、10、20。没有找到上述请求 30。A 复用原厂“无防抖”路径，保留错误处理。对照 B 解码六个区块，只有第一个 OE 区偏移 `0x1C1B9E` 的类型立即数从 1 变为 0。另更新容器校验。防抖副控内容不变。

## 本次模拟结果

| 镜像与副控模型 | 防抖片选期间传输字节 | 两次独立单拍 | 模拟卡读回 |
| --- | ---: | --- | --- |
| A · 静默 | 0 | 第一次完成，第二次停在 18/19 | 1 张 |
| A · 卡滞 | 0 | 第一次完成，第二次停在 18/19 | 1 张 |
| B · 正常 | 359 | 两次均完成 19/19 | 2 张，主图与缩略图均解码通过 |

每次运行 690,000,000 个时隙。两次全按分别从第 455,000,000 和 610,000,000 时隙开始。模拟器采用测试图、主机 JPEG 编码和假定的机械及传感器时序。A 的第二次曝光进入状态 15，回调 `0x6EF00C86` 仍在队列，SG 掩码均为 0，服务缺事件 25，等待位 `0x00100000`。两组均收到完整的两次快门按下和释放。尚不能区分模拟时序和固件问题。无片选传输也不能证明实际断电或机构静止。

原厂到 A、原厂到 B、A 回原厂三组逻辑更新均读回目标镜像。另用模拟 NAND 验证原厂到 A 和 A 回原厂，五区读回与目标文件一致。首装使用能应答的副控维护协议模型。启动时的静默测试不代表副控失联时可以安装。未证明真机可回刷或断电后可恢复。

## English summary

**A is for offline research only. Do not flash it.** Both A runs saved one JPEG. The second exposure waited for event 25 with one of 19 completions outstanding. B saved two JPEGs with decodable thumbnails. The emulator uses synthetic images and modeled peripheral timing. The cause of the stall is unresolved.

E-PL2 resembles E-P1 and E-P2 in the dispatch paths examined. A sets the stabilization type to zero. No separate request 30 path was found as on E-PM2 and E-P3. The stock updater still needs a responsive controller on first installation. Simulated install and readback cannot establish hardware recovery or optical alignment.

## ZIP SHA-256

- A `5f616f5abb1c911f388591b0f91d5e1790682b3835625115ddf5b0d043d0ae7f`
- B `64149a2f48f7eefa95b522e6e22ffb67072240590432e7403aab8ba77a760ffe`
