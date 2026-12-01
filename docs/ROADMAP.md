# 道途 10.4 工程基线

## 当前基线

- 仓库已收拢为**单一 10.4 本体联动版本**，全部 47 个源码文件位于 `src/main/java`，资源与 mixin 配置位于 `src/main/resources`，版本定义统一在根目录 `version.properties`（`version=10.4`）。
- 平台基线：Minecraft 1.21.1、NeoForge 21.1.249、Java 21；目标本体为 `guzhenrn蛊真人模组本体10.4.jar`（内嵌 `guzhenren-0.1-neoforge-1.21.1.jar`）。
- 产物：`build/libs/道途-10.4.jar`（固定 ZIP 时间戳，支持可复现构建）。
- 历史通用版说明及早期 1.5.2 规划已归档至 `docs/archive/`。

## 离线验证入口

执行 `python -I tools/verify_all.py` 依次完成：
1. `tools/audit_core_104.py`：本体 10.4 静态兼容审计（SHA-256、411 个 PlayerVariables 字段、mixin 目标、12 项效果键、版本指纹）。
2. `tools/build_core_104.py`：离线 javac 编译、mixin 校验与可复现 JAR 打包。
3. `_crash3/test_optimization.py --source src/main/java`：84 项离线夹具回归测试。

静态审计与离线夹具不能替代游戏内实机验证；专服启动基线记录见 `build/runtime-core-104.json`。
